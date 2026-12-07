"""A small YouTube Data API v3 client on the standard library (urllib), for scripts/publish.py.

No Google client library. The refresh token is exchanged once per run for a short-lived access
token; neither is ever printed, logged, put in a URL or put in an exception message.

Uploads use the resumable protocol: one session is opened with the metadata, then the file goes up
in chunks. A chunk that fails with a 5xx or a dropped connection is resumed in the same session
after asking Google how many bytes it holds. One session can only ever make one video, so a retry
never posts twice.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

TOKEN_URL = "https://oauth2.googleapis.com/token"
API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3"
CHUNK = 32 * 1024 * 1024  # a multiple of 256 KiB, as the resumable protocol requires
RETRIES = 6
QUOTA_REASONS = {"quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded", "uploadLimitExceeded"}

# Quota cost per call, from https://developers.google.com/youtube/v3/determine_quota_cost
# (checked 2026-12-03). videos.insert no longer draws on the 10,000-unit pool: it has its own
# bucket of 100 calls a day, 1 per call. Everything else below draws on the 10,000-unit pool.
COSTS = {
    "videos.insert": 0,  # own bucket, counted separately (see Budget.inserts)
    "videos.update": 50,
    "videos.delete": 50,
    "videos.list": 1,
    "thumbnails.set": 50,
    "captions.insert": 400,
    "playlistItems.insert": 50,
    "playlistItems.list": 1,
    "playlists.insert": 50,
    "playlists.list": 1,
    "channels.list": 1,
}


class YouTubeError(Exception):
    def __init__(self, message: str, status: int = 0, reasons: tuple[str, ...] = ()) -> None:
        super().__init__(message)
        self.status, self.reasons = status, reasons

    @property
    def quota(self) -> bool:
        return bool(QUOTA_REASONS & set(self.reasons))


class QuotaExceeded(YouTubeError):
    pass


@dataclass
class Response:
    status: int
    headers: dict[str, str]
    body: bytes

    def json(self) -> Any:
        return json.loads(self.body or b"{}")


Send = Callable[[str, str, dict[str, str], bytes | None], Response]


def urllib_send(method: str, url: str, headers: dict[str, str], body: bytes | None) -> Response:
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return Response(r.status, {k.lower(): v for k, v in r.headers.items()}, r.read())
    except urllib.error.HTTPError as e:  # 308 (resume incomplete) lands here too
        return Response(e.code, {k.lower(): v for k, v in (e.headers or {}).items()}, e.read() or b"")


def _error(r: Response, what: str) -> YouTubeError:
    reasons: tuple[str, ...] = ()
    message = ""
    try:
        err = r.json().get("error", {})
        if isinstance(err, dict):
            reasons = tuple(e.get("reason", "") for e in err.get("errors", []) if isinstance(e, dict))
            message = str(err.get("message", ""))[:300]
        else:  # the token endpoint: {"error": "invalid_grant", ...}
            reasons = (str(err),)
    except ValueError:
        pass
    cls = QuotaExceeded if QUOTA_REASONS & set(reasons) else YouTubeError
    return cls(f"{what}: HTTP {r.status} {','.join(reasons)} {message}".strip(), r.status, reasons)


def access_token(client_id: str, client_secret: str, refresh_token: str, send: Send = urllib_send) -> str:
    body = urllib.parse.urlencode({
        "client_id": client_id, "client_secret": client_secret,
        "refresh_token": refresh_token, "grant_type": "refresh_token",
    }).encode()
    r = send("POST", TOKEN_URL, {"Content-Type": "application/x-www-form-urlencoded"}, body)
    if r.status != 200 or "access_token" not in r.json():
        raise _error(r, "token exchange refused")
    return r.json()["access_token"]


@dataclass
class Budget:
    """The run's share of the day's quota: `units` from the 10,000-unit pool, `inserts` from the
    100-a-day videos.insert bucket."""

    units: int
    inserts: int
    spent: int = 0
    uploaded: int = 0
    log: list[str] = field(default_factory=list)

    def can(self, units: int, inserts: int = 0) -> bool:
        return self.spent + units <= self.units and self.uploaded + inserts <= self.inserts

    def spend(self, op: str) -> None:
        if op == "videos.insert":
            self.uploaded += 1
        self.spent += COSTS[op]
        self.log.append(op)


class YouTube:
    # Access tokens live an hour; a run that renders before it uploads outlives one.
    TOKEN_MAX_AGE = 45 * 60

    def __init__(self, token: str, budget: Budget, send: Send = urllib_send, sleep=time.sleep,
                 refresh=None, clock=time.monotonic) -> None:
        self._token = token
        self.budget = budget
        self._send = send
        self._sleep = sleep
        self._refresh = refresh  # () -> new access token, or None
        self._clock = clock
        self._issued = clock()

    def _renew(self) -> bool:
        if self._refresh is None:
            return False
        self._token = self._refresh()
        self._issued = self._clock()
        return True

    # -- plumbing ---------------------------------------------------------------------------

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        if self._clock() - self._issued > self.TOKEN_MAX_AGE:
            self._renew()
        h = {"Authorization": f"Bearer {self._token}"}
        h.update(extra or {})
        return h

    def _call(self, op: str, method: str, url: str, body: Any = None, *, raw: bytes | None = None,
              ctype: str = "application/json; charset=UTF-8") -> Any:
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        extra = {"Content-Type": ctype} if data is not None else None
        headers = self._headers(extra)
        renewed = False
        for attempt in range(RETRIES):
            try:
                r = self._send(method, url, headers, data)
            except OSError:
                r = Response(0, {}, b"")
            if r.status in (200, 201, 204):
                self.budget.spend(op)
                return r.json() if r.body else {}
            if r.status == 401 and not renewed and self._renew():
                renewed = True  # expired token: renew once and send again
                headers = self._headers(extra)
                continue
            if r.status in (400, 401, 403, 404):
                self.budget.spend(op)
                raise _error(r, op)
            if attempt < RETRIES - 1:  # 429, 5xx, dropped connection
                self._sleep(min(60, 2 ** attempt * 2))
        raise _error(r, op)

    def _get(self, op: str, path: str, **params: Any) -> Any:
        return self._call(op, "GET", f"{API}/{path}?{urllib.parse.urlencode(params)}")

    # -- reads ------------------------------------------------------------------------------

    def my_channel(self) -> dict[str, str]:
        """{id, title} of the channel the refresh token belongs to (1 unit, read-only)."""
        ch = self._get("channels.list", "channels", part="snippet", mine="true")
        items = ch.get("items") or []
        if not items:
            raise YouTubeError("this account has no YouTube channel")
        return {"id": items[0]["id"], "title": items[0]["snippet"]["title"]}

    def recent_uploads(self, limit: int = 50) -> list[dict[str, str]]:
        """[{video_id, title}] of the channel's most recent uploads, private and scheduled ones
        included (the owner sees them in the uploads playlist)."""
        ch = self._get("channels.list", "channels", part="contentDetails", mine="true")
        items = ch.get("items") or []
        if not items:
            raise YouTubeError("this account has no YouTube channel")
        uploads = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        r = self._get("playlistItems.list", "playlistItems", part="snippet", playlistId=uploads,
                      maxResults=min(50, limit))
        return [{"video_id": i["snippet"]["resourceId"]["videoId"], "title": i["snippet"]["title"]}
                for i in r.get("items", [])]

    def video(self, video_id: str) -> dict:
        r = self._get("videos.list", "videos", part="snippet,status", id=video_id)
        items = r.get("items") or []
        if not items:
            raise YouTubeError(f"video {video_id} not found on this channel", 404)
        return items[0]

    def playlists(self) -> list[dict]:
        out, token = [], None
        while True:
            params = {"part": "snippet", "mine": "true", "maxResults": 50}
            if token:
                params["pageToken"] = token
            r = self._get("playlists.list", "playlists", **params)
            out += r.get("items", [])
            token = r.get("nextPageToken")
            if not token:
                return out

    def playlist_video_ids(self, playlist_id: str) -> list[str]:
        out, token = [], None
        while True:
            params = {"part": "contentDetails", "playlistId": playlist_id, "maxResults": 50}
            if token:
                params["pageToken"] = token
            r = self._get("playlistItems.list", "playlistItems", **params)
            out += [i["contentDetails"]["videoId"] for i in r.get("items", [])]
            token = r.get("nextPageToken")
            if not token:
                return out

    # -- writes -----------------------------------------------------------------------------

    def update_video(self, body: dict, parts: str = "snippet,status") -> dict:
        return self._call("videos.update", "PUT", f"{API}/videos?part={parts}", body)

    def delete_video(self, video_id: str) -> dict:
        """videos.delete (50 units). Deleting a video also takes it out of every playlist."""
        return self._call("videos.delete", "DELETE", f"{API}/videos?id={urllib.parse.quote(video_id)}")

    def create_playlist(self, title: str, description: str, privacy: str) -> dict:
        body = {"snippet": {"title": title, "description": description, "defaultLanguage": "en"},
                "status": {"privacyStatus": privacy}}
        return self._call("playlists.insert", "POST", f"{API}/playlists?part=snippet,status", body)

    def add_to_playlist(self, playlist_id: str, video_id: str, position: int | None = None) -> dict:
        snippet: dict[str, Any] = {"playlistId": playlist_id,
                                   "resourceId": {"kind": "youtube#video", "videoId": video_id}}
        if position is not None:
            snippet["position"] = position
        try:
            return self._call("playlistItems.insert", "POST", f"{API}/playlistItems?part=snippet",
                              {"snippet": snippet})
        except YouTubeError as e:
            if position is None or e.quota or e.status != 400:
                raise
            del snippet["position"]  # the playlist is not sorted by hand: append instead
            return self._call("playlistItems.insert", "POST", f"{API}/playlistItems?part=snippet",
                              {"snippet": snippet})

    def set_thumbnail(self, video_id: str, image: Path) -> dict:
        ctype = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
        url = f"{UPLOAD}/thumbnails/set?videoId={urllib.parse.quote(video_id)}&uploadType=media"
        return self._call("thumbnails.set", "POST", url, raw=image.read_bytes(), ctype=ctype)

    def insert_captions(self, video_id: str, srt: Path, language: str = "en", name: str = "") -> dict:
        boundary = f"dcf{uuid.uuid4().hex}"
        meta = json.dumps({"snippet": {"videoId": video_id, "language": language, "name": name}})
        raw = (f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
               f"--{boundary}\r\nContent-Type: application/octet-stream\r\n\r\n").encode()
        raw += srt.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        url = f"{UPLOAD}/captions?part=snippet&uploadType=multipart"
        return self._call("captions.insert", "POST", url, raw=raw,
                          ctype=f"multipart/related; boundary={boundary}")

    def upload(self, path: Path, metadata: dict, progress: Callable[[int, int], None] | None = None) -> dict:
        """videos.insert, resumable. Returns the video resource."""
        total = path.stat().st_size
        url = f"{UPLOAD}/videos?uploadType=resumable&part=snippet,status"
        headers = self._headers({"Content-Type": "application/json; charset=UTF-8",
                                 "X-Upload-Content-Length": str(total),
                                 "X-Upload-Content-Type": "video/mp4"})
        body = json.dumps(metadata).encode()
        session = None
        for attempt in range(RETRIES):
            try:
                r = self._send("POST", url, headers, body)
            except OSError:
                r = Response(0, {}, b"")
            if r.status == 200 and r.headers.get("location"):
                session = r.headers["location"]
                break
            if r.status in (400, 401, 403, 404):
                raise _error(r, "videos.insert")
            self._sleep(min(60, 2 ** attempt * 2))
        if session is None:
            raise _error(r, "videos.insert (opening the session)")
        self.budget.spend("videos.insert")  # the session exists: count it whatever happens next

        offset, failures = 0, 0
        with path.open("rb") as f:
            while True:
                f.seek(offset)
                chunk = f.read(CHUNK)
                end = offset + len(chunk) - 1
                h = self._headers({"Content-Length": str(len(chunk)),
                                   "Content-Range": f"bytes {offset}-{end}/{total}"})
                try:
                    r = self._send("PUT", session, h, chunk)
                except OSError:
                    r = Response(0, {}, b"")
                if r.status in (200, 201):
                    return r.json()
                if r.status == 308:
                    offset = _next_offset(r)
                    failures = 0
                    if progress:
                        progress(offset, total)
                    continue
                if r.status in (400, 401, 403, 404):
                    raise _error(r, "videos.insert (sending the file)")
                failures += 1
                if failures >= RETRIES:
                    raise _error(r, "videos.insert (gave up resuming)")
                self._sleep(min(60, 2 ** failures * 2))
                status = self._resume_status(session, total, offset)
                if isinstance(status, dict):
                    return status
                offset = status

    def _resume_status(self, session: str, total: int, offset: int) -> dict | int:
        """Ask Google how much of the file it holds: the finished video, or the next offset
        (`offset` unchanged when it cannot be asked)."""
        try:
            r = self._send("PUT", session, self._headers({"Content-Length": "0",
                                                          "Content-Range": f"bytes */{total}"}), b"")
        except OSError:
            return offset
        if r.status in (200, 201):
            return r.json()
        if r.status == 308:
            return _next_offset(r)
        return offset


def _next_offset(r: Response) -> int:
    rng = r.headers.get("range")  # "bytes=0-1234"
    return int(rng.rsplit("-", 1)[1]) + 1 if rng else 0
