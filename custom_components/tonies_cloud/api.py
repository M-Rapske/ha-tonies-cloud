"""Client for the tonies cloud. The interface is not officially open to third parties."""

from __future__ import annotations

import asyncio
import time
from typing import Any, BinaryIO

import aiohttp

from .const import API_URL, CLIENT_ID, TOKEN_URL

TIMEOUT = aiohttp.ClientTimeout(total=30)
UPLOAD_TIMEOUT = aiohttp.ClientTimeout(total=3600, sock_connect=30, sock_read=300)

CONTENT_QUERY = """
query($cursor: String) {
  myContentTonies(first: 100, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    edges { node {
      id householdId title imageUrl coverUrl lock languageName salesId
      series { name }
      chapters { id title seconds }
    } }
  }
}
"""
SIMPLE_QUERY = """
{ households { id
  contentTonies { id title lock imageUrl series { name } tune { item { title } } }
  creativeTonies { id tune { item { title } } }
} }
"""
CHAPTER_QUERY = """
{ households { id contentTonies { id chapters { name } secondsPresent } } }
"""


class ToniesError(Exception):
    """The cloud could not be reached or refused a request."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class ToniesAuthError(ToniesError):
    """Email address or password is wrong."""


class ToniesClient:
    """Talks to the login server and the cloud."""

    def __init__(self, session: aiohttp.ClientSession, username: str, password: str) -> None:
        self._session = session
        self._username = username
        self._password = password
        self._access: str | None = None
        self._refresh: str | None = None
        self._expires = 0.0
        self._lock = asyncio.Lock()
        self._rejected = False

    # ---------- login ----------
    async def _fetch_token(self, grant: dict[str, str]) -> None:
        data = {"client_id": CLIENT_ID, "scope": "openid", **grant}
        try:
            async with self._session.post(
                TOKEN_URL, data=data, timeout=TIMEOUT, allow_redirects=False
            ) as resp:
                try:
                    body = await resp.json(content_type=None)
                except ValueError:
                    body = None
                status = resp.status
        except (aiohttp.ClientError, TimeoutError) as err:
            raise ToniesError(f"Login server not reachable: {type(err).__name__}") from err
        if not isinstance(body, dict):
            body = {}
        if body.get("error") == "invalid_grant" or status == 401:
            raise ToniesAuthError("Login rejected", status)
        if status != 200 or not body.get("access_token"):
            raise ToniesError(f"Login server answered with status {status}", status)
        self._access = body["access_token"]
        self._refresh = body.get("refresh_token")
        self._expires = time.monotonic() + max(30, int(body.get("expires_in") or 300) - 30)

    async def async_login(self) -> None:
        """Log in with email address and password."""
        if self._rejected:  # repeated attempts with a wrong password could lock the account
            raise ToniesAuthError("Login rejected")
        try:
            await self._fetch_token(
                {"grant_type": "password", "username": self._username, "password": self._password}
            )
        except ToniesAuthError:
            self._rejected = True
            raise

    async def _token(self) -> str:
        async with self._lock:
            if self._access and time.monotonic() < self._expires:
                return self._access
            if self._refresh:
                refresh, self._refresh = self._refresh, None
                try:
                    await self._fetch_token({"grant_type": "refresh_token", "refresh_token": refresh})
                except ToniesAuthError:
                    pass  # session expired, log in again
                except ToniesError:
                    self._refresh = refresh
                    raise
                else:
                    return self._access or ""
            await self.async_login()
            return self._access or ""

    async def async_fresh_token(self) -> tuple[str, float]:
        """Return a token for the live connection and the seconds it is still valid."""
        if self._expires - time.monotonic() < 200:
            self._expires = 0
        token = await self._token()
        return token, self._expires + 30 - time.monotonic()

    # ---------- requests ----------
    async def _request(self, method: str, path: str, payload: Any = None) -> Any:
        for attempt in (1, 2):
            token = await self._token()
            headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
            try:
                async with self._session.request(
                    method, f"{API_URL}{path}", headers=headers, json=payload, timeout=TIMEOUT
                ) as resp:
                    if resp.status == 401 and attempt == 1:
                        if self._access == token:
                            self._expires = 0
                        continue
                    if resp.status == 401:
                        raise ToniesError("Access refused", 401)
                    if resp.status >= 400:
                        raise ToniesError(f"{method} answered with status {resp.status}", resp.status)
                    if resp.status == 204:
                        return None
                    try:
                        return await resp.json(content_type=None)
                    except ValueError as err:
                        if method == "GET":
                            raise ToniesError("Unreadable answer") from err
                        return None
            except (aiohttp.ClientError, TimeoutError) as err:
                raise ToniesError(f"Cloud not reachable: {type(err).__name__}") from err
        raise ToniesError("Access refused", 401)

    async def _list(self, path: str) -> list[dict[str, Any]]:
        data = await self._request("GET", path)
        if not isinstance(data, list):
            raise ToniesError("Unexpected answer")
        return [x for x in data if isinstance(x, dict) and x.get("id")]

    async def _graphql(self, query: str, variables: dict[str, Any] | None = None) -> dict[str, Any]:
        body = await self._request("POST", "/graphql", {"query": query, "variables": variables or {}})
        data = body.get("data") if isinstance(body, dict) else None
        if not isinstance(data, dict):
            raise ToniesError("Query refused")
        return data

    async def async_me(self) -> dict[str, Any]:
        return await self._request("GET", "/me") or {}

    async def async_households(self) -> list[dict[str, Any]]:
        return await self._list("/households")

    async def _allowed(self, path: str) -> list[dict[str, Any]]:
        """Guests of a household may not see everything."""
        try:
            return await self._list(path)
        except ToniesError as err:
            if err.status == 403:
                return []
            raise

    async def async_boxes(self, household: str) -> list[dict[str, Any]]:
        return await self._allowed(f"/households/{household}/tonieboxes")

    async def async_creatives(self, household: str) -> list[dict[str, Any]]:
        return await self._allowed(f"/households/{household}/creativetonies")

    async def async_creative(self, household: str, tonie: str) -> dict[str, Any]:
        return await self._request("GET", f"/households/{household}/creativetonies/{tonie}") or {}

    async def async_collection(self) -> tuple[list[dict[str, Any]], dict[str, str]]:
        """Return all content tonies and the assigned tunes by tonie id."""
        tunes: dict[str, str] = {}
        simple: list[dict[str, Any]] | None = None
        simple_error: ToniesError | None = None
        try:
            simple = []
            for house in (await self._graphql(SIMPLE_QUERY)).get("households") or []:
                for kind in ("contentTonies", "creativeTonies"):
                    for tonie in house.get(kind) or []:
                        title = ((tonie.get("tune") or {}).get("item") or {}).get("title")
                        if title:
                            tunes[tonie["id"]] = title
                        if kind == "contentTonies":
                            simple.append({**tonie, "householdId": house["id"]})
        except ToniesAuthError:
            raise
        except ToniesError as err:
            simple, simple_error = None, err
        try:
            nodes: list[dict[str, Any]] = []
            cursor: str | None = None
            for _ in range(50):
                page = (await self._graphql(CONTENT_QUERY, {"cursor": cursor})).get("myContentTonies")
                if not isinstance(page, dict):
                    raise ToniesError("Query refused")
                nodes += [e["node"] for e in page.get("edges") or [] if e and e.get("node")]
                info = page.get("pageInfo") or {}
                cursor = info.get("endCursor")
                if not info.get("hasNextPage") or not cursor:
                    break
            if nodes and not any(n.get("chapters") for n in nodes):
                await self._add_chapters(nodes)
            return nodes, tunes
        except ToniesAuthError:
            raise
        except ToniesError as err:
            if simple is None:
                raise err from simple_error
            return simple, tunes

    async def _add_chapters(self, nodes: list[dict[str, Any]]) -> None:
        """Some accounts get chapters only by household, with names and the total length."""
        try:
            houses = (await self._graphql(CHAPTER_QUERY)).get("households") or []
        except ToniesAuthError:
            raise
        except ToniesError:
            return
        found = {t["id"]: t for h in houses for t in h.get("contentTonies") or []}
        for node in nodes:
            more = found.get(node.get("id")) or {}
            node["chapters"] = more.get("chapters") or []
            node["secondsPresent"] = more.get("secondsPresent")

    async def async_playback_info(self, box: str, tonie: str, version: int) -> dict[str, Any]:
        """Title and chapters of the figure on a Toniebox 2."""
        data = await self._request("GET", f"/playback-info/{box}/{tonie}?contentVersion={version}")
        return data if isinstance(data, dict) else {}

    async def async_bedtimes(self, household: str, box: str) -> list[dict[str, Any]]:
        """Bedtimes of a Toniebox 2 as set in the app."""
        data = await self._request("GET", f"/households/{household}/tonieboxes/{box}/bedtime-schedules")
        if isinstance(data, dict):
            data = data.get("results") or data.get("bedtimeSchedules")
        return [x for x in data or [] if isinstance(x, dict) and x.get("id")]

    async def async_save_bedtime(
        self, household: str, box: str, bedtime: str | None, fields: dict[str, Any]
    ) -> None:
        path = f"/households/{household}/tonieboxes/{box}/bedtime-schedules"
        await self._request("PATCH" if bedtime else "POST", f"{path}/{bedtime}" if bedtime else path, fields)

    async def async_delete_bedtime(self, household: str, box: str, bedtime: str) -> None:
        await self._request("DELETE", f"/households/{household}/tonieboxes/{box}/bedtime-schedules/{bedtime}")

    async def async_notifications(self) -> list[dict[str, Any]]:
        return await self._list("/notifications")

    async def async_read_notification(self, notification: str) -> None:
        await self._request("PATCH", f"/notifications/{notification}", {"read": True})

    # ---------- changes ----------
    async def async_update_box(self, household: str, box: str, fields: dict[str, Any]) -> dict[str, Any] | None:
        return await self._request("PATCH", f"/households/{household}/tonieboxes/{box}", fields)

    async def async_update_creative(
        self, household: str, tonie: str, fields: dict[str, Any]
    ) -> dict[str, Any] | None:
        return await self._request("PATCH", f"/households/{household}/creativetonies/{tonie}", fields)

    async def async_add_chapter(
        self, household: str, tonie: str, title: str, file_id: str
    ) -> dict[str, Any] | None:
        return await self._request(
            "POST",
            f"/households/{household}/creativetonies/{tonie}/chapters",
            {"title": title, "file": file_id},
        )

    async def async_lock_tonie(self, household: str, tonie: str, locked: bool) -> None:
        await self._request("PATCH", f"/households/{household}/contenttonies/{tonie}", {"lock": locked})

    async def async_remove_tune(self, household: str, tonie: str) -> None:
        await self._request("DELETE", f"/households/{household}/tonie/{tonie}/tune")

    async def async_upload(self, file: BinaryIO, filename: str, content_type: str) -> str:
        """Upload audio and return its file id. The audio itself goes to the storage behind the cloud."""
        ticket = await self._request("POST", "/file", {}) or {}
        request, file_id = ticket.get("request") or {}, ticket.get("fileId")
        url = request.get("url") or ""
        if not file_id or not url.startswith("https://"):
            raise ToniesError("No upload address received")
        form = aiohttp.FormData()
        for key, value in (request.get("fields") or {}).items():
            form.add_field(key, str(value))
        form.add_field("file", file, filename=filename, content_type=content_type)
        try:
            async with self._session.post(
                url, data=form, timeout=UPLOAD_TIMEOUT, allow_redirects=False
            ) as resp:
                if resp.status >= 300:
                    raise ToniesError(f"Upload answered with status {resp.status}", resp.status)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise ToniesError(f"Upload failed: {type(err).__name__}") from err
        return file_id
