"""Commands for a Toniebox 2, in the form the tonies app sends them."""

from __future__ import annotations

from typing import Any

from .coordinator import ToniesCoordinator

LEVELS = 12  # steps of the volume; the highest is the maximum volume of the settings
TONES = {
    "morning_glow": "alarmLoop1.opus",
    "birdsong": "alarmLoop2.opus",
    "bouncing_sounds": "alarmLoop3.opus",
    "wake_up_call": "alarmLoop4.opus",
    "good_morning_beat": "alarmLoop5.opus",
}
MIN_TIMER, MAX_TIMER = 300, 65_520  # the box ignores shorter timers and cannot count longer ones


async def async_sleep_now(c: ToniesCoordinator, box_id: str) -> None:
    await c.async_command(box_id, ("stl", {"state": "on", "duration": MIN_TIMER}), ("sleep", {}))


async def async_sleep_timer(
    c: ToniesCoordinator, box_id: str, seconds: int, alarm: dict[str, Any] | None = None
) -> None:
    """Fall asleep after some time, 0 stops the timer. With an alarm the box rings at the end."""
    if not seconds:
        await c.async_command(box_id, ("stl", {"state": "off"}))
        return
    payload: dict[str, Any] = {"state": "on", "duration": max(MIN_TIMER, min(MAX_TIMER, seconds))}
    if alarm is None:
        await c.async_command(box_id, ("stl", payload))
        return
    payload |= {
        "oneTimeAlarm": True,
        "alarm": {
            "morningLight": alarm["light"], "tone": TONES[alarm["tone"]], "volume": alarm["volume"],
        },
    }
    # without the first command the box jumps to full volume
    await c.async_command(box_id, ("alarm-preview", {"tone": None}), ("stl", payload))
