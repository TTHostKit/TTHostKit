"""The engine, part: what is read about an account between lives: its profile, posts, stories, follower
and following lists, pictures, and the downloads. Mixed into `Engine` (engine.py)."""
from __future__ import annotations

import asyncio
import concurrent.futures
import hashlib
import logging
import time
from pathlib import Path

from . import logic
from .recorder import safe_name
from .tiktok import Hidden
from . import i18n
from .i18n import tr

log = logging.getLogger("tthostkit.engine")  # one name for every part of the engine: log filters match it


class PostsMixin:
    """Profile, posts, stories, lists and downloads: methods of `Engine`."""

    # -- profile -----------------------------------------------------------------
    async def check_profile(self, acc: dict) -> None:
        p = await self.client(acc).fetch_profile(acc["handle"])
        now = time.time()
        for ev in logic.profile_changes(acc, p, int(self.acc_get(acc, "monitor.follower_milestone"))):
            image = ""
            if ev["kind"] == "profile_avatar":
                image = await self._fetch_avatar(acc["handle"], p.avatar_url, p.avatar_key) or ""
            self.emit_event(ev["kind"], ev["title"], ev["body"], acc, f"https://www.tiktok.com/@{acc['handle']}",
                       ev["data"], image=image or acc.get("avatar_path") or "", image_url=p.avatar_url,
                       buttons=[(tr("Open profile"), f"profile:{acc['handle']}"), (tr("Mute"), "mute")])
        fields = dict(user_id=p.user_id, sec_uid=p.sec_uid, nickname=p.nickname, signature=p.signature,
                      avatar_url=p.avatar_url, avatar_key=p.avatar_key, followers=p.followers,
                      following=p.following, hearts=p.hearts, videos=p.videos, verified=int(p.verified),
                      private=int(p.private), last_profile_ts=now)
        if not acc.get("avatar_path") or acc.get("avatar_key") != p.avatar_key or not Path(acc["avatar_path"]).exists():
            ap = await self._fetch_avatar(acc["handle"], p.avatar_url, p.avatar_key)
            if ap:
                fields["avatar_path"] = ap
        self.db.update_account(acc["id"], **fields)
        self.db.add_history(acc["id"], now, p.followers, p.following, p.hearts, p.videos,
                            float(self.settings.get("monitor.history_min_gap")))
        self.db.cache_user(p.user_id, p.handle, p.nickname, p.avatar_url)
        if not acc.get("user_id"):
            self.accounts_changed.emit()

    def want_viewer_pic(self, user: dict | None) -> None:
        """Save a gifter's picture while TikTok's link to it still works (the links expire in days).
        Each person once, a few at a time; safe to call from any thread and for every gift."""
        u = user if isinstance(user, dict) else {}
        uid, url = str(u.get("id") or ""), str(u.get("avatar") or "")
        if not uid or not url.startswith("http"):
            return
        with self._pic_lock:
            if uid in self._pic_seen:
                return
            if len(self._pic_seen) >= 20000:
                self._pic_seen.clear()  # start the list again; a picture already saved is not fetched twice
            self._pic_seen.add(uid)
        dest = self.dp.viewer_pic(uid)
        if dest.exists():
            return
        if self.loop.is_running():  # not in tests or screenshot runs
            self.submit(self._fetch_viewer_pic(url, dest))

    def fetch_viewer_pics(self, users: list[dict], wait: float = 5.0) -> None:
        """Fetch the pictures of a few people now (the top gifters of a card being made) and wait
        briefly for them. People whose link has expired simply stay without a picture."""
        if not self.loop.is_running():
            return
        futs = []
        for u in users:
            uid, url = str(u.get("id") or ""), str(u.get("avatar") or "")
            if uid and url.startswith("http") and not self.dp.viewer_pic(uid).exists():
                futs.append(self.submit(self._fetch_viewer_pic(url, self.dp.viewer_pic(uid))))
        if futs:
            concurrent.futures.wait(futs, timeout=wait)

    async def _fetch_viewer_pic(self, url: str, dest: Path) -> None:
        if self._pic_gate is None:
            self._pic_gate = asyncio.Semaphore(3)
        async with self._pic_gate:
            try:
                await self.client().download_file(url, dest)
            except Exception as e:  # noqa: BLE001 - a missing picture is drawn as an initial
                log.debug("viewer picture: %s", e)

    async def _fetch_avatar(self, handle: str, url: str, key: str) -> str | None:
        if not url:
            return None
        h = hashlib.sha1(key.encode()).hexdigest()[:10]
        dest = self.dp.avatars / f"{safe_name(handle)}_{h}.jpg"
        if dest.exists():
            return str(dest)
        try:
            await self.client().download_file(url, dest)
            return str(dest)
        except Exception as e:
            log.debug("avatar %s: %s", handle, e)
            return None

    # -- posts -------------------------------------------------------------------
    def _sample_posts(self, acc: dict, listed: list[dict], now: float) -> None:
        """Note views and likes of recent posts over time. The numbers come with the listing
        we already fetched, so this costs no extra requests."""
        if not self.acc_get(acc, "posts.track_performance"):
            return
        from .hostkit import should_sample
        last = self.db.last_sample_times(acc["id"])
        days = int(self.settings.get("posts.sample_days"))
        every = float(self.acc_get(acc, "posts.sample_interval"))
        for p in listed:
            if p.get("views") is None or p.get("kind") == "story":
                continue
            if should_sample(last.get(p["id"]), p.get("created_ts"), now, days, every):
                self.db.add_post_sample(acc["id"], p["id"], now, p.get("views"), p.get("likes"), p.get("comments"), p.get("shares"))

    async def check_posts(self, acc: dict) -> None:
        if acc.get("private"):
            return
        listed = await self.client(acc).list_posts(acc["handle"], int(self.settings.get("posts.list_limit")))
        known = self.db.known_post_ids(acc["id"])
        fresh, baseline = logic.new_posts(known, listed, bool(acc.get("posts_baselined")))
        if baseline and not listed:
            # nothing came back the first time: that is no list of "existing posts" to compare with,
            # so the first listing that has posts becomes it
            self.db.update_account(acc["id"], last_posts_ts=time.time())
            return
        if not baseline and fresh:
            # a post that only slid into the listing because a newer one was deleted is recorded, not announced
            row = self.db.one("SELECT MAX(created_ts) m FROM posts WHERE account_id=? AND COALESCE(kind,'')!='story'", (acc["id"],))
            fresh, slid = logic.split_new(fresh, row["m"] if row else None)
            for p in slid:
                self.db.add_post(acc["id"], p, True)
        for p in fresh:
            self.db.add_post(acc["id"], p, baseline)
        no_thumb = {r["id"] for r in self.db.q("SELECT id FROM posts WHERE account_id=? AND COALESCE(thumb_path,'')=''",
                                               (acc["id"],))}
        for p in listed:
            if p.get("thumb_url") and p["id"] in no_thumb:
                self._spawn(self._fetch_thumb(acc["id"], p))
        now = time.time()
        self.db.update_account(acc["id"], last_posts_ts=now, posts_baselined=1)
        self.db.update_post_counts(acc["id"], listed)   # the saved posts keep their newest counts
        self._sample_posts(acc, listed, now)
        from . import hostjobs
        hostjobs.post_takeoff(self, acc, listed, now)  # one alert, once, for a post far above this account's usual
        if baseline:
            self.db.add_event("baseline", tr("{who}: {count} existing posts recorded", who=self.who(acc), count=len(fresh)),
                              tr("Existing posts recorded silently; only newer posts will alert."), acc["id"], acc["handle"])
            self.event_added.emit({"kind": "baseline"})
            if self.acc_get(acc, "posts.download_baseline"):
                for p in fresh:
                    self._spawn(self._download(acc, p, notify=False))
            return
        for p in sorted(fresh, key=lambda x: x.get("created_ts") or 0):
            title = (tr("{who} posted a new photo post", who=self.who(acc)) if p["kind"] == "photo" else
                     tr("{who} posted a new video", who=self.who(acc)))
            self.emit_event("new_post", title, (p.get("title") or "")[:200], acc,
                       p["url"], {"post_id": p["id"]}, image=acc.get("avatar_path") or "", image_url=p.get("thumb_url", ""),
                       buttons=[(tr("Open"), f"open:{p['url']}"), (tr("Mute"), "mute")])
            if self.acc_get(acc, "posts.auto_download"):
                self._spawn(self._download(acc, p))

    async def check_relations(self, acc: dict) -> bool:
        """Cache the follower and following lists locally, up to the configured cap.
        Returns False when TikTok handed over nothing for a list the profile says is not empty."""
        for _ in range(24):  # a new account has no ids until its first profile check
            if acc.get("sec_uid"):
                break
            await asyncio.sleep(5)
            acc = self.db.account(acc["id"]) or acc
        if not acc.get("sec_uid"):
            return False
        cap = int(self.acc_get(acc, "relations.cap"))
        delay = float(self.settings.get("relations.page_delay"))
        empty = False
        for kind in ("followers", "following"):
            if not self.acc_get(acc, f"relations.{kind}"):
                continue
            first = self.db.relation_counts(acc["id"], kind)["total"] == 0
            flag = f"relations_hidden:{acc['id']}:{kind}"
            got = {"new": 0}

            want = min(cap, acc[kind]) if isinstance(acc.get(kind), int) else None
            self._busy_set(acc, "relations:" + kind, tr("Reading @{handle}'s followers", handle=acc['handle']) if kind == "followers"
                           else tr("Reading @{handle}'s following list", handle=acc['handle']), 0, want)

            def keep(page: list[dict], aid=acc["id"], kind=kind, got=got, acc=acc, want=want) -> None:
                # saved page by page, so a long read that is interrupted keeps what it reached
                got["new"] += self.db.merge_relations(aid, kind, page, complete=False)[0]
                got["read"] = got.get("read", 0) + len(page)
                said = dict(handle=acc['handle'], read=i18n.fmt_int(got['read']), want=i18n.fmt_int(want))
                if kind == "followers":
                    text = (tr("Reading @{handle}'s followers · {read} of {want}", **said) if want else
                            tr("Reading @{handle}'s followers · {read}", **said))
                else:
                    text = (tr("Reading @{handle}'s following list · {read} of {want}", **said) if want else
                            tr("Reading @{handle}'s following list · {read}", **said))
                self._busy_set(acc, "relations:" + kind, text, got["read"], want)  # also redraws the list as it grows
            try:
                users, complete = await self.client(acc).list_relations(acc["handle"], acc["sec_uid"], kind, cap, delay,
                                                                     self._sem, keep)
            except Hidden:
                self.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (flag, str(time.time())))
                log.info("@%s keeps their %s list private", acc["handle"], kind)
                continue
            finally:
                self._busy_clear(acc, "relations:" + kind)
            if not users and isinstance(acc.get(kind), int) and acc[kind] > 0:
                empty = True
            self.db.x("DELETE FROM meta WHERE key=?", (flag,))
            # TikTok often hands out only part of a big list, and a different part each time. Unless
            # the read covers (nearly) everyone the profile counts, nobody can be called "gone".
            claimed = acc.get(kind)
            whole = complete and (not isinstance(claimed, int) or len(users) >= claimed * 0.97 - 5)
            if complete and not whole:
                log.info("@%s %s list: TikTok gave %d of %d, so nobody is marked as gone", acc["handle"], kind,
                         len(users), claimed)
                # (people marked gone by an earlier whole read stay marked: a part of the list cannot say
                # they are back, and anyone who is in this part is un-marked when it is stored below)
            removed = self.db.merge_relations(acc["id"], kind, users, whole)[1]
            added = got["new"]
            log.info("@%s %s list: %d read, %d new, %d gone%s", acc["handle"], kind, len(users), added, removed,
                     "" if complete else f" (stopped at the cap of {cap})")
            if not first and (added or removed):
                bits = ([tr("{added} new", added=added)] if added else []) + ([tr("{removed} gone", removed=removed)] if removed else [])
                self.emit_event("relations_change", tr("{who}: followers changed", who=self.who(acc)) if kind == "followers"
                                else tr("{who}: accounts followed changed", who=self.who(acc)), ", ".join(bits), acc,
                                data={"kind": kind, "added": added, "removed": removed}, notify=False)
        self.account_updated.emit(acc["id"])
        return not empty

    async def check_stories(self, acc: dict) -> None:
        """Stories vanish after 24 hours, so every story found is saved (when auto-download is on).
        The first check is silent; later ones alert."""
        listed = await self.client(acc).list_stories(acc["handle"])
        known = self.db.known_post_ids(acc["id"])
        fresh = [s for s in listed if s["id"] not in known]
        flag = f"stories_baselined:{acc['id']}"
        first = self.db.one("SELECT value FROM meta WHERE key=?", (flag,)) is None
        for s in fresh:
            self.db.add_post(acc["id"], s, baseline=first)
            if s.get("thumb_url"):
                self._spawn(self._fetch_thumb(acc["id"], s))
        self.db.x("INSERT OR REPLACE INTO meta VALUES(?, ?)", (flag, str(time.time())))
        auto = self.acc_get(acc, "stories.auto_download")
        for s in fresh:
            if not first:
                self.emit_event("new_story", tr("{who} added to their story", who=self.who(acc)), s["title"] if s["title"] != "Story" else "",
                                acc, s["url"], {"post_id": s["id"]}, image=acc.get("avatar_path") or "",
                                image_url=s.get("thumb_url", ""), buttons=[(tr("Open"), f"open:{s['url']}"), (tr("Mute"), "mute")])
            if auto:
                self._spawn(self._download(acc, s, notify=False))
        if fresh:
            self.event_added.emit({"kind": "stories"})

    async def _fetch_thumb(self, account_id: int, p: dict) -> None:
        dest = self.dp.cache / "thumbs" / f"{p['id']}.jpg"
        try:
            if not dest.exists():
                await self.client().download_file(p["thumb_url"], dest)
            row = self.db.one("SELECT thumb_path FROM posts WHERE account_id=? AND id=?", (account_id, p["id"]))
            if row is not None and not row["thumb_path"]:
                self.db.update_post(account_id, p["id"], thumb_path=str(dest))
        except Exception as e:
            log.debug("thumb %s: %s", p["id"], e)

    def post_folder(self, handle: str, ts: float | None) -> Path:
        t = time.localtime(ts or time.time())
        sub = self.settings.get("posts.folder_pattern").format(handle=safe_name(handle), year=t.tm_year,
                                                                month=f"{t.tm_mon:02d}")
        return self.dp.downloads / sub

    async def _download(self, acc: dict, p: dict, notify: bool = True) -> None:
        async with self._sem:
            try:
                folder = self.post_folder(acc["handle"], p.get("created_ts"))
                if p.get("kind") == "story":
                    folder = folder / "Stories"
                res = await self.client(acc).download_post(
                    p["url"], folder, self.settings.get("posts.format"),
                    int(self.settings.get("posts.download_timeout")), bool(self.settings.get("posts.gallery_fallback")))
                self.db.update_post(acc["id"], p["id"], downloaded=1, file_path=res["file"], thumb_path=res.get("thumb", ""),
                                    info_path=res.get("info", ""), error=None)
                if notify:
                    self.emit_event("download_done", tr("Saved post from {who}", who=self.who(acc)), Path(res["file"]).name, acc,
                               p["url"], {"file": res["file"]}, buttons=[(tr("Play"), f"openfile:{res['file']}")])
                else:
                    self.event_added.emit({"kind": "download"})
            except Exception as e:
                self.db.update_post(acc["id"], p["id"], error=str(e)[:500])
                log.warning("download %s: %s", p["url"], e)

    async def playable_file(self, url: str, post_id: str) -> str:
        """A local file for a post so the native player can show it (Qt's web engine has no H.264).
        Uses a saved download when we have one, else a cached copy fetched with yt-dlp."""
        r = self.db.one("SELECT file_path FROM posts WHERE id=? AND downloaded=1", (post_id,))
        if r and r["file_path"] and Path(r["file_path"]).exists() and Path(r["file_path"]).suffix.lower() in (".mp4", ".mkv", ".webm", ".mov"):
            return r["file_path"]
        folder = self.dp.cache / "play"
        hit = next(iter(folder.glob(f"*{post_id}.*")), None) if folder.exists() else None
        if hit and hit.suffix.lower() in (".mp4", ".mkv", ".webm", ".mov"):
            return str(hit)
        res = await self.client().download_post(url, folder, "b[ext=mp4]/b", 180, gallery_fallback=False)
        return res["file"]

    def download_post(self, account_id: int, post_id: str) -> None:
        acc = self.db.account(account_id)
        r = self.db.one("SELECT * FROM posts WHERE account_id=? AND id=?", (account_id, post_id))
        if acc and r:
            self.submit(self._download(acc, dict(r)))
