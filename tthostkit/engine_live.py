"""The engine, part: noticing a live, connecting to its room, what each thing that happens in the room
leads to (alerts, guests, people spotted, keywords) and what follows its end. Mixed into `Engine` (engine.py)."""
from __future__ import annotations

import asyncio
import collections
import concurrent.futures
import logging
import time
from pathlib import Path

from . import erase, logic, recstatus
from .live import LiveSession
from .recorder import safe_name
from .tiktok import live_proxy_kwargs
from .i18n import tr, N_

log = logging.getLogger("tthostkit.engine")  # one name for every part of the engine: log filters match it

# the title of the alert when someone on the watch list is seen in a live, by what they did there
_SPOTTED = {"comment": N_("{who} commented in {who2}'s live"), "gift": N_("{who} sent a gift in {who2}'s live"),
            "like": N_("{who} is liking {who2}'s live"), "join": N_("{who} joined {who2}'s live"),
            "top_viewer": N_("{who} is a top viewer in {who2}'s live"), "guest": N_("{who} is a guest in {who2}'s live"),
            "follow": N_("{who} followed from {who2}'s live"), "share": N_("{who} shared {who2}'s live"),
            "": N_("{who} is in {who2}'s live")}


class LiveMixin:
    """Live detection, room sessions and their events: methods of `Engine`."""

    # -- live --------------------------------------------------------------------
    async def check_live(self, acc: dict) -> None:
        handle = acc["handle"]
        w = self.workers.get(acc["id"])
        sess = self.sessions.get(handle)
        if sess and sess.connected:
            live = True
        else:
            live = await self.client().is_live(handle)
        now = time.time()
        recstatus.on_check(self, acc, live, now)
        self.db.update_account(acc["id"], last_live_ts=now)
        if live:
            if w:
                w.last_live_true = now
                w.not_live_since = 0.0
            if not acc["is_live"]:
                self.db.update_account(acc["id"], is_live=1, live_since=now)
                self.live_changed.emit(acc["id"], True)
                self.emit_event("live_start", tr("{who} is LIVE", who=self.who(acc)), acc.get("live_title") or tr("Tap Watch to open the stream"), acc,
                           f"https://www.tiktok.com/@{handle}/live", image=acc.get("avatar_path") or "",
                           image_url=acc.get("avatar_url") or "",
                           buttons=[(tr("Watch"), f"watch:{handle}"), (tr("Record"), f"record:{handle}"), (tr("Mute"), "mute")])
            want = any(self.acc_get(acc, k) for k in ("live.auto_connect", "live.auto_record", "live.auto_open"))
            if want and handle not in self.sessions:
                await self._connect(acc)
                if self.acc_get(acc, "live.auto_open"):
                    self.open_viewer.emit(handle)
        elif acc["is_live"]:
            # one "not live" answer can be wrong: the first one is only noted, and the live is ended
            # when a check after the grace period still says so (the loop comes back just after it)
            grace = float(self.settings.get("live.end_grace"))
            if w and not w.not_live_since:
                w.not_live_since = now
            if not w or grace <= 0 or now - w.not_live_since >= grace:
                await self._mark_ended(acc)

    async def _mark_ended(self, acc: dict) -> None:
        handle = acc["handle"]
        acc = self.db.account(acc["id"]) or acc
        if not acc["is_live"]:
            return
        dur = time.time() - (acc.get("live_since") or time.time())
        self.db.update_account(acc["id"], is_live=0, room_id=None, live_title=None)
        w = self.workers.get(acc["id"])
        if w:
            w.not_live_since = 0.0
        captured = handle in self._captured  # this live was connected to, so there is something to sum up
        self._captured.discard(handle)
        self.live_changed.emit(acc["id"], False)
        s = self.sessions.pop(handle, None)
        if s:
            await s.stop()
        await self._stop_recording(handle)
        recstatus.on_live_end(self, acc, s, captured)  # notes a live that was not recorded, or only in part
        self.emit_event("live_end", tr("{who}'s live ended", who=self.who(acc)), tr("Lasted {duration}", duration=logic.human_duration(dur)), acc,
                   f"https://www.tiktok.com/@{handle}")
        if not captured:
            return  # a live that was never connected to has no numbers: the last captured live is not summed up again
        if self.settings.get("reports.number_alerts"):
            self.loop.run_in_executor(None, self._number_alerts, dict(acc))
        if self.settings.get("postlive.digest"):
            self.loop.run_in_executor(None, self._post_live_digest, dict(acc))

    def _post_live_digest(self, acc: dict) -> None:
        """After a live: its top moments, drop-offs, new top gifters and a few suggestions, as a file and a note."""
        try:
            from . import hostdata, hostintel
            from .recorder import safe_name
            s = self.settings
            bl = hostdata.broadcasts(self.db, acc["id"], 60)
            if not bl:
                return
            d = hostintel.live_digest(bl[-1], bl[:-1], int(s.get("postlive.moments")), int(s.get("postlive.drops")),
                                      int(s.get("postlive.supporters")), float(s.get("postlive.drop_pct")))
            folder = self.dp.exports / safe_name(acc["handle"])
            folder.mkdir(parents=True, exist_ok=True)
            f = folder / f"{safe_name(acc['handle'])}_after_live_{time.strftime('%Y-%m-%d_%H-%M', time.localtime(d['start']))}.txt"
            f.write_text(hostintel.digest_text(d, self.who(acc)), encoding="utf-8")
            body = d["headline"] + (" · " + d["actions"][0] if d["actions"] else "")
            from . import hostjobs
            page = hostjobs.live_report(self, acc)  # the report to send to the host, saved beside the digest ("" when it could not be made)
            self.emit_event("postlive", tr("After the live · {who}", who=self.who(acc)), body[:300], acc, data={"file": str(f), "report": page},
                            buttons=[(tr("Open"), f"openfile:{f}")] + ([(tr("Report"), f"openfile:{page}")] if page else []))
        except Exception:  # noqa: BLE001 - a digest must never disturb monitoring
            log.exception("digest after the live of %s", acc.get("handle"))

    def _number_alerts(self, acc: dict) -> None:
        """After a live: say so if it was a record, far below usual, or brought a top gifter back."""
        try:
            from . import hostdata, views
            for n in views.notable(hostdata.broadcasts(self.db, acc["id"], 40)):
                self.emit_event(n["kind"], tr("{who}: {title}", who=self.who(acc), title=n['title']), n["body"], acc)
        except Exception:  # noqa: BLE001 - an alert must never disturb monitoring
            log.exception("number alerts for %s", acc.get("handle"))

    def connect_live(self, handle: str) -> concurrent.futures.Future:
        async def _go():
            acc = self.db.account(handle=handle)
            if acc and handle not in self.sessions:
                await self._connect(acc)
        return self.submit_for(handle, _go())

    def disconnect_live(self, handle: str) -> None:
        async def _go():
            s = self.sessions.pop(handle, None)
            if s:
                await s.stop()
        self.submit_for(handle, _go())

    def spot_sets(self) -> tuple[set[str], set[str]]:
        ids, handles = set(), set()
        if self.settings.get("audience.spot"):
            if self.settings.get("audience.spot_watched"):
                for a in self.db.accounts():
                    if a.get("user_id"):
                        ids.add(a["user_id"])
                    handles.add(a["handle"])
            handles.update(logic.parse_handles(self.settings.get("audience.extra_handles")))
        return ids, handles

    async def _connect(self, acc: dict) -> None:
        handle = acc["handle"]
        ids, handles = self.spot_sets()
        chatlog = None
        if self.acc_get(acc, "live.save_chat"):
            chatlog = self.dp.chatlogs / safe_name(handle) / f"{time.strftime('%Y-%m-%d_%H-%M-%S')}.jsonl"
        buf = collections.deque(maxlen=int(self.settings.get("live.chat_buffer")))
        self.chat_buffers[handle] = buf
        sess: LiveSession

        def emit(kind: str, payload: dict) -> None:
            try:
                self._on_live(sess, acc, kind, payload, buf)
            except Exception:
                log.exception("live handler %s", kind)
            self.live_event.emit(handle, kind, payload)

        sess = LiveSession(handle, acc["id"], emit, proxy_kwargs=live_proxy_kwargs(self.settings.get("network.proxy")),
                           quality=self.settings.get("live.quality"), chatlog=chatlog,
                           log_joins=bool(self.settings.get("live.log_joins")),
                           detect_guests=bool(self.acc_get(acc, "guests.detect")), spot_ids=ids,
                           spot_handles=handles, reconnects=int(self.settings.get("live.reconnect_attempts")),
                           resolver=self._resolve_user)
        sess.flushed_users = set()  # type: ignore[attr-defined]
        sess.loop = asyncio.get_running_loop()  # type: ignore[attr-defined]  # the thread that owns this room
        sess.keep_out = erase.guard(self.db)  # people erased on request are left out of the chat log
        self.sessions[handle] = sess
        sess.start()
        self.state_changed.emit()

    def _resolve_user(self, uid: str) -> dict | None:
        r = self.db.cached_user(uid)
        if r and (r["handle"] or r["nickname"]):
            return {"id": uid, "handle": r["handle"] or "", "nickname": r["nickname"] or "", "avatar": r["avatar"] or ""}
        return None

    def _flush_users(self, sess: LiveSession) -> None:
        """Remember everyone seen in rooms, so guests can be named in later lives."""
        done = sess.flushed_users  # type: ignore[attr-defined]
        fresh = [(uid, u.get("handle", ""), u.get("nickname", ""), u.get("avatar", ""))
                 for uid, u in list(sess.users_seen.items()) if uid and uid not in done]
        if fresh:
            self.db.cache_users(fresh)  # one write for the whole batch; a busy room adds hundreds at a time
            done.update(r[0] for r in fresh)

    def emote_file(self, eid: str) -> Path:
        return self.dp.cache / "emotes" / f"{safe_name(eid)}.img"

    def fetch_emote(self, eid: str, url: str) -> None:
        dest = self.emote_file(eid)
        if dest.exists():
            return

        async def go():
            try:
                await self.client().download_file(url, dest)
            except Exception as e:
                log.debug("emote %s: %s", eid, e)
        self.submit(go())

    def _on_live(self, sess: LiveSession, acc: dict, kind: str, p: dict, buf: collections.deque) -> None:
        if erase.holds_back(self.db, p):  # someone erased on request: still shown in the room, never written down
            return
        handle = acc["handle"]
        if kind == "connected":
            if sess.session_id:  # a reconnect to the same room continues the same session row
                self.db.update_session(sess.session_id, ended_ts=None, room_id=p["room_id"])
            else:
                sess.session_id = self.db.start_session(acc["id"], p["room_id"], p["title"],
                                                        str(sess.chatlog) if sess.chatlog else "")
            self._captured.add(handle)
            self.db.update_account(acc["id"], room_id=p["room_id"], live_title=p["title"])
            fresh = self.db.account(acc["id"])
            if fresh and not fresh["is_live"]:
                now = time.time()
                self.db.update_account(acc["id"], is_live=1, live_since=now)
                w = self.workers.get(acc["id"])
                if w:
                    w.last_live_true = now
                    w.not_live_since = 0.0
                self.live_changed.emit(acc["id"], True)
            if self.acc_get(acc, "live.auto_record") and handle not in self.recorders and p.get("stream_url"):
                self._spawn(self._start_recording(handle, p["stream_url"]))
            self.account_updated.emit(acc["id"])
        elif kind in ("comment", "gift", "social", "join"):
            buf.append((kind, p))
            if kind == "comment":
                self._keyword_check(acc, p)
            elif kind == "gift":
                self.want_viewer_pic(p.get("user"))  # gifters' pictures go on the thank-you cards
                self._gift_seen(handle, p)
        elif kind == "stats" and sess.session_id:
            st = sess.stats
            self.db.update_session(sess.session_id, peak_viewers=st.peak, total_viewers=st.total_viewers,
                                   likes=st.likes, diamonds=st.diamonds, comments=st.comments, gifts=st.gifts)
            self._flush_users(sess)
        elif kind in ("guest_join", "guest_named"):
            gi = p["guest"]
            if sess.session_id:
                if kind == "guest_join":
                    self.db.add_guest(sess.session_id, handle, gi["key"], gi.get("id", ""), gi.get("handle", ""),
                                      gi.get("nickname", ""))
                else:
                    self.db.x("UPDATE guests SET handle=?, nickname=? WHERE session_id=? AND guest_key=?",
                              (gi.get("handle", ""), gi.get("nickname", ""), sess.session_id, gi["key"]))
            watched = self.db.account(handle=gi["handle"]) if gi.get("handle") else None
            if kind == "guest_named" and not watched:
                return
            if watched:
                self.emit_event("guest_watched", tr("{who} joined {who2}'s live as a guest", who=logic.who(gi.get('nickname'), gi['handle']), who2=self.who(acc)),
                           gi.get("nickname", ""), watched, f"https://www.tiktok.com/@{handle}/live",
                           image=watched.get("avatar_path") or "",
                           buttons=[(tr("Watch"), f"watch:{handle}"), (tr("Mute"), "mute")])
            elif gi.get("initial"):
                pass  # already on screen when we connected: listed in the Guests tab, not announced
            else:
                who = ("@" + gi["handle"]) if gi.get("handle") else tr("Guest #{id}", id=gi.get('id', '')[-6:])
                body = (gi.get("nickname", "") if gi.get("resolved") else
                        tr("Name appears once they chat, like or rank in this room (or were seen in an earlier live)"))
                self.emit_event("guest_join", tr("{who} joined @{handle}'s live on screen", who=who, handle=handle), body,
                           acc, f"https://www.tiktok.com/@{handle}/live", gi,
                           notify=bool(self.settings.get("guests.alert_every_guest")))
        elif kind == "spotted":
            u = p["user"]
            key = (u.get("id") or u.get("handle"), handle)
            cd = float(self.settings.get("audience.cooldown"))
            if sess.session_id:
                self.db.add_sighting(sess.session_id, handle, u.get("id", ""), u.get("handle", ""),
                                     u.get("nickname", ""), p["kind"], str(p.get("detail", ""))[:300])
            if time.time() - self.spot_cooldown.get(key, 0) >= cd:
                self.spot_cooldown[key] = time.time()
                self.emit_event("audience_spotted", tr(_SPOTTED.get(p["kind"], _SPOTTED[""]), who=logic.who(u.get('nickname'), u.get('handle') or ''), who2=self.who(acc)),
                           str(p.get("detail", ""))[:200], acc, f"https://www.tiktok.com/@{handle}/live",
                           {"user": u, "kind": p["kind"]}, buttons=[(tr("Watch"), f"watch:{handle}"), (tr("Mute"), "mute")])
        elif kind == "ended":
            self._spawn(self._mark_ended(acc))
        elif kind == "closed":
            self._flush_users(sess)
            if sess.session_id:
                st = sess.stats
                self.db.update_session(sess.session_id, ended_ts=time.time(), peak_viewers=st.peak,
                                       total_viewers=st.total_viewers, likes=st.likes, diamonds=st.diamonds,
                                       comments=st.comments, gifts=st.gifts)
            if self.chat_buffers.get(handle) is buf:  # this connection's latest chat lines: not kept once it is over
                self.chat_buffers.pop(handle, None)   # (a new connection to the same account has its own)
            if self.sessions.get(handle) is sess:
                self.sessions.pop(handle, None)
                if p.get("ended"):
                    self._spawn(self._mark_ended(acc))
                else:
                    self.check_now(acc["id"], ("live",))
            self.state_changed.emit()

    def _keyword_check(self, acc: dict, p: dict) -> None:
        """Alert when a chat message contains one of the user's keywords (their name, 'collab', a question...)."""
        from .logic import items
        words = [w.lower() for w in items(self.acc_get(acc, "live.keywords"))]   # any language's comma
        words = [w for w in words if w]
        text = (p.get("text") or "").lower()
        if not words or not text:
            return
        hit = next((w for w in words if w in text), None)
        if not hit:
            return
        key = ("kw", hit, acc["handle"])
        if time.time() - self.spot_cooldown.get(key, 0) < float(self.settings.get("live.keyword_cooldown")):
            return
        self.spot_cooldown[key] = time.time()
        u = p.get("user") or {}
        self.emit_event("chat_keyword", tr("\"{hit}\" in {who}'s chat", hit=hit, who=self.who(acc)),
                        f"{logic.who(u.get('nickname'), u.get('handle') or 'viewer')}: {(p.get('text') or '')[:200]}",
                        acc, f"https://www.tiktok.com/@{acc['handle']}/live", {"keyword": hit, "user": u},
                        buttons=[(tr("Watch"), f"watch:{acc['handle']}"), (tr("Mute"), "mute")])

    def mark_moment(self, handle: str, note: str = "") -> float | None:
        """Mark 'now' in a connected live; returns seconds since the broadcast was joined."""
        s = self.sessions.get(handle)
        if not s or not s.connected:
            return None
        ts = s.mark(note)
        return ts - s.stats.started
