"""Calculations without Home Assistant, so they are easy to test."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from email.utils import parsedate_to_datetime
import random
from typing import Any
from xml.etree import ElementTree

from .const import MAX_TITLE, UNCHANGED

ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
FLAP = timedelta(minutes=5)


# ---------- collection ----------
def content_tonie(raw: dict[str, Any], tunes: dict[str, str]) -> dict[str, Any]:
    """Bring a content tonie from either query into one shape."""
    chapters = [
        {"title": c.get("title") or "", "seconds": c.get("seconds") or 0}
        for c in raw.get("chapters") or []
        if isinstance(c, dict)
    ]
    series = (raw.get("series") or {}).get("name")
    return {
        "id": raw["id"],
        "household": raw.get("householdId"),
        "title": raw.get("title") or series or raw["id"],
        "series": series,
        "image": raw.get("imageUrl") or raw.get("coverUrl"),
        "locked": bool(raw.get("lock")),
        "language": raw.get("languageName"),
        "tune": tunes.get(raw["id"]),
        "seconds": round(sum(c["seconds"] for c in chapters)),
        "chapters": chapters,
    }


# ---------- night schedule ----------
@dataclass
class Schedule:
    """Night and day settings of one box."""

    enabled: bool = False
    night_start: str = "19:00:00"
    day_start: str = "07:00:00"
    night_volume: int = 25
    day_volume: int = 50
    headphones: bool = False
    night_led: str = UNCHANGED
    day_led: str = UNCHANGED
    applied: str | None = None

    @classmethod
    def load(cls, raw: dict[str, Any] | None) -> Schedule:
        return cls(**{k: v for k, v in (raw or {}).items() if k in cls.__dataclass_fields__})

    def period(self, now: datetime) -> tuple[str, str]:
        """Return "night" or "day" and an id that changes with every switch."""
        night, day = time.fromisoformat(self.night_start), time.fromisoformat(self.day_start)
        if night == day:
            return "day", "always"
        clock = now.time().replace(tzinfo=None)
        starts = [
            (now.date() - timedelta(days=back), at, name)
            for back in (0, 1)
            for at, name in ((night, "night"), (day, "day"))
            if back or at <= clock
        ]
        when, at, name = max(starts, key=lambda s: (s[0], s[1]))
        return name, f"{when.isoformat()}T{at.isoformat()}"

    def wanted(self, period: str) -> dict[str, Any]:
        """Settings the box should have in this period."""
        night = period == "night"
        volume = self.night_volume if night else self.day_volume
        led = self.night_led if night else self.day_led
        fields: dict[str, Any] = {"maxVolume": volume}
        if self.headphones:
            fields["maxHeadphoneVolume"] = volume
        if led != UNCHANGED:
            fields["ledLevel"] = led
        return fields


# ---------- time awake ----------
@dataclass
class Usage:
    """Adds up how long a box was awake today."""

    day: str | None = None
    seconds: float = 0
    starts: int = 0
    last: datetime | None = None
    awake: bool = False
    _since: datetime | None = None

    @classmethod
    def load(cls, raw: dict[str, Any] | None) -> Usage:
        raw = raw or {}
        last = raw.get("last")
        return cls(
            raw.get("day"), raw.get("seconds") or 0, raw.get("starts") or 0,
            datetime.fromisoformat(last) if last else None,
        )

    def dump(self) -> dict[str, Any]:
        return {
            "day": self.day, "seconds": round(self.seconds), "starts": self.starts,
            "last": self.last.isoformat() if self.last else None,
        }

    def update(self, now: datetime, awake: bool) -> None:
        """Call on every change and once a minute. now is local time."""
        today = now.date().isoformat()
        if self.day != today:
            self.day, self.seconds, self.starts = today, 0, 0
            midnight = datetime.combine(now.date(), time(), now.tzinfo)
            if self._since is not None and self._since.timestamp() < midnight.timestamp():
                self._since = midnight
        if self.awake and self._since is not None:
            self.seconds += max(0.0, now.timestamp() - self._since.timestamp())
        # a short WLAN dropout is not a new start
        if awake and not self.awake and (
            self.last is None or now.timestamp() - self.last.timestamp() > FLAP.total_seconds()
        ):
            self.starts += 1
        if awake or self.awake:
            self.last = now
        self.awake, self._since = awake, now if awake else None


# ---------- chapters ----------
def clean_title(title: str | None, fallback: str = "Audio") -> str:
    return (" ".join((title or "").split()) or fallback)[:MAX_TITLE]


def find_chapter(chapters: list[dict[str, Any]], wanted: str) -> int:
    """Find a chapter by id, number (from 1) or title. Raises ValueError."""
    text = str(wanted).strip()
    for i, chapter in enumerate(chapters):
        if chapter.get("id") == text:
            return i
    titles = [i for i, c in enumerate(chapters) if (c.get("title") or "").casefold() == text.casefold()]
    if len(titles) == 1:
        return titles[0]
    if text.isdecimal() and 1 <= int(text) <= len(chapters):
        return int(text) - 1
    raise ValueError(text)


def natural(text: str | None) -> list[Any]:
    """Sort key that puts "Teil 2" before "Teil 10"."""
    out: list[Any] = []
    for part in _split_digits((text or "").casefold()):
        out.append((0, int(part), "") if part.isdecimal() else (1, 0, part))
    return out


def _split_digits(text: str) -> list[str]:
    parts: list[str] = []
    for char in text:
        if parts and parts[-1][-1].isdecimal() == char.isdecimal():
            parts[-1] += char
        else:
            parts.append(char)
    return parts


def sort_chapters(chapters: list[dict[str, Any]], order: str) -> list[dict[str, Any]]:
    result = list(chapters)
    if order == "title":
        result.sort(key=lambda c: natural(c.get("title")))
    elif order == "duration":
        result.sort(key=lambda c: c.get("seconds") or 0)
    elif order == "reverse":
        result.reverse()
    elif order == "random" and len(result) > 1:
        order_now = list(range(len(chapters)))
        while order_now == sorted(order_now):
            random.shuffle(order_now)
        result = [chapters[i] for i in order_now]
    return result


# ---------- podcasts ----------
def _duration(text: str | None) -> int | None:
    try:
        total = 0
        for part in (text or "").strip().split(":"):
            total = total * 60 + int(float(part))
        return total or None
    except (ValueError, OverflowError):
        return None


def parse_feed(data: bytes) -> list[dict[str, Any]]:
    """Return the episodes of an RSS feed, newest first. Raises ValueError."""
    if b"<!DOCTYPE" in data[:4096].upper() or b"<!ENTITY" in data.upper():
        raise ValueError("Document types are not allowed")
    try:
        root = ElementTree.fromstring(data)
    except ElementTree.ParseError as err:
        raise ValueError("Not a feed") from err
    episodes = []
    for item in root.iter("item"):
        enclosure = item.find("enclosure")
        url = (enclosure.get("url") or "").strip() if enclosure is not None else ""
        kind = (enclosure.get("type") or "") if enclosure is not None else ""
        if not url.startswith(("http://", "https://")) or kind.startswith(("video/", "image/")):
            continue
        try:
            published = parsedate_to_datetime(item.findtext("pubDate") or "").timestamp()
        except (ValueError, TypeError):
            published = 0
        episodes.append(
            {
                "title": clean_title(item.findtext("title"), "Podcast"),
                "url": url,
                "published": published,
                "seconds": _duration(item.findtext(f"{ITUNES}duration")),
            }
        )
    episodes.sort(key=lambda e: -e["published"])
    return episodes


def pick_episodes(episodes: list[dict[str, Any]], count: int, max_seconds: float) -> list[dict[str, Any]]:
    """Take the first episodes that fit. Unknown lengths count as 0."""
    chosen, total = [], 0.0
    for episode in episodes:
        length = episode["seconds"] or 0
        if len(chosen) >= count:
            break
        if total + length <= max_seconds:
            chosen.append(episode)
            total += length
    return chosen


