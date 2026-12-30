"""Diagnostics without personal data."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .coordinator import ToniesConfigEntry

BOX = ("generation", "product", "features", "firmwareVersion", "onlineState", "settingsApplied", "offlineMode",
       "maxVolume", "maxHeadphoneVolume", "ledLevel", "tapDirection", "accelerometerEnabled")
TONIE = ("live", "private", "transcoding", "secondsPresent", "secondsRemaining", "chaptersPresent")


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ToniesConfigEntry
) -> dict[str, Any]:
    c = entry.runtime_data
    return {
        "options": {"scan_interval": entry.options.get("scan_interval")},
        "last_update_success": c.last_update_success,
        "households": len(c.data["households"]),
        "collection": {"ok": c.collection_ok, "tonies": len(c.collection),
                       "with_chapters": sum(bool(t["chapters"]) for t in c.collection.values())},
        "boxes": [
            {**{k: b.get(k) for k in BOX}, "tracker_found": bool(c.trackers.get(i)),
             "schedule": vars(c.schedules[i])}
            for i, b in c.data["boxes"].items()
        ],
        "creative_tonies": [
            {**{k: t.get(k) for k in TONIE}, "errors": [e.get("reason") for e in t.get("transcodingErrors") or []]}
            for t in c.data["creatives"].values()
        ],
    }
