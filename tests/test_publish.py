"""No-network tests for the YouTube publisher: the queue, the schedule, the quota budget,
idempotency through state.json, and the dry-run plan."""

import json
import sys
from datetime import UTC, datetime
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
    assert kinds.count("update") == 3 and kinds.count("episode") == 5
    assert kinds.count("short") == 29 and kinds.count("playlist") == 2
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


def test_one_short_a_day_at_17_utc(q):
    shorts = [i for i in q.items if i.kind == "short"]
    days = [i.publish_at.date() for i in shorts]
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
    # 8 Dec is ep02-coldopen's day, 9 Dec ep04-plan's...: every day to 2 Jan is taken
    assert when == datetime(2027, 1, 3, 17, tzinfo=UTC)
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


def test_seed_replacements_run_one_episode_at_a_time_earliest_first():
    q = publish.load_queue()
    state = json.loads(json.dumps(publish.load_state()))
    if not publish.replacement_due(q.by_id("short-ep04-plan"), state, LATER):
        pytest.skip("the replacements have already run")
    order = []
    for _ in range(4):
        p = publish.plan(q, state, LATER)
        order.append((p["stem"], [i.id for i in p["batch"]]))
        for i in p["batch"]:
            state["items"][i.id] = {"video_id": f"x{i.id[-10:]:>10}", "replaced": [{"video_id": i.replaces}],
                                    "steps": {"playlist": "done"}, "publish_at": publish.iso(i.publish_at)}
    assert order == [("ep04-thai-cave", ["short-ep04-plan", "short-ep04-lastday"]),
                     ("ep03-amazon", ["short-ep03-lostfound", "short-ep03-search"]),
                     ("ep01-chile-mine", ["short-ep01-ration"]),
                     ("ep02-adrift", ["short-ep02-birds"])]


def test_delete_video_spends_fifty_units():
    calls = []

    def send(method, url, headers, data):
        calls.append((method, url))
        return yt_api.Response(204, {}, b"")

    yt = yt_api.YouTube("t", yt_api.Budget(units=100, inserts=0), send=send)
    yt.delete_video("abcdefghijk")
    assert calls == [("DELETE", "https://www.googleapis.com/youtube/v3/videos?id=abcdefghijk")]
    assert yt.budget.spent == 50
