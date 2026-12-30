"""Constants for Tonies Cloud."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "tonies_cloud"

TOKEN_URL: Final = "https://login.tonies.com/auth/realms/tonies/protocol/openid-connect/token"
API_URL: Final = "https://api.prod.tcs.toys/v2"
CLIENT_ID: Final = "my-tonies"

CONF_SCAN_INTERVAL: Final = "scan_interval"
CONF_TRACKERS: Final = "trackers"
DEFAULT_SCAN_MINUTES: Final = 10

COLLECTION_INTERVAL: Final = timedelta(minutes=30)
CONVERTING_INTERVAL: Final = timedelta(seconds=20)

VOLUMES: Final = ["25", "50", "75", "100"]
LED_LEVELS: Final = ["on", "dimmed", "off"]
TAP_DIRECTIONS: Final = ["left", "right"]
UNCHANGED: Final = "unchanged"

MAX_SECONDS: Final = 5400
MAX_CHAPTERS: Final = 99
MAX_TITLE: Final = 128
MAX_UPLOAD_BYTES: Final = 1024 * 1024 * 1024
MAX_FEED_BYTES: Final = 20 * 1024 * 1024

# File types the cloud accepts (GET /config). Everything else is converted with FFmpeg first.
AUDIO_TYPES: Final[dict[str, str]] = {
    "aac": "audio/aac",
    "aif": "audio/aiff",
    "aiff": "audio/aiff",
    "flac": "audio/flac",
    "m4a": "audio/mp4",
    "m4b": "audio/mp4",
    "mp3": "audio/mpeg",
    "oga": "audio/ogg",
    "ogg": "audio/ogg",
    "opus": "audio/opus",
    "wav": "audio/wav",
    "wma": "audio/x-ms-wma",
}

SIGNAL_UPDATE: Final = f"{DOMAIN}_update"
