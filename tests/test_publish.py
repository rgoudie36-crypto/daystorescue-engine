import copy
"""No-network tests for the YouTube publisher: the queue, the schedule, the quota budget,
idempotency through state.json, and the dry-run plan."""

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import publish  # noqa: E402
import yt_api  # noqa: E402

NOW = datetime(2026, 12, 3, 5, 37, tzinfo=UTC)


@pytest.fixture
def q():
    return publish.load_queue()


def empty():
    return {"items": {}}


def write_queue(tmp_path, items, settings=None):
    import yaml
    p = tmp_path / "queue.yaml"
    p.write_text(yaml.safe_dump({"settings": settings or {}, "items": items}))
    return p


# -- the queue --------------------------------------------------------------------------------


def test_seed_queue_parses(q):
    kinds = [i.kind for i in q.items]
    assert kinds.count("update") == 3 and kinds.count("episode") == 10
    assert kinds.count("short") == 45 and kinds.count("playlist") == 2
    ep04 = q.by_id("ep04")
    assert ep04.description.startswith("In June 2018, twelve boys")
    assert "pinned comment" not in ep04.description.splitlines()[0]
    assert "thai cave rescue" in ep04.tags
    assert ep04.publish_at == datetime(2026, 12, 5, 17, tzinfo=UTC)
    assert q.by_id("ep01").video_id == "YWZfgJrn9vg"
    assert q.by_id("short-ep04-plan").segments == [(775.25, 781.55), (741.55, 752.05), (767.72, 774.85)]


def test_section_reads_between_the_rules():
    text = publish.section(ROOT / "episodes" / "ep05-description.md", "Description")
    assert text.startswith("The true story behind")
    assert "---" not in text


def test_short_description_names_the_episode(q):
    item = q.by_id("short-ep04-found")
    text = publish.short_description(q, item, "abcdefghijk")
    assert text.startswith(publish.SHORT_DESCRIPTION)
    assert "Full episode: 12 Boys Trapped in a Flooding Cave" in text
    assert "https://youtu.be/abcdefghijk" in text


@pytest.mark.parametrize("bad, message", [
    ({"id": "a", "kind": "nope"}, "kind"),
    ({"id": "e", "kind": "episode", "yaml": "episodes/ep04-thai-cave.yaml", "title": "x" * 101,
      "publish_at": "2026-12-05T17:00:00Z"}, "title"),
    ({"id": "e", "kind": "episode", "yaml": "episodes/ep04-thai-cave.yaml", "title": "T",
      "publish_at": "2026-12-05T17:00:00"}, "time zone"),
])
def test_bad_items_are_refused(tmp_path, bad, message):
    with pytest.raises(publish.QueueError, match=message):
        publish.load_queue(write_queue(tmp_path, [bad]))


def test_titles_must_be_unique(tmp_path):
    ep = {"kind": "episode", "yaml": "episodes/ep04-thai-cave.yaml", "title": "Same",
          "publish_at": "2026-12-05T17:00:00Z"}
    with pytest.raises(publish.QueueError, match="same title"):
        publish.load_queue(write_queue(tmp_path, [{"id": "a", **ep}, {"id": "b", **ep}]))


# -- the schedule -----------------------------------------------------------------------------


def test_no_short_before_its_parent(q):
    for item in q.items:
        if item.kind == "short":
            parent = q.parent(item)
            if parent.kind == "episode":
                assert item.publish_at > parent.publish_at, item.id


# experiment 15's anniversary Shorts publish on their date even when it already has a Short
ANNIVERSARY = {"short-ep11-anniversary"}


def test_one_short_a_day_at_17_utc(q):
    shorts = [i for i in q.items if i.kind == "short"]
    days = [i.publish_at.date() for i in shorts if i.id not in ANNIVERSARY]
    assert len(set(days)) == len(days)
    assert all(i.publish_at.hour == 17 for i in shorts)
    assert min(days).isoformat() == "2026-12-05"


def test_a_short_before_its_parent_is_refused(tmp_path):
    items = [{"id": "ep", "kind": "episode", "yaml": "episodes/ep04-thai-cave.yaml", "title": "E",
              "publish_at": "2026-12-05T17:00:00Z"},
             {"id": "s", "kind": "short", "parent": "ep", "segments": "1-2", "hook": "H", "title": "S",
              "publish_at": "2026-12-05T17:00:00Z"}]
    with pytest.raises(publish.QueueError, match="before its parent"):
        publish.load_queue(write_queue(tmp_path, items))


def test_first_run_renders_one_episode_and_cuts_its_shorts(q):
    p = publish.plan(q, empty(), NOW)
    assert p["stem"] == "ep04-thai-cave"
    assert [i.id for i in p["batch"]] == ["ep04", "short-ep04-found", "short-ep04-coldopen",
                                          "short-ep04-plan", "short-ep04-lastday"]
    assert len(p["updates"]) == 3
    assert "short-ep01-note" in [i.id for i in p["waiting"]]


def test_next_run_takes_the_next_episode(q):
    state = {"items": {i: {"video_id": f"vid{n:08d}", "steps": {"thumbnail": "done", "captions": "done",
                                                                 "playlist": "done"}}
                       for n, i in enumerate(["ep04", "short-ep04-found", "short-ep04-coldopen",
                                              "short-ep04-plan", "short-ep04-lastday"])}}
    p = publish.plan(q, state, NOW)
    assert p["stem"] == "ep01-chile-mine"
    assert [i.id for i in p["batch"]] == ["short-ep01-note", "short-ep01-ration", "short-ep01-capsule"]


def test_ep05_shorts_wait_for_ep05(tmp_path):
    items = [{"id": "ep", "kind": "episode", "yaml": "episodes/ep05-andes.yaml", "title": "E",
              "publish_at": "2026-12-16T17:00:00Z"},
             {"id": "s", "kind": "short", "parent": "ep", "segments": "1-2", "hook": "H", "title": "S",
              "publish_at": "2026-12-17T17:00:00Z"}]
    q = publish.load_queue(write_queue(tmp_path, items))
    later = datetime(2026, 12, 10, tzinfo=UTC)
    assert not publish.eligible(q, empty(), q.by_id("s"))
    p = publish.plan(q, empty(), later)
    assert [i.id for i in p["batch"]] == ["ep", "s"]  # the parent goes up first in the same run


