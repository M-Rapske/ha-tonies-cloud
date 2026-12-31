"""Calculations without Home Assistant, so they are easy to test."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime, time, timedelta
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
        {"title": c.get("title") or c.get("name") or "", "seconds": c.get("seconds") or 0}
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
        "seconds": round(sum(c["seconds"] for c in chapters) or raw.get("secondsPresent") or 0),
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


# ---------- Toniebox 2 ----------
def is_live(box: dict[str, Any]) -> bool:
    """Whether a box has the live connection. The generation has several names, the feature one."""
    return "tngSettings" in (box.get("features") or [])


def _num(value: Any) -> float | None:
    return value if isinstance(value, int | float) and not isinstance(value, bool) else None


@dataclass
class Live:
    """What a Toniebox 2 reports about itself."""

    online: bool | None = None
    battery: int | None = None
    charging: bool | None = None
    level: int | None = None
    headphones: bool | None = None
    headphone_battery: int | None = None
    sleep_until: datetime | None = None
    alarm: bool = False
    known: bool = False
    figure: str | None = None
    version: int = 0
    chapter: int | None = None
    paused: bool = False
    ended: bool = False
    loading: bool = False
    duration: float | None = None
    position: float | None = None
    position_at: datetime | None = None
    info: dict[str, Any] = field(default_factory=dict)
    info_for: tuple[str, int] | None = None

    @property
    def playing(self) -> bool:
        return bool(self.online is not False and self.figure) and not (
            self.paused or self.ended or self.loading
        )

    def apply(self, topic: str, data: Any, now: datetime) -> str | None:
        """Take a message. Returns "placed" or "removed" if the figure changed."""
        raw = data if isinstance(data, dict) else {}
        if topic == "metrics/battery":
            percent, status = _num(raw.get("percent")), str(raw.get("status") or "").lower()
            if percent is not None:  # a box that shuts down sends nothing, keep the last value
                self.battery = max(0, min(100, round(percent)))
            self.charging = {"charging": True, "fastcharging": True, "discharging": False,
                             "notcharging": False, "full": False, "idle": False}.get(
                                 status.replace("_", ""))
        elif topic == "online-state":
            state = str(raw.get("onlineState") or "").lower()
            self.online = {"connected": True, "online": True, "offline": False}.get(state, self.online)
        elif topic == "volume/state":
            level = _num(raw.get("level"))
            self.level = None if level is None else round(level)
        elif topic == "metrics/headphones":
            found = raw.get("connected")
            first = found[0] if isinstance(found, list) and found else None
            self.headphones = None if not raw else bool(found)
            level = _num(first.get("battery")) if isinstance(first, dict) else None
            self.headphone_battery = round(level) if level is not None and 0 <= level <= 100 else None
        elif topic == "app-reply/bedtime-state":
            timer = raw.get("stl") if isinstance(raw.get("stl"), dict) else {}
            until = _num(timer.get("until")) if timer.get("state") == "on" else None
            if until is not None and until > 1e11:
                until /= 1000
            self.sleep_until = datetime.fromtimestamp(until, UTC) if until else None
            self.alarm = bool(until and timer.get("alarm"))
        elif topic == "playback/state":
            return self._playback(raw, now)
        return None

    def _playback(self, raw: dict[str, Any], now: datetime) -> str | None:
        before, known, self.known = self.figure, self.known, True
        figure = raw.get("tonie")
        if isinstance(figure, dict):
            figure = figure.get("id")
        self.figure = figure if isinstance(figure, str) and figure else None
        chapter, version = _num(raw.get("chapter")), _num(raw.get("contentVersion"))
        self.chapter = None if chapter is None else int(chapter)
        self.version = int(version or 0)
        self.paused, self.ended = raw.get("paused") is True, raw.get("ended") is True
        until, position = _num(raw.get("chapterUntilMs")), _num(raw.get("chapterPositionMs"))
        self.duration = _num(raw.get("chapterDuration"))
        # the box says "downloading" for a whole chapter although it plays; then it names the end
        self.loading = raw.get("downloading") is True and until is None
        if position is not None:
            self.position = position / 1000
        elif until is not None and self.duration is not None:
            self.position = self.duration - (until / 1000 - now.timestamp())
        else:
            self.position = None
        if self.position is not None:
            self.position = min(max(0.0, self.position), self.duration or self.position)
        self.position_at = now
        if self.figure != before:
            self.info, self.info_for = {}, None
            if self.figure:
                return "placed" if known else None
            return "removed" if raw else None  # without any content the box just went offline
        return None


def seconds_until(clock: time, now: datetime) -> int:
    """Seconds to the next time the clock shows this time."""
    target = datetime.combine(now.date(), clock.replace(tzinfo=None), now.tzinfo)
    if target.timestamp() <= now.timestamp():
        target = datetime.combine(now.date() + timedelta(days=1), clock.replace(tzinfo=None), now.tzinfo)
    return round(target.timestamp() - now.timestamp())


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