def test_future_times_are_scheduled(q):
    when, note = publish.effective_time(q, empty(), q.by_id("ep04"), NOW)
    assert when == datetime(2026, 12, 5, 17, tzinfo=UTC) and note == "scheduled"
    meta = publish.metadata(q, empty(), q.by_id("ep04"), when)
    assert meta["status"] == {"privacyStatus": "private", "publishAt": "2026-12-05T17:00:00Z",
                              "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}
    assert meta["snippet"]["categoryId"] == "27" and meta["snippet"]["defaultLanguage"] == "en"


def test_late_episode_goes_public_now(q):
    late = datetime(2026, 12, 6, 6, tzinfo=UTC)
    when, _ = publish.effective_time(q, empty(), q.by_id("ep04"), late)
    assert when is None
    assert publish.metadata(q, empty(), q.by_id("ep04"), None)["status"]["privacyStatus"] == "public"


def test_late_short_takes_the_next_free_slot_after_its_parent(q):
    late = datetime(2026, 12, 8, 6, tzinfo=UTC)  # ep04 went up late, public now
    state = {"items": {"ep04": {"video_id": "v0000000004", "publish_at": "2026-12-08T06:00:00Z"}}}
    when, note = publish.effective_time(q, state, q.by_id("short-ep04-found"), late)
    # 8 Dec is ep02-coldopen's day, 9 Dec ep04-plan's...: every day to 9 Jan is taken, 10 Jan is free
    # (episodes 10 and 11 leave gaps: their Shorts are 5 days apart)
    assert when == datetime(2027, 1, 10, 17, tzinfo=UTC)
    assert note.startswith("late")


# -- quota ------------------------------------------------------------------------------------


def test_costs_match_googles_table():
    assert yt_api.COSTS["videos.update"] == 50
    assert yt_api.COSTS["thumbnails.set"] == 50
    assert yt_api.COSTS["playlistItems.insert"] == 50
    assert yt_api.COSTS["videos.insert"] == 0  # its own 100-a-day bucket


def test_budget_stops_before_overspending():
    b = yt_api.Budget(units=120, inserts=1)
    assert b.can(51, 1)
    b.spend("videos.update")
    b.spend("videos.list")
    b.spend("videos.insert")
    assert b.spent == 51 and b.uploaded == 1
    assert not b.can(1, 1)  # the upload bucket is used
    assert b.can(51) and not b.can(70)


def test_first_run_estimate_is_well_under_the_daily_pool(q):
    units, inserts = publish.estimate(publish.plan(q, empty(), NOW))
    assert units < q.settings["budget_units"] < 10_000
    assert inserts <= q.settings["max_uploads"] <= 100


# -- a run against a fake YouTube ---------------------------------------------------------------


class FakeYouTube:
    def __init__(self, budget, existing=None):
        self.budget = budget
        self.calls = []
        self.existing = existing or {}
        self.n = 0

    def _spend(self, op):
        self.budget.spend(op)
        self.calls.append(op)

    def recent_uploads(self):
        self._spend("channels.list")
        self._spend("playlistItems.list")
        return [{"title": t, "video_id": v} for t, v in self.existing.items()]

    def video(self, vid):
        self._spend("videos.list")
        return {"snippet": {"title": "Old", "description": "D", "categoryId": "27", "tags": ["a"]},
                "status": {"privacyStatus": "public", "madeForKids": True, "selfDeclaredMadeForKids": True}}

    def update_video(self, body):
        self._spend("videos.update")
        self.last_update = body

    def upload(self, path, meta):
        self._spend("videos.insert")
        self.n += 1
        return {"id": f"new{self.n:08d}", "status": dict(meta["status"])}

    def set_thumbnail(self, vid, image):
        self._spend("thumbnails.set")

    def insert_captions(self, vid, srt):
        self._spend("captions.insert")

    def playlists(self):
        self._spend("playlists.list")
        return []

    def create_playlist(self, title, description, privacy):
        self._spend("playlists.insert")
        return {"id": "PL" + title.replace(" ", "")}

    def playlist_video_ids(self, pid):
        self._spend("playlistItems.list")
        return []

    def add_to_playlist(self, pid, vid, position=None):
        self._spend("playlistItems.insert")


class FakeMedia:
    def __init__(self, tmp_path):
        self.tmp = tmp_path
        self.prepared = []

    def prepare(self, stem):
        self.prepared.append(stem)

    def file_for(self, item):
        f = self.tmp / f"{item.id}.mp4"
        f.write_bytes(b"x")
        return f

    def done(self, item):
        pass


def run_once(q, state, tmp_path, existing=None, units=5000):
    yt = FakeYouTube(yt_api.Budget(units=units, inserts=12), existing)
    media = FakeMedia(tmp_path)
    publish.Publisher(q, state, yt, NOW, tmp_path / "state.json", media).run()
    return yt, media


def test_run_updates_uploads_and_records_state(q, tmp_path):
    state = empty()
    yt, media = run_once(q, state, tmp_path)
    assert media.prepared == ["ep04-thai-cave"]
    assert yt.calls.count("videos.insert") == 5
    assert yt.calls.count("videos.update") == 3
    assert yt.last_update["status"]["selfDeclaredMadeForKids"] is False
    assert "madeForKids" not in yt.last_update["status"]  # read-only
    assert yt.last_update["snippet"]["description"] == "D"  # kept, not wiped
    saved = json.loads((tmp_path / "state.json").read_text())
    assert saved["items"]["ep04"]["video_id"] and saved["items"]["ep04"]["steps"]["thumbnail"] == "done"
    assert saved["items"]["ep01"]["status"] == "updated"
    assert yt.budget.spent < 5000


def test_second_run_never_uploads_the_same_item_twice(q, tmp_path):
    state = empty()
    run_once(q, state, tmp_path)
    first = {k: v.get("video_id") for k, v in state["items"].items()}
    yt, media = run_once(q, publish.load_state(tmp_path / "state.json"), tmp_path)
    assert media.prepared == ["ep01-chile-mine"]  # the next episode, not ep04 again
    assert yt.calls.count("videos.update") == 0
    after = publish.load_state(tmp_path / "state.json")
    for k, v in first.items():
        assert after["items"][k].get("video_id") == v


def test_a_title_already_on_the_channel_is_adopted_not_uploaded(q, tmp_path):
    state = empty()
    yt, _ = run_once(q, state, tmp_path, existing={"12 Boys Trapped in a Flooding Cave": "crashed0004"})
    assert state["items"]["ep04"]["video_id"] == "crashed0004"
    assert state["items"]["ep04"]["status"] == "adopted"
    assert yt.calls.count("videos.insert") == 4  # the four Shorts only


def test_run_stops_at_the_budget(q, tmp_path):
    state = empty()
    yt, _ = run_once(q, state, tmp_path, units=200)
    assert yt.budget.spent <= 200
    assert yt.calls.count("videos.update") == 3
    assert "ep04" not in state["items"] or not state["items"]["ep04"].get("video_id")


# -- subtitles remap and dry run ----------------------------------------------------------------


def test_remap_follows_a_shifted_render():
    ref = [(0.6, 3.0, "one"), (3.2, 6.0, "two"), (6.4, 9.0, "three")]
    new = [(0.6, 3.1, "one"), (3.4, 6.2, "two"), (6.7, 9.3, "three")]
    assert publish.remap([(3.2, 6.05)], ref, ref) == [(3.2, 6.05)]
    a, b = publish.remap([(3.2, 6.05)], ref, new)[0]
    assert a == pytest.approx(3.4) and b == pytest.approx(6.25)
    a, b = publish.remap([(3.2, 9.05)], ref, new)[0]
    assert a == pytest.approx(3.4) and b == pytest.approx(9.35)
    with pytest.raises(publish.QueueError):
        publish.remap([(3.2, 6.0)], ref, [(0.6, 3.0, "one"), (3.2, 6.0, "changed")])


def test_dry_run_prints_the_plan_without_secrets(capsys, monkeypatch, tmp_path):
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(yt_api, "urllib_send", lambda *a: pytest.fail("network used"))
    state = tmp_path / "state.json"
    state.write_text('{"items": {}}')
    assert publish.main(["--dry-run", "--now", "2026-12-03T05:37:00Z", "--state", str(state)]) == 0
    out = capsys.readouterr().out
    assert "Render this run: ep04-thai-cave" in out
    assert "short-ep04-found (short): 'Found Alive After 10 Days in a Cave' -> private, publishAt 2026-12-06T17:00:00Z" in out
    assert "Estimated quota" in out


def test_no_secrets_means_a_clean_skip(capsys, monkeypatch, tmp_path):
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    state = tmp_path / "state.json"
    state.write_text('{"items": {}}')
    assert publish.main(["--state", str(state)]) == 0
    assert "not all set" in capsys.readouterr().out


def test_login_check_reports_the_channel_read_only(capsys, monkeypatch):
    import json
    for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"):
        monkeypatch.setenv(k, "x")
    calls = []

    def send(method, url, headers, body):
        calls.append((method, url))
        if "oauth2" in url or "token" in url:
            data = {"access_token": "t", "expires_in": 3600}
        elif "/channels" in url:
            data = {"items": [{"id": "UC1", "snippet": {"title": "Day Count Files"}}]}
        else:
            data = {"items": [{"snippet": {"title": "Old"}, "status": {"privacyStatus": "public"}}]}
        return yt_api.Response(200, {}, json.dumps(data).encode())

    q = publish.load_queue(publish.QUEUE)
    assert publish.check_login(q, send=send) == 0
    out = capsys.readouterr().out
    assert "Login OK: channel 'Day Count Files'" in out
    assert all(m in ("GET", "POST") for m, _ in calls)
    assert not any(m == "POST" and "googleapis.com/youtube" in u for m, u in calls)


def test_expired_access_token_is_renewed_once_and_the_call_retried():
    seen = []

    def send(method, url, headers, data):
        seen.append(headers["Authorization"])
        if headers["Authorization"] == "Bearer old":
            return yt_api.Response(401, {}, b'{"error": {"message": "expired"}}')
        return yt_api.Response(200, {}, json.dumps({"items": [{"id": "C", "snippet": {"title": "T"}}]}).encode())

    yt = yt_api.YouTube("old", yt_api.Budget(units=50, inserts=0), send=send, refresh=lambda: "new")
    assert yt.my_channel() == {"id": "C", "title": "T"}
    assert seen == ["Bearer old", "Bearer new"]


def test_access_token_renewed_before_it_ages_out():
    now = [0.0]
    seen = []

    def send(method, url, headers, data):
        seen.append(headers["Authorization"])
        return yt_api.Response(200, {}, json.dumps({"items": [{"id": "C", "snippet": {"title": "T"}}]}).encode())

    tokens = iter(["t2"])
    yt = yt_api.YouTube("t1", yt_api.Budget(units=50, inserts=0), send=send,
                        refresh=lambda: next(tokens), clock=lambda: now[0])
    yt.my_channel()
    now[0] = 50 * 60  # a long render later
    yt.my_channel()
    assert seen == ["Bearer t1", "Bearer t2"]


def test_merge_states_keeps_both_runs_items():
    theirs = {"items": {"a": {"video_id": "A1", "status": "uploaded", "steps": {"thumbnail": "done"}},
                        "b": {"video_id": "B1"}}}
    ours = {"items": {"a": {"video_id": "A1", "status": "uploaded",
                            "steps": {"thumbnail": "pending", "captions": "done"}},
                      "c": {"video_id": "C1"}}}
    merged, warnings = publish.merge_states(ours, theirs)
    assert set(merged["items"]) == {"a", "b", "c"}
    assert merged["items"]["a"]["steps"] == {"thumbnail": "done", "captions": "done"}
    assert warnings == []


def test_merge_states_flags_a_double_upload_and_keeps_mains_id():
    theirs = {"items": {"a": {"video_id": "A1"}}}
    ours = {"items": {"a": {"video_id": "A2"}}}
    merged, warnings = publish.merge_states(ours, theirs)
    assert merged["items"]["a"]["video_id"] == "A1"
    assert warnings and "A2" in warnings[0]


# -- replacing a scheduled Short ------------------------------------------------------------------

LATER = datetime(2026, 12, 8, 14, 40, tzinfo=UTC)
OLD = "fiyNOb6g-dE"


def replace_queue(tmp_path, publish_at="2026-12-09T17:00:00Z"):
    items = [{"id": "ep", "kind": "update", "video_id": "YWZfgJrn9vg", "yaml": "episodes/ep04-thai-cave.yaml",
              "title": "Parent"},
             {"id": "s", "kind": "short", "parent": "ep", "segments": "1-2", "hook": "H", "title": "S",
              "publish_at": publish_at, "playlist": "Survival Shorts", "replaces": OLD},
             {"id": "pl", "kind": "playlist", "title": "Survival Shorts", "videos": ["s", "abcdefghijk"]}]
    return publish.load_queue(write_queue(tmp_path, items))


def replace_state():
    return {"items": {"ep": {"status": "updated", "video_id": "YWZfgJrn9vg"},
                      "pl": {"status": "complete", "playlist_id": "PL1"},
                      "s": {"video_id": OLD, "publish_at": "2026-12-09T17:00:00Z", "status": "uploaded",
                            "steps": {"playlist": "done"}}}}


class ReplaceYouTube(FakeYouTube):
    """FakeYouTube with an old video on (or off) the channel, and videos.delete."""

    def __init__(self, budget, old=None):
        super().__init__(budget)
        self.old = old  # the old video's resource, or None when it is gone
        self.deleted = []
        self.playlist_adds = []

    def my_channel(self):
        self._spend("channels.list")
        return {"id": "UCours", "title": "Day Count Files"}

    def video(self, vid):
        self._spend("videos.list")
        if self.old is None or vid in self.deleted:
            raise yt_api.YouTubeError(f"video {vid} not found on this channel", 404)
        return self.old

    def delete_video(self, vid):
        self._spend("videos.delete")
        self.deleted.append(vid)

    def playlists(self):
        self._spend("playlists.list")
        return [{"id": "PLSurvivalShorts", "snippet": {"title": "Survival Shorts"}}]

    def playlist_video_ids(self, pid):
        self._spend("playlistItems.list")
        return ["abcdefghijk"]  # the old Short left the playlist when it was deleted

    def add_to_playlist(self, pid, vid, position=None):
        super().add_to_playlist(pid, vid, position)
        self.playlist_adds.append((pid, vid, position))


def old_video(privacy="private", publish_at="2026-12-09T17:00:00Z", channel="UCours"):
    status = {"privacyStatus": privacy}
    if publish_at:
        status["publishAt"] = publish_at
    return {"snippet": {"title": "S", "channelId": channel}, "status": status}


def replace_run(q, state, tmp_path, old, now=LATER):
    yt = ReplaceYouTube(yt_api.Budget(units=5000, inserts=12), old)
    media = FakeMedia(tmp_path)
    publish.Publisher(q, state, yt, now, tmp_path / "state.json", media).run()
    return yt, media


def test_replacement_is_planned_and_costed(tmp_path):
    q = replace_queue(tmp_path)
    p = publish.plan(q, replace_state(), LATER)
    assert [i.id for i in p["batch"]] == ["s"] and p["replacing"] == {"s": OLD}
    assert p["followups"] == []
    assert publish.estimate(p) == (2 + 53 + 1 + publish.REPLACE_COST, 1)


def test_replaces_must_be_a_video_id_on_a_short(tmp_path):
    items = [{"id": "u", "kind": "update", "video_id": "YWZfgJrn9vg", "replaces": "YWZfgJrn9vg"}]
    with pytest.raises(publish.QueueError, match="replaces"):
        publish.load_queue(write_queue(tmp_path, items))


def test_replacement_deletes_a_private_scheduled_video_and_uploads_the_new_cut(tmp_path):
    q, state = replace_queue(tmp_path), replace_state()
    yt, media = replace_run(q, state, tmp_path, old_video())
    assert yt.deleted == [OLD]
    assert yt.calls.index("videos.delete") < yt.calls.index("videos.insert")
    e = state["items"]["s"]
    assert e["video_id"] == "new00000001" and e["video_id"] != OLD
    assert e["publish_at"] == "2026-12-09T17:00:00Z"  # the same slot
    assert e["replaced"][0]["video_id"] == OLD and e["replaced"][0]["publish_at"] == "2026-12-09T17:00:00Z"
    assert e["steps"] == {"playlist": "done"}
    assert yt.playlist_adds == [("PLSurvivalShorts", "new00000001", 0)]
    saved = json.loads((tmp_path / "state.json").read_text())
    assert saved["items"]["s"]["video_id"] == "new00000001"
    assert publish.is_done(q.by_id("s"), state, LATER)


@pytest.mark.parametrize("old, reason", [
    (old_video(privacy="public", publish_at=None), "public"),
    (old_video(privacy="unlisted"), "unlisted"),
    (old_video(publish_at=None), "no scheduled publish time"),
    (old_video(channel="UCsomeoneelse"), "not on this channel"),
    (old_video(publish_at="2026-12-08T15:10:00Z"), "within"),
    (None, "not on YouTube"),
])
def test_replacement_refuses_anything_but_our_private_scheduled_video(tmp_path, capsys, old, reason):
    q, state = replace_queue(tmp_path), replace_state()
    yt, media = replace_run(q, state, tmp_path, old)
    assert yt.deleted == [] and "videos.insert" not in yt.calls
    e = state["items"]["s"]
    assert e["video_id"] == OLD and "replaced" not in e
    assert e["replace_skipped"]["replaces"] == OLD and reason in e["replace_skipped"]["reason"]
    assert "::error::" in capsys.readouterr().out
    # a refused replacement counts as done: later runs neither retry it nor render for it
    assert publish.is_done(q.by_id("s"), state, LATER)
    assert publish.plan(q, state, LATER)["batch"] == []


def test_rerun_after_a_replacement_does_nothing(tmp_path):
    q, state = replace_queue(tmp_path), replace_state()
    replace_run(q, state, tmp_path, old_video())
    again = publish.load_state(tmp_path / "state.json")
    yt, media = replace_run(q, again, tmp_path, old_video())
    assert yt.deleted == [] and "videos.insert" not in yt.calls and media.prepared == []
    assert again["items"]["s"]["video_id"] == "new00000001"
    assert len(again["items"]["s"]["replaced"]) == 1


def test_delete_done_but_upload_failed_uploads_on_the_next_run(tmp_path):
    q, state = replace_queue(tmp_path), replace_state()

    class Crash(ReplaceYouTube):
        def upload(self, path, meta):
            raise yt_api.QuotaExceeded("videos.insert: HTTP 403 uploadLimitExceeded", 403, ("uploadLimitExceeded",))

    yt = Crash(yt_api.Budget(units=5000, inserts=12), old_video())
    publish.Publisher(q, state, yt, LATER, tmp_path / "state.json", FakeMedia(tmp_path)).run()
    saved = publish.load_state(tmp_path / "state.json")
    assert yt.deleted == [OLD] and not saved["items"]["s"].get("video_id")
    assert saved["items"]["s"]["replaced"][0]["video_id"] == OLD
    # the old video is gone, but the uploads list still shows its title for a while: not adopted
    yt2 = ReplaceYouTube(yt_api.Budget(units=5000, inserts=12), old_video())
    yt2.existing = {"S": OLD}
    publish.Publisher(q, saved, yt2, LATER, tmp_path / "state.json", FakeMedia(tmp_path)).run()
    assert yt2.deleted == [] and yt2.calls.count("videos.insert") == 1
    assert saved["items"]["s"]["video_id"] == "new00000001"


def test_no_replacement_within_an_hour_of_publishing(tmp_path, capsys):
    q, state = replace_queue(tmp_path), replace_state()
    close = datetime(2026, 12, 9, 16, 5, tzinfo=UTC)
    p = publish.plan(q, state, close)
    assert p["batch"] == [] and p["replacing"] == {}
    yt, media = replace_run(q, state, tmp_path, old_video(), now=close)
    assert yt.calls == [] and state["items"]["s"]["video_id"] == OLD


def test_replacement_checks_the_clock_again_after_the_render(tmp_path):
    q, state = replace_queue(tmp_path), replace_state()
    yt = ReplaceYouTube(yt_api.Budget(units=5000, inserts=12), old_video())
    late = datetime(2026, 12, 9, 16, 30, tzinfo=UTC)  # the render took until here
    publish.Publisher(q, state, yt, datetime(2026, 12, 9, 14, 40, tzinfo=UTC), tmp_path / "state.json",
                      FakeMedia(tmp_path), clock=lambda: late).run()
    assert yt.deleted == [] and "videos.insert" not in yt.calls
    assert state["items"]["s"]["video_id"] == OLD


def test_merge_keeps_a_replacement_over_mains_older_id():
    theirs = {"items": {"s": {"video_id": OLD, "steps": {"playlist": "done"}}}}
    ours = {"items": {"s": {"video_id": "new00000001", "steps": {"playlist": "done"},
                            "replaced": [{"video_id": OLD}]}}}
    merged, warnings = publish.merge_states(ours, theirs)
    assert merged["items"]["s"]["video_id"] == "new00000001" and warnings == []
    half = {"items": {"s": {"status": "replacing", "replaced": [{"video_id": OLD}]}}}
    merged, _ = publish.merge_states(half, theirs)
    assert "video_id" not in merged["items"]["s"]  # deleted, upload pending: the next run uploads
    merged, _ = publish.merge_states(theirs, {"items": {"s": ours["items"]["s"]}})
    assert merged["items"]["s"]["video_id"] == "new00000001"  # a stale run never brings back the old id


def test_seed_queue_replaces_six_scheduled_shorts_in_date_order():
    q = publish.load_queue()
    state = publish.load_state()
    ids = ["short-ep04-plan", "short-ep03-lostfound", "short-ep04-lastday", "short-ep01-ration",
           "short-ep02-birds", "short-ep03-search"]
    for qid in ids:
        assert q.by_id(qid).replaces == state["items"][qid]["video_id"] or \
            q.by_id(qid).replaces in publish._replaced_ids(state["items"][qid])
    assert q.by_id("short-ep02-coldopen").get("replaces") is None
    for qid in ids:
        segs = q.by_id(qid).segments
        assert 15 <= sum(b - a for a, b in segs) <= 30, qid


def pre_replacement_state():
    """state.json as it was before any replacement ran: each Short that names `replaces` holds that id."""
    q = publish.load_queue()
    state = json.loads(json.dumps(publish.load_state()))
    for item in q.items:
        old = item.get("replaces")
        e = state["items"].get(item.id)
        if old and e and old in publish._replaced_ids(e):
            e.update({"video_id": old, "status": "uploaded", "steps": {"playlist": "done"},
                      "publish_at": next(r["publish_at"] for r in e["replaced"] if r["video_id"] == old)})
            e.pop("replaced")
    # episodes queued after the rollout (ep09 on) did not exist then: count them as already done
    for item in q.items:
        if item.kind == "episode" and item.id not in state["items"]:
            state["items"][item.id] = {"video_id": f"later-{item.id}", "status": "uploaded",
                                       "steps": {"playlist": "done"},
                                       "publish_at": publish.iso(item.publish_at)}
        if item.kind == "episode" and item.get("replaces"):  # a later re-cut counts as swapped in
            e = state["items"][item.id]
            e["replaced"] = [{"video_id": item.replaces}]
            e["video_id"] = f"later-{item.id}"
    return q, state


def simulate_runs(q, state, times):
    """The plan of each run at `times`, marking its batch done as a successful run would."""
    runs = []
    for now in times:
        p = publish.plan(q, state, now)
        runs.append((now, p))
        for i in p["batch"]:
            e = state["items"].setdefault(i.id, {})
            if i.id in p["replacing"]:
                e.setdefault("replaced", []).append({"video_id": i.replaces})
            e.update({"video_id": f"n{i.id[-10:]:>10}", "steps": {"playlist": "done"},
                      "publish_at": publish.iso(i.publish_at)})
    return runs


def test_seed_replacements_run_one_episode_at_a_time_earliest_first():
    q, state = pre_replacement_state()
    state0 = copy.deepcopy(state)
    # one more run than replacements alone need: short-ep11-anniversary (29 Dec) is a first upload that
    # takes its date-order turn ahead of the 30 Dec - 3 Jan re-cuts
    times = [LATER] + [datetime(2026, 12, d, 5, 37, tzinfo=UTC) for d in range(9, 23)]
    runs = simulate_runs(q, state, times)
    stems = [p["stem"] for _, p in runs]
    assert stems[:7] == ["ep04-thai-cave", "ep03-amazon", "ep01-chile-mine", "ep02-adrift",
                         "ep06-ralston", "ep07-oldham", "ep08-okene"]
    assert [i.id for i in runs[0][1]["batch"]] == ["short-ep04-plan", "short-ep04-lastday"]
    six = {"short-ep04-plan", "short-ep03-lostfound", "short-ep04-lastday", "short-ep01-ration",
           "short-ep02-birds", "short-ep03-search"}
    done = {i.id for _, p in runs[:4] for i in p["batch"]}
    assert six <= done  # the six earliest are all re-cut in the first four runs
    replaced = {}
    for now, p in runs:
        assert len({q.stem_of(i) for i in p["batch"]}) <= 1
        units, inserts = publish.estimate(p)
        assert units <= q.settings["budget_units"] and inserts <= q.settings["max_uploads"]
        for i in p["batch"]:
            if i.id in p["replacing"]:
                replaced[i.id] = now
    # every `replaces` not swapped out yet (a Short can be swapped twice: experiment 17 re-cut two Andes Shorts)
    want = {i.id for i in q.items if i.get("replaces")
            and i.get("replaces") not in publish._replaced_ids(state0["items"][i.id])}
    assert set(replaced) == want  # every replacement is made
    for qid, at in replaced.items():  # each one days before it publishes, never near the hour
        assert q.by_id(qid).publish_at - at >= timedelta(days=1), qid
    firsts = [min(q.by_id(i.id).publish_at for i in p["batch"] if i.id in p["replacing"])
              for _, p in runs if p["replacing"].keys() & {i.id for i in p["batch"]}]
    assert firsts == sorted(firsts)  # runs take the replacements in publish-date order


ROLLOUT = ["short-ep01-capsule", "short-ep02-fish", "short-ep06-coldopen", "short-ep07-coldopen",
           "short-ep06-son", "short-ep07-pole", "short-ep06-tapes", "short-ep07-ships",
           "short-ep06-utah", "short-ep07-sextant", "short-ep08-coldopen", "short-ep08-capsize"]
# swapped on 23 Dec so they open on a clean picture (clean_entry); utah, sextant and the anniversary Short
# were swapped for that too, a second or third time
CLEAN_ENTRY = ["short-ep08-breath", "short-ep08-after", "short-ep09-avalanche", "short-ep09-choice",
               "short-ep09-snow", "short-ep10-coldopen"]


def test_every_scheduled_short_from_15_dec_gets_the_new_opening():
    q, state = pre_replacement_state()
    cutoff = datetime(2026, 12, 15, 17, tzinfo=UTC)
    for item in q.items:
        if item.kind != "short":
            continue
        e = state["items"].get(item.id, {})
        # only uploads made before the new opening landed (8 Dec) need replacing
        old_cut = e.get("at", "") < "2026-12-08"
        if item.publish_at >= cutoff and e.get("video_id") and old_cut:
            assert item.get("replaces") == e["video_id"], item.id
        if item.id in ROLLOUT:
            assert item.publish_at >= cutoff
    later = [i.id for i in q.items if i.get("replaces") and i.kind == "short" and i.publish_at >= cutoff and i.id not in CLEAN_ENTRY
             and not publish.wants_end_pointer(i)]  # experiment 17's re-cuts are a later, separate swap
    assert later == ROLLOUT
    # nothing publishing before 15 Dec is touched beyond the first six
    early = [i.id for i in q.items if i.get("replaces") and i.publish_at < cutoff]
    assert len(early) == 6 and "short-ep02-coldopen" not in early


def boundaries_ok(cues, a, b):
    starts = [c for c in cues if abs(c[0] - a) < 0.02]
    ends = [k for k, c in enumerate(cues) if c[1] <= b + 1e-6 and
            (k + 1 == len(cues) or cues[k + 1][0] >= b - 1e-6)]
    return bool(starts) and any(abs(cues[k][1] - b) <= 0.35 for k in ends)


@pytest.mark.parametrize("qid", ROLLOUT)
def test_rollout_cuts_are_tight_whole_lines_with_short_hooks(qid):
    q = publish.load_queue()
    item = q.by_id(qid)
    cues = publish.read_cues(publish.REF_SRT / f"{q.stem_of(item)}.srt")
    assert 15 <= sum(b - a for a, b in item.segments) <= 30
    for a, b in item.segments:  # starts on a line, ends after a whole line in the pause
        assert boundaries_ok(cues, a, b), (qid, a, b)
        k = next(k for k, c in enumerate(cues) if abs(c[0] - a) < 0.02)
        assert k == 0 or cues[k][0] - cues[k - 1][1] >= 0.3, (qid, a)  # a pause before the start
    hook = item.hook.upper()
    assert 3 <= len(hook.split()) <= 6
    assert hook.rstrip(".") != item.title.upper().rstrip(".")


def test_hooks_and_titles_keep_the_standing_rules():
    q = publish.load_queue()
    for item in q.items:
        if item.kind != "short":
            continue
        text = f"{item.hook} {item.title}".lower()
        if item.raw["parent"] == "ep06":
            for word in ("cut off", "amputat", " arm"):
                assert word not in f" {text}", item.id
        if item.raw["parent"] == "ep05":
            for word in ("cannibal", " eat", " ate ", "flesh", "food"):
                assert word not in f" {text} ", item.id


def test_end_note_is_off_by_default_and_switchable(tmp_path):
    base = {"id": "ep", "kind": "update", "video_id": "YWZfgJrn9vg", "yaml": "episodes/ep01-chile-mine.yaml"}

    def short(qid, **kw):
        return {"id": qid, "kind": "short", "parent": "ep", "segments": "1-20", "hook": "A B C",
                "title": qid, "publish_at": "2026-12-20T17:00:00Z", **kw}

    q2 = publish.load_queue(write_queue(tmp_path, [base, short("a"), short("b", end_note=True)]))
    assert q2.settings.get("shorts_end_note", False) is False  # off unless the queue turns it on
    assert [publish.wants_end_note(q2, i) for i in q2.items[1:]] == [False, True]
    q3 = publish.load_queue(write_queue(tmp_path, [base, short("a"), short("b", end_note=False)],
                                        {"shorts_end_note": True}))
    assert [publish.wants_end_note(q3, i) for i in q3.items[1:]] == [True, False]
    with pytest.raises(publish.QueueError, match="end_note"):
        publish.load_queue(write_queue(tmp_path, [base, short("a", end_note="yes")]))
    with pytest.raises(publish.QueueError, match="shorts_end_note"):
        publish.load_queue(write_queue(tmp_path, [base], {"shorts_end_note": "on"}))


def test_cut_short_passes_the_end_note_flag_only_when_on(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(publish, "run", lambda cmd: calls.append(cmd))
    monkeypatch.setattr(publish, "OUT", tmp_path)
    monkeypatch.setattr(publish, "REF_SRT", tmp_path / "none")
    q = publish.load_queue()
    item = q.by_id("short-ep06-coldopen")
    item.raw["end_note"] = False
    publish.cut_short(q, item, tmp_path / "a.mp4")
    item.raw["end_note"] = True
    publish.cut_short(q, item, tmp_path / "b.mp4")
    assert "--end-note" not in calls[0] and calls[1][-1] == "--end-note"


def test_delete_video_spends_fifty_units():
    calls = []

    def send(method, url, headers, data):
        calls.append((method, url))
        return yt_api.Response(204, {}, b"")

    yt = yt_api.YouTube("t", yt_api.Budget(units=100, inserts=0), send=send)
    yt.delete_video("abcdefghijk")
    assert calls == [("DELETE", "https://www.googleapis.com/youtube/v3/videos?id=abcdefghijk")]
    assert yt.budget.spent == 50


# -- replacing a scheduled episode ----------------------------------------------------------------

OLD_EP = "T36oldEp10x"


def episode_queue(tmp_path, publish_at="2026-12-25T17:00:00Z", replaces=OLD_EP, short_up=False):
    items = [{"id": "e", "kind": "episode", "yaml": "episodes/ep04-thai-cave.yaml", "title": "E",
              "thumbnail": "episodes/ep04-thumbnail.jpg", "publish_at": publish_at,
              "playlist": "Survival, Day by Day", **({"replaces": replaces} if replaces else {})},
             {"id": "es", "kind": "short", "parent": "e", "segments": "1-2", "hook": "H", "title": "ES",
              "publish_at": "2026-12-27T17:00:00Z"},
             {"id": "pl", "kind": "playlist", "title": "Survival, Day by Day", "videos": ["abcdefghijk", "e"]}]
    return publish.load_queue(write_queue(tmp_path, items))


def episode_state(short_up=True):
    state = {"items": {"pl": {"status": "complete", "playlist_id": "PL1"},
                       "e": {"video_id": OLD_EP, "publish_at": "2026-12-25T17:00:00Z", "status": "uploaded",
                             "steps": {"thumbnail": "done", "captions": "done", "playlist": "done"}}}}
    if short_up:
        state["items"]["es"] = {"video_id": "shortes0001", "publish_at": "2026-12-27T17:00:00Z",
                                "status": "uploaded", "steps": {}}
    return state


class EpisodeYouTube(ReplaceYouTube):
    def playlists(self):
        self._spend("playlists.list")
        return [{"id": "PLDayByDay", "snippet": {"title": "Survival, Day by Day"}}]


def old_episode(**kw):
    kw.setdefault("publish_at", "2026-12-25T17:00:00Z")
    return old_video(**kw)


def episode_run(q, state, tmp_path, old, now=LATER, yt=None, clock=None):
    yt = yt or EpisodeYouTube(yt_api.Budget(units=5000, inserts=12), old)
    media = FakeMedia(tmp_path)
    publish.Publisher(q, state, yt, now, tmp_path / "state.json", media, clock=clock).run()
    return yt, media


def test_an_episode_may_name_replaces_and_is_planned_and_costed(tmp_path):
    q = episode_queue(tmp_path)
    p = publish.plan(q, episode_state(), LATER)
    assert [i.id for i in p["batch"]] == ["e"] and p["replacing"] == {"e": OLD_EP} and p["stem"] == "ep04-thai-cave"
    assert p["followups"] == [] and p["cleanups"] == []
    units, inserts = publish.estimate(p)
    assert inserts == 1 and units == 2 + publish.ITEM_COST["episode"] + 1 + publish.REPLACE_COST
    with pytest.raises(publish.QueueError, match="replaces"):
        publish.load_queue(write_queue(tmp_path, [{"id": "p", "kind": "playlist", "title": "P", "videos": [],
                                                   "replaces": OLD_EP}]))


def test_episode_replacement_uploads_the_new_video_before_deleting_the_old(tmp_path, capsys):
    q, state = episode_queue(tmp_path), episode_state()
    yt, media = episode_run(q, state, tmp_path, old_episode())
    assert media.prepared == ["ep04-thai-cave"]
    assert yt.calls.index("videos.insert") < yt.calls.index("videos.delete")
    assert yt.deleted == [OLD_EP] and yt.calls.count("videos.insert") == 1
    e = state["items"]["e"]
    assert e["video_id"] == "new00000001" and e["publish_at"] == "2026-12-25T17:00:00Z"
    r = e["replaced"][0]
    assert r["video_id"] == OLD_EP and r["replaced_by"] == "new00000001" and r["deleted_at"]
    assert "delete_pending" not in r and r["publish_at"] == "2026-12-25T17:00:00Z"
    # thumbnail, captions and playlist all run again for the new upload, after the old one is gone
    assert e["steps"] == {"thumbnail": "done", "captions": "done", "playlist": "done"}
    for call in ("thumbnails.set", "captions.insert", "playlistItems.insert"):
        assert yt.calls.index(call) > yt.calls.index("videos.delete")
    assert [a[:2] for a in yt.playlist_adds] == [("PLDayByDay", "new00000001")]
    saved = publish.load_state(tmp_path / "state.json")
    assert saved["items"]["e"]["video_id"] == "new00000001"
    assert publish.is_done(q.by_id("e"), state, LATER)
    out = capsys.readouterr().out
    assert "es" in out and "link to the old episode" in out  # the Short already up points at the old id


@pytest.mark.parametrize("old, reason", [
    (old_episode(privacy="public", publish_at=None), "public"),
    (old_episode(privacy="unlisted"), "unlisted"),
    (old_episode(publish_at=None), "no scheduled publish time"),
    (old_episode(channel="UCsomeoneelse"), "not on this channel"),
    (old_episode(publish_at="2026-12-08T15:10:00Z"), "within"),
    (None, "not on YouTube"),
])
def test_episode_replacement_refuses_anything_but_our_private_scheduled_video(tmp_path, capsys, old, reason):
    q, state = episode_queue(tmp_path), episode_state()
    yt, media = episode_run(q, state, tmp_path, old)
    assert yt.deleted == [] and "videos.insert" not in yt.calls
    e = state["items"]["e"]
    assert e["video_id"] == OLD_EP and "replaced" not in e
    assert e["replace_skipped"]["replaces"] == OLD_EP and reason in e["replace_skipped"]["reason"]
    assert "::error::" in capsys.readouterr().out
    assert publish.is_done(q.by_id("e"), state, LATER) and publish.plan(q, state, LATER)["batch"] == []


def test_episode_rerun_after_a_replacement_does_nothing(tmp_path):
    q, state = episode_queue(tmp_path), episode_state()
    episode_run(q, state, tmp_path, old_episode())
    again = publish.load_state(tmp_path / "state.json")
    yt, media = episode_run(q, again, tmp_path, old_episode())
    assert yt.deleted == [] and "videos.insert" not in yt.calls and media.prepared == []
    assert again["items"]["e"]["video_id"] == "new00000001" and len(again["items"]["e"]["replaced"]) == 1


def test_episode_replacement_checks_the_clock_again_after_the_render(tmp_path):
    q, state = episode_queue(tmp_path, publish_at="2026-12-09T17:00:00Z"), episode_state()
    state["items"]["e"]["publish_at"] = "2026-12-09T17:00:00Z"
    late = datetime(2026, 12, 9, 16, 30, tzinfo=UTC)
    yt, _ = episode_run(q, state, tmp_path, old_episode(publish_at="2026-12-09T17:00:00Z"),
                        now=datetime(2026, 12, 9, 14, 40, tzinfo=UTC), clock=lambda: late)
    assert yt.deleted == [] and "videos.insert" not in yt.calls and state["items"]["e"]["video_id"] == OLD_EP


def test_a_failed_episode_upload_leaves_the_old_video_alone(tmp_path):
    q, state = episode_queue(tmp_path), episode_state()

    class Crash(EpisodeYouTube):
        def upload(self, path, meta):
            raise yt_api.QuotaExceeded("videos.insert: HTTP 403 uploadLimitExceeded", 403, ("uploadLimitExceeded",))

    yt, _ = episode_run(q, state, tmp_path, None, yt=Crash(yt_api.Budget(units=5000, inserts=12), old_episode()))
    assert yt.deleted == [] and state["items"]["e"]["video_id"] == OLD_EP and "replaced" not in state["items"]["e"]
    assert publish.plan(q, state, LATER)["replacing"] == {"e": OLD_EP}  # the next run tries again


def test_the_old_episode_stays_when_the_new_one_comes_back_unscheduled(tmp_path, capsys):
    q, state = episode_queue(tmp_path), episode_state()

    class Locked(EpisodeYouTube):
        def upload(self, path, meta):
            video = super().upload(path, meta)
            return {**video, "status": {"privacyStatus": "private"}}  # no publishAt: it would never go public

    yt, _ = episode_run(q, state, tmp_path, None, yt=Locked(yt_api.Budget(units=5000, inserts=12), old_episode()))
    assert yt.deleted == [] and state["items"]["e"]["warning"] == "locked_private"
    assert state["items"]["e"]["replaced"][0]["delete_pending"] is True
    assert "keeping the old one" in capsys.readouterr().out


def test_a_delete_that_fails_after_the_upload_is_retried_next_run_without_a_render(tmp_path, capsys):
    q, state = episode_queue(tmp_path), episode_state()

    class Flaky(EpisodeYouTube):
        def video(self, vid):
            if "videos.insert" in self.calls:  # the old video cannot be read once the new one is up
                self._spend("videos.list")
                raise yt_api.YouTubeError("videos.list: HTTP 500 backendError", 500)
            return super().video(vid)

    yt, _ = episode_run(q, state, tmp_path, None, yt=Flaky(yt_api.Budget(units=5000, inserts=12), old_episode()))
    saved = publish.load_state(tmp_path / "state.json")
    e = saved["items"]["e"]
    assert yt.deleted == [] and e["video_id"] == "new00000001" and e["replaced"][0]["delete_pending"] is True
    assert "trying the delete again next run" in capsys.readouterr().out
    p = publish.plan(q, saved, LATER)
    assert p["batch"] == [] and [i.id for i in p["cleanups"]] == ["e"]
    yt2, media2 = episode_run(q, saved, tmp_path, old_episode())
    assert yt2.deleted == [OLD_EP] and "videos.insert" not in yt2.calls and media2.prepared == []
    assert "delete_pending" not in saved["items"]["e"]["replaced"][0] and saved["items"]["e"]["replaced"][0]["deleted_at"]
    assert publish.plan(q, saved, LATER)["cleanups"] == []


def test_a_new_episode_upload_found_after_a_crash_is_adopted_not_uploaded_again(tmp_path):
    q, state = episode_queue(tmp_path), episode_state()
    yt = EpisodeYouTube(yt_api.Budget(units=5000, inserts=12), old_episode())
    yt.existing = {"E": "crashednew1"}  # the upload went through, state.json was never written
    episode_run(q, state, tmp_path, None, yt=yt)
    e = state["items"]["e"]
    assert "videos.insert" not in yt.calls and e["video_id"] == "crashednew1" and e["status"] == "adopted"
    assert yt.deleted == [OLD_EP] and e["steps"]["captions"] == "done"


def test_the_old_title_is_not_taken_for_the_new_upload(tmp_path):
    q, state = episode_queue(tmp_path), episode_state()
    yt = EpisodeYouTube(yt_api.Budget(units=5000, inserts=12), old_episode())
    yt.existing = {"E": OLD_EP}  # the old video is on the channel under the same title
    episode_run(q, state, tmp_path, None, yt=yt)
    assert yt.calls.count("videos.insert") == 1 and state["items"]["e"]["video_id"] == "new00000001"


def test_an_old_episode_that_went_public_is_never_deleted(tmp_path, capsys):
    q, state = episode_queue(tmp_path), episode_state()
    state["items"]["e"].update({"video_id": "new00000001", "steps": {"thumbnail": "done", "captions": "done",
                                                                     "playlist": "done"},
                                "replaced": [{"video_id": OLD_EP, "delete_pending": True}]})
    yt, media = episode_run(q, state, tmp_path, old_episode(privacy="public", publish_at=None))
    r = state["items"]["e"]["replaced"][0]
    assert yt.deleted == [] and "public" in r["delete_skipped"] and "delete_pending" not in r
    assert "::error::" in capsys.readouterr().out and media.prepared == []


def test_merge_keeps_an_episode_replacement_whose_delete_is_pending():
    theirs = {"items": {"e": {"video_id": OLD_EP, "steps": {"captions": "done"}}}}
    ours = {"items": {"e": {"video_id": "new00000001", "steps": {},
                            "replaced": [{"video_id": OLD_EP, "delete_pending": True}]}}}
    merged, warnings = publish.merge_states(ours, theirs)
    assert merged["items"]["e"]["video_id"] == "new00000001" and warnings == []
    merged, _ = publish.merge_states(theirs, {"items": {"e": ours["items"]["e"]}})
    assert merged["items"]["e"]["video_id"] == "new00000001"


def test_dry_run_marks_an_episode_replacement(tmp_path, capsys):
    q = episode_queue(tmp_path)
    publish.print_plan(q, episode_state(), publish.plan(q, episode_state(), LATER), LATER)
    assert f"[replaces {OLD_EP}]" in capsys.readouterr().out


def test_end_pointer_validates_and_takes_the_end_slot(tmp_path):
    base = {"id": "ep", "kind": "update", "video_id": "YWZfgJrn9vg", "yaml": "episodes/ep01-chile-mine.yaml"}

    def short(qid, **kw):
        return {"id": qid, "kind": "short", "parent": "ep", "segments": "1-20", "hook": "A B C",
                "title": qid, "publish_at": "2026-12-20T17:00:00Z", **kw}

    q = publish.load_queue(write_queue(tmp_path, [base, short("a"), short("b", end_pointer=True),
                                                  short("c", end_pointer=False)], {"shorts_end_note": True}))
    assert [publish.wants_end_pointer(i) for i in q.items[1:]] == [False, True, False]
    assert [publish.wants_end_note(q, i) for i in q.items[1:]] == [True, False, True]  # the pointer wins the slot
    for bad, match in ((short("a", end_pointer="yes"), "end_pointer"),
                       (short("a", end_pointer=True, end_note=True), "end slot")):
        with pytest.raises(publish.QueueError, match=match):
            publish.load_queue(write_queue(tmp_path, [base, bad]))
    with pytest.raises(publish.QueueError, match="end_pointer"):
        publish.load_queue(write_queue(tmp_path, [{**base, "end_pointer": True}]))


def test_cut_short_passes_the_end_pointer_flag_only_when_set(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(publish, "run", lambda cmd: calls.append(cmd))
    monkeypatch.setattr(publish, "OUT", tmp_path)
    monkeypatch.setattr(publish, "REF_SRT", tmp_path / "none")
    q = publish.load_queue()
    item = q.by_id("short-ep06-coldopen")
    item.raw.pop("end_pointer", None)
    publish.cut_short(q, item, tmp_path / "a.mp4")
    item.raw["end_pointer"] = True
    publish.cut_short(q, item, tmp_path / "b.mp4")
    assert "--end-pointer" not in calls[0]
    assert "--end-pointer" in calls[1] and "--end-note" not in calls[1]



def test_experiment_17_shorts_carry_the_pointer_and_swap_the_upload():
    q, state = publish.load_queue(), publish.load_state()
    on = [i.id for i in q.items if i.kind == "short" and publish.wants_end_pointer(i)]
    assert on == ["short-ep05-avalanche", "short-ep05-river", "short-ep09-coldopen", "short-ep09-snow",
                  "short-ep09-chain", "short-ep11-anniversary", "short-ep11-coldopen", "short-ep11-days",
                  "short-ep10-missiles", "short-ep10-carrier"]
    for qid in on:
        entry, item = state["items"].get(qid, {}), q.by_id(qid)
        done = [r.get("video_id") for r in entry.get("replaced") or []]
        if item.get("replaces"):  # the uploaded cut, or one the publisher has already swapped out
            assert item.get("replaces") in (entry.get("video_id"), *done), qid
        else:
            # not up when the pointer was added (16 Dec), so its first upload is cut with it
            assert "video_id" not in entry or entry.get("at", "") >= "2026-12-16T12:00:00Z", qid
    assert not publish.wants_end_pointer(q.by_id("short-ep09-choice"))  # experiment 10's A/B ending
    assert not publish.wants_end_pointer(q.by_id("short-ep10-choice"))
    # from episodes 10 and 11 on, every other Short in the order planned on 16 Dec, the A/B Short left out of the
    # count. Dates have moved since (23 and 30 Dec); every Short keeps the ending it was given.
    planned = ["short-ep11-anniversary", "short-ep10-coldopen", "short-ep11-coldopen", "short-ep10-ration",
               "short-ep11-days", "short-ep11-advice", "short-ep10-missiles", "short-ep11-sled",
               "short-ep10-carrier", "short-ep11-walk"]
    assert set(planned) == {i.id for i in q.items if i.kind == "short" and i.raw["parent"] in ("ep10", "ep11")
                            and not i.id.endswith("-choice")}
    new = [q.by_id(qid) for qid in planned]
    assert [publish.wants_end_pointer(i) for i in new] == [k % 2 == 0 for k in range(len(new))]


# -- episodes 10 and 11 (queued 16 Dec) -------------------------------------------------------------

EP10_11 = ["short-ep11-anniversary", "short-ep10-coldopen", "short-ep11-coldopen", "short-ep11-walk",
           "short-ep10-ration", "short-ep11-sled", "short-ep10-choice", "short-ep11-days",
           "short-ep10-missiles", "short-ep11-advice", "short-ep10-carrier"]  # Sundays from 17 Jan (30 Dec)


def parent_number(item):
    return int(item.raw["parent"][2:])


def test_no_two_shorts_from_one_episode_within_4_days():
    """Owner rule, 16 Dec, for Shorts from episode 10 on: same-episode Shorts are at least 5 days apart."""
    q = publish.load_queue()
    by_parent = {}
    for item in q.items:
        if item.kind == "short" and parent_number(item) >= 10:
            by_parent.setdefault(item.raw["parent"], []).append(item.publish_at)
    assert set(by_parent) >= {"ep10", "ep11"}
    for parent, times in by_parent.items():
        times.sort()
        for a, b in zip(times, times[1:]):
            assert (b - a).days > 4, (parent, a, b)


def test_ep10_and_ep11_shorts_are_planned_as_agreed():
    q = publish.load_queue()
    items = [q.by_id(qid) for qid in EP10_11]
    assert [i.publish_at for i in items] == sorted(i.publish_at for i in items)
    for parent in ("ep10", "ep11"):
        mine = [i for i in items if i.raw["parent"] == parent and i.id not in ANNIVERSARY]
        assert len(mine) == 5
        # experiment 8 pairs; short-ep11-sled gave its dashboard up for its own pictures (experiment 19)
        assert sum(1 for i in mine if i.get("dashboard")) == {"ep10": 2, "ep11": 1}[parent], parent
    assert [i.id for i in items if i.id.endswith("-choice")] == ["short-ep10-choice"]  # experiment 10
    anniv = q.by_id("short-ep11-anniversary")
    assert anniv.publish_at == datetime(2026, 12, 29, 17, tzinfo=UTC) and "YEARS AGO TODAY" in anniv.hook
    assert 1992 + int(anniv.hook.split()[0]) == anniv.publish_at.year


@pytest.mark.parametrize("qid", EP10_11)
def test_ep10_and_ep11_cuts_are_whole_lines(qid):
    q = publish.load_queue()
    item = q.by_id(qid)
    cues = publish.read_cues(publish.REF_SRT / f"{q.stem_of(item)}.srt")
    assert 15 <= sum(b - a for a, b in item.segments) <= 35
    for a, b in item.segments:
        assert boundaries_ok(cues, a, b), (qid, a, b)
        k = next(k for k, c in enumerate(cues) if abs(c[0] - a) < 0.02)
        assert k == 0 or cues[k][0] - cues[k - 1][1] >= 0.3, (qid, a)
    hook = item.hook.upper()
    assert 3 <= len(hook.split()) <= 6
    assert hook.rstrip(".?") != item.title.upper().rstrip(".?")
    assert len(item.title) <= 40  # inside the mobile cut


def test_ep10_and_ep11_hooks_and_titles_keep_their_restrictions():
    q = publish.load_queue()
    for item in q.items:
        if item.kind != "short":
            continue
        text = f" {item.hook} {item.title} ".lower()
        if item.raw["parent"] == "ep10":  # nothing about the leather or the boots
            for word in ("leather", "boot", "belt", "accordion", " ate ", " eat", "chew"):
                assert word not in text, item.id
        if item.raw["parent"] == "ep11":  # a living family: no injuries, nothing on the baby's health
            for word in ("frostbite", "toe", "feet", "foot", "injur", "hypotherm", "amputat", "surg",
                         "hospital", "unharmed", "health", "condition", "lost all"):
                assert word not in text, item.id
