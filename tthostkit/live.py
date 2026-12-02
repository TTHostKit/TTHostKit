"""A connection to one live room via TikTokLive 7.x (no login).

Event attributes are read directly: `event.to_dict()` crashes on 7.0.1.
Everything here runs on the engine's asyncio loop; results go out through
`emit(kind, payload)`, which the engine bridges to Qt signals.
"""
from __future__ import annotations

import asyncio
import importlib
import json
import logging
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Any, Callable

from .i18n import tr, N_

log = logging.getLogger("tthostkit.live")

QUALITY_ORDER = ["FULL_HD1", "HD1", "SD1", "SD2"]


def g(o: Any, *path: str) -> Any:
    for k in path:
        if o is None:
            return None
        o = getattr(o, k, None)
    return o


def message_id(e: Any) -> str:
    """TikTok's id of one chat-room message (common.msg_id), or '' when the event carries none."""
    try:
        mid = g(e, "common", "msg_id") or g(e, "base_message", "message_id")
        return str(mid) if isinstance(mid, (int, str)) and not isinstance(mid, bool) and mid else ""
    except Exception:  # noqa: BLE001 - an id is a bonus; a gift is logged without one
        return ""


def user_info(u: Any) -> dict | None:
    if u is None:
        return None
    uid = g(u, "id")
    handle = g(u, "display_id") or g(u, "unique_id") or ""
    if not uid and not handle:
        return None
    av = (g(u, "avatar_thumb", "url_list") or [None])[0] or ""
    return {"id": str(uid or ""), "handle": str(handle or ""), "nickname": str(g(u, "nickname") or ""),
            "followers": g(u, "follow_info", "follower_count"), "avatar": av}


def find_users(obj: Any, depth: int = 0, out: list | None = None, seen: set | None = None) -> list[dict]:
    """Walk a betterproto message and collect every embedded User."""
    out = [] if out is None else out
    seen = set() if seen is None else seen
    if obj is None or depth > 6 or id(obj) in seen:
        return out
    seen.add(id(obj))
    if isinstance(obj, (list, tuple)):
        for x in obj[:50]:
            find_users(x, depth + 1, out, seen)
        return out
    fields = getattr(obj, "__dataclass_fields__", None)
    if not fields:
        return out
    if "display_id" in fields and "nickname" in fields:
        ui = user_info(obj)
        if ui:
            out.append(ui)
        return out
    for name in fields:
        try:
            v = getattr(obj, name)
        except Exception:
            continue
        if isinstance(v, (str, bytes, int, float, bool)) or v is None:
            continue
        find_users(v, depth + 1, out, seen)
    return out


def pick_stream(room_info: dict, quality: str = "best") -> str:
    su = (room_info or {}).get("stream_url") or {}
    flv = su.get("flv_pull_url") or {}
    if quality != "best" and flv.get(quality):
        return flv[quality]
    for q in QUALITY_ORDER:
        if flv.get(q):
            return flv[q]
    if flv:
        return next(iter(flv.values()))
    hls = su.get("hls_pull_url")
    return hls or ""


class LiveStats:
    def __init__(self) -> None:
        self.viewers = 0
        self.peak = 0
        self.total_viewers = 0
        self.likes = 0
        self.comments = 0
        self.gifts = 0
        self.diamonds = 0
        self.follows = 0
        self.shares = 0
        self.joins = 0
        self.top_viewers: list[dict] = []
        self.ranked: dict[str, dict] = {}  # everyone TikTok has ranked in this room, with their best score
        self.gifters: Counter = Counter()
        self.gifter_info: dict[str, dict] = {}
        self.started = time.time()
        # everyone seen in the room and what they did: key -> {user, comments, gifts, diamonds, likes,
        # follows, shares, joins, first, last}
        self.people: dict[str, dict] = {}

    def person(self, u: dict | None, now: float | None = None) -> dict | None:
        if not u:
            return None
        key = str(u.get("id") or "") or ("@" + str(u.get("handle") or ""))
        if key in ("", "@"):
            return None
        now = now or time.time()
        rec = self.people.get(key)
        if rec is None:
            rec = self.people[key] = {"user": u, "comments": 0, "gifts": 0, "diamonds": 0, "likes": 0, "follows": 0,
                                      "shares": 0, "joins": 0, "first": now, "last": now}
        else:
            rec["last"] = now
            if u.get("handle") and not rec["user"].get("handle"):
                rec["user"] = u
        return rec

    def people_rows(self) -> list[dict]:
        """Everyone seen, as plain rows for a table or the log."""
        return [{"user": r["user"], **{k: r[k] for k in ("comments", "gifts", "diamonds", "likes", "follows", "shares",
                                                         "joins", "first", "last")}} for r in list(self.people.values())]

    def as_dict(self) -> dict:
        top_g = [dict(self.gifter_info.get(k, {"handle": k}), diamonds=v) for k, v in self.gifters.most_common(100)]
        return {k: getattr(self, k) for k in ("viewers", "peak", "total_viewers", "likes", "comments", "gifts",
                                                "diamonds", "follows", "shares", "joins", "started")} | {
            "top_viewers": self.top_viewers, "top_gifters": top_g, "gifters_n": len(self.gifters)}


class LiveSession:
    def __init__(self, handle: str, account_id: int, emit: Callable[[str, dict], None], *,
                 proxy_kwargs: dict | None = None, quality: str = "best", chatlog: Path | None = None,
                 log_joins: bool = False, detect_guests: bool = True, spot_ids: set[str] | None = None,
                 spot_handles: set[str] | None = None, reconnects: int = 5, end_grace: int = 90,
                 resolver: Callable[[str], dict | None] | None = None):
        self.resolver = resolver
        # Given a line for the chat log, returns it without the people who asked to be erased, or None when
        # nothing of it is left to write (erase.guard). None here: every line is written as it is.
        self.keep_out: Callable[[dict], dict | None] | None = None
        self.handle = handle
        self.account_id = account_id
        self.emit = emit
        self.proxy_kwargs = proxy_kwargs or {}
        self.quality = quality
        self.chatlog = chatlog
        self.log_joins = log_joins
        self.detect_guests = detect_guests
        self.spot_ids = spot_ids or set()
        self.spot_handles = {h.lower() for h in (spot_handles or set())}
        self.reconnects = reconnects
        self.end_grace = end_grace
        self.stats = LiveStats()
        self.room_info: dict = {}
        self.room_id = ""
        self.stream_url = ""
        self.title = ""
        self.host_id = ""
        self.guests: dict[str, dict] = {}
        self.users_seen: dict[str, dict] = {}
        self.ended = False
        self.connected = False
        self.session_id: int | None = None
        self._client = None
        self._task: asyncio.Task | None = None
        self._stop = asyncio.Event()
        from .battle import BattleTracker
        self.battles = BattleTracker(host_handle=handle)  # the running score of a host-against-host battle
        self._battle_shown = 0.0
        from .battle import GuestScores
        self.scores = GuestScores()  # the points of everyone on screen in a multi-guest game
        self._scores_shown = 0.0
        self.seen_types: dict[str, int] = {}  # every kind of message this room sent, for diagnosis
        self._like_buf: dict[str, int] = {}
        self._rank_sig: tuple | None = None
        self._rank_logged = 0.0
        self._fh = None
        self._fh_lock = threading.Lock()
        self._last_stats_emit = 0.0
        self._layout_seen = False

    # -- lifecycle -------------------------------------------------------------
    def start(self) -> asyncio.Task:
        self._task = asyncio.ensure_future(self._run())
        return self._task

    async def stop(self) -> None:
        self._stop.set()
        await self._disconnect()
        if self._task:
            try:
                await asyncio.wait_for(self._task, 10)
            except (asyncio.TimeoutError, asyncio.CancelledError, Exception):
                pass

    async def _disconnect(self) -> None:
        c = self._client
        if c is not None:
            try:
                await c.disconnect()
            except Exception:
                pass

    async def _run(self) -> None:
        attempts = 0
        try:
            while not self._stop.is_set() and not self.ended:
                try:
                    await self._connect_once()
                    attempts = 0
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    name = type(e).__name__
                    if "UserOffline" in name or "NotLive" in name:
                        self.ended = True
                        break
                    log.warning("live %s connect error: %s: %s", self.handle, name, e)
                    self.emit("error", {"message": f"{name}: {e}"})
                if self._stop.is_set() or self.ended:
                    break
                attempts += 1
                if attempts > self.reconnects:
                    break
                # still live? wait a little then try again
                self.emit("status", {"text": tr("Reconnecting ({attempts}/{total})", attempts=attempts, total=self.reconnects)})
                try:
                    await asyncio.wait_for(self._stop.wait(), min(5 * attempts, 30))
                except asyncio.TimeoutError:
                    pass
        finally:
            self.connected = False
            if self._fh:
                if self.seen_types:
                    self._log({"t": "seen", "ts": time.time(), "types": dict(self.seen_types)})
                rows = self.stats.people_rows()
                if rows:  # the whole audience in one line: everyone seen and what they did, joiners included
                    rows.sort(key=lambda r: (-r["diamonds"], -r["comments"], -r["likes"]))
                    self._log({"t": "people", "ts": time.time(), "rows": rows[:20000]})
                with self._fh_lock:  # a marker may be being written from another thread
                    try:
                        self._fh.close()
                    except OSError:
                        pass
                    self._fh = None
            self.emit("closed", {"ended": self.ended, "stats": self.stats.as_dict()})

    async def _connect_once(self) -> None:
        # the first load of the library takes seconds: done on a helper thread, so this account's other
        # work (and every other room on this loop) is not held up while it loads
        await asyncio.get_running_loop().run_in_executor(None, importlib.import_module, "TikTokLive")
        from TikTokLive import TikTokLiveClient
        from TikTokLive import events as E

        c = TikTokLiveClient(unique_id=self.handle, **self.proxy_kwargs)
        self._client = c

        @c.on(E.ConnectEvent)
        async def _on_connect(_e):
            self.room_info = c.room_info or {}
            self.room_id = str(c.room_id or "")
            self.title = self.room_info.get("title") or ""
            owner = self.room_info.get("owner") or {}
            self.host_id = str(owner.get("id_str") or owner.get("id") or self.room_info.get("owner_user_id") or "")
            self.stream_url = pick_stream(self.room_info, self.quality)
            self.stats.viewers = int(self.room_info.get("user_count") or 0)
            self.stats.total_viewers = int((self.room_info.get("stats") or {}).get("total_user") or 0)
            self.connected = True
            if self.chatlog and self._fh is None:
                try:
                    self.chatlog.parent.mkdir(parents=True, exist_ok=True)
                    self._fh = open(self.chatlog, "a", encoding="utf-8")
                except OSError as e:  # the live is still shown and counted; only its chat is not saved
                    log.warning("live %s: the chat log could not be opened (%s)", self.handle, e)
            self.emit("connected", {"room_id": self.room_id, "title": self.title, "stream_url": self.stream_url,
                                    "cover": ((self.room_info.get("cover") or {}).get("url_list") or [""])[0],
                                    "viewers": self.stats.viewers})
            self._log({"t": "connect", "ts": time.time(), "room_id": self.room_id, "title": self.title})

        @c.on(E.CommentEvent)
        async def _on_comment(e):
            text = getattr(e, "content", None) or getattr(e, "comment", None) or ""
            emotes = []
            for em in getattr(e, "emotes", None) or []:
                eid = str(g(em, "emote", "emote_id") or "")
                url = (g(em, "emote", "image", "url_list") or [""])[0]
                if eid and url:
                    emotes.append({"id": eid, "url": url})
            u = self._seen(e.user, "comment", text or ("[sticker]" if emotes else ""))
            self.stats.comments += 1
            p = {"user": u, "text": text, "emotes": emotes, "ts": time.time()}
            self._log({"t": "comment", **p})
            self.emit("comment", p)

        @c.on(E.GiftEvent)
        async def _on_gift(e):
            u = self._seen(e.user, "gift", g(e, "gift", "name") or "")
            name = g(e, "gift", "name") or "gift"
            diamonds = int(g(e, "gift", "diamond_count") or 0)
            count = int(getattr(e, "repeat_count", 1) or 1)
            streaking = bool(getattr(e, "streaking", False))
            if streaking:
                return
            total = diamonds * count
            self.stats.gifts += count
            self.stats.diamonds += total
            if u:
                key = u["handle"] or u["id"]
                self.stats.gifters[key] += total
                self.stats.gifter_info[key] = u
                rec = self.stats.person(u)
                if rec is not None:
                    rec["gifts"] += count
                    rec["diamonds"] += total
            icon = (g(e, "gift", "image", "url_list") or [""])[0] if g(e, "gift", "image") else ""
            p = {"user": u, "gift": name, "count": count, "diamonds": total, "icon": icon, "ts": time.time()}
            mid = message_id(e)  # TikTok's own id of this message: lets a gift delivered twice be counted once later
            self._log({"t": "gift", **p, **({"mid": mid} if mid else {})})
            self.emit("gift", p)
            self._emit_stats()

        @c.on(E.LikeEvent)
        async def _on_like(e):
            lu = self._seen(e.user, "like", "")
            n_likes = int(getattr(e, "count", 1) or 1)
            rec = self.stats.person(lu)
            if rec is not None:  # likes are counted per person and saved in batches (they arrive in floods)
                rec["likes"] += n_likes
                key = str(lu.get("id") or "") or ("@" + str(lu.get("handle") or ""))
                self._like_buf[key] = self._like_buf.get(key, 0) + n_likes
            total = getattr(e, "total", None)
            if total:
                self.stats.likes = max(self.stats.likes, int(total))
            else:
                self.stats.likes += int(getattr(e, "count", 1) or 1)
            self._emit_stats()

        @c.on(E.JoinEvent)
        async def _on_join(e):
            u = self._seen(e.user, "join", "")
            self.stats.joins += 1
            if self.log_joins:
                self._log({"t": "join", "user": u, "ts": time.time()})
                self.emit("join", {"user": u})

        @c.on(E.FollowEvent)
        async def _on_follow(e):
            u = self._seen(e.user, "follow", "")
            self.stats.follows += 1
            self._log({"t": "follow", "user": u, "ts": time.time()})
            self.emit("social", {"user": u, "action": N_("followed the host")})   # also a key ("follow" in action): whoever shows it calls tr()

        @c.on(E.ShareEvent)
        async def _on_share(e):
            u = self._seen(e.user, "share", "")
            self.stats.shares += 1
            self._log({"t": "share", "user": u, "ts": time.time()})
            self.emit("social", {"user": u, "action": N_("shared the live")})

        @c.on(E.RoomUserSeqEvent)
        async def _on_seq(e):
            self.stats.viewers = int(getattr(e, "total", 0) or 0)
            self.stats.peak = max(self.stats.peak, self.stats.viewers)
            self.stats.total_viewers = max(self.stats.total_viewers, int(getattr(e, "total_user", 0) or 0))
            top = []
            for r in (getattr(e, "ranks", None) or []):  # everyone TikTok ranks, not a cut of them
                u = self._seen(getattr(r, "user", None), "top_viewer", "")
                if u:
                    top.append(dict(u, score=getattr(r, "score", None) or getattr(r, "coin_count", None)))
            if top:
                # TikTok sends only its current top few. Keep everyone it has ranked, so the list grows
                # instead of forgetting people as they drop out of the top.
                for x in top:
                    k = str(x.get("id") or x.get("handle") or "")
                    if k:
                        old = self.stats.ranked.get(k)
                        sc = int(x.get("score") or 0)
                        if old is None or sc >= int(old.get("score") or 0):
                            self.stats.ranked[k] = dict(x, score=sc)
                self.stats.top_viewers = sorted(self.stats.ranked.values(), key=lambda r: -int(r.get("score") or 0))[:500]
                sig = tuple((x.get("id"), x.get("score")) for x in top)
                now = time.time()
                if sig != self._rank_sig and now - self._rank_logged >= 60:  # TikTok's own ranking, once a minute
                    self._rank_sig, self._rank_logged = sig, now
                    self._log({"t": "rank", "ts": now, "top": top})
            self._emit_stats(force=True)

        fan_ev = getattr(E, "LinkMicFanTicketMethodEvent", None)
        if fan_ev is not None:
            @c.on(fan_ev)
            async def _on_fan(e):
                self._guest_scores(e)  # the points of everyone on screen: the score of a multi-guest game
                if not self.detect_guests:
                    return
                lst = g(e, "fan_ticket_room_notice", "user_fan_ticket") or []
                ids = [str(getattr(x, "user_id", "") or "") for x in lst]
                if ids:
                    self._update_guest_ids(ids)

        async def _on_link(e):
            # some link-mic messages embed full user profiles - use them to name guests
            for u in find_users(e):
                if u["id"]:
                    self.users_seen.setdefault(u["id"], u)
                    if "user:" + u["id"] in self.guests:
                        self._resolve_guest(u)

        async def _on_battle(e):
            self._battle(e, announce=True)

        async def _on_armies(e):
            self._battle(e, announce=False)

        for name, fn in (("LinkMicBattleEvent", _on_battle), ("LinkMicArmiesEvent", _on_armies)):
            ev = getattr(E, name, None)
            if ev is not None:
                c.add_listener(ev, fn)

        for name in ("LinkEvent", "LinkLayerEvent", "LinkMicMethodEvent", "LinkMicBattleEvent", "LinkMicArmiesEvent"):
            ev = getattr(E, name, None)
            if ev is not None:
                c.add_listener(ev, _on_link)

        @c.on(E.LiveEndEvent)
        async def _on_end(_e):
            self.ended = True
            self.emit("ended", {})
            await self._disconnect()

        @c.on(E.DisconnectEvent)
        async def _on_disc(_e):
            self.connected = False
            self.emit("status", {"text": tr("Disconnected")})

        async def _count(e):  # which kinds of message this room sends: saved with the log, to diagnose new features
            n = type(e).__name__
            self.seen_types[n] = self.seen_types.get(n, 0) + 1

        for n in dir(E):
            ev = getattr(E, n, None)
            if isinstance(ev, type) and n.endswith("Event") and n not in ("WebsocketResponseEvent", "ConnectEvent"):
                try:
                    c.add_listener(ev, _count)
                except Exception:  # noqa: BLE001 - counting is a bonus
                    pass

        task = await c.start(fetch_room_info=True)
        stopper = asyncio.ensure_future(self._stop.wait())
        await asyncio.wait({task, stopper}, return_when=asyncio.FIRST_COMPLETED)
        stopper.cancel()
        if self._stop.is_set():
            await self._disconnect()
        try:
            await asyncio.wait_for(task, 5)
        except (asyncio.TimeoutError, asyncio.CancelledError, Exception):
            pass
        try:
            await c.web.close()
        except Exception:
            pass

    # -- helpers -----------------------------------------------------------------
    def _seen(self, u: Any, kind: str, detail: str) -> dict | None:
        info = user_info(u)
        if not info:
            return None
        if info["id"]:
            self.users_seen[info["id"]] = info
            if "user:" + info["id"] in self.guests:
                self._resolve_guest(info)
        rec = self.stats.person(info)
        if rec is not None and kind in ("comment", "follow", "share", "join"):
            rec[kind + "s"] += 1
        hit = (info["id"] and info["id"] in self.spot_ids) or (info["handle"] and info["handle"].lower() in self.spot_handles)
        if hit and info["handle"].lower() != self.handle.lower():
            self.emit("spotted", {"user": info, "kind": kind, "detail": detail})
        return info

    def _lookup(self, uid: str) -> dict | None:
        if uid in self.users_seen:
            return self.users_seen[uid]
        if self.resolver:
            try:
                return self.resolver(uid)
            except Exception:
                return None
        return None

    def _update_guest_ids(self, ids: list[str]) -> None:
        """Guests by real user ID (from the link-mic fan-ticket list, which names everyone on screen)."""
        current = {i for i in ids if i and i != self.host_id}
        initial = not self._layout_seen
        self._layout_seen = True
        changed = False
        for gk, gi in self.guests.items():
            if gi.get("id") not in current and not gi.get("left"):
                gi["left"] = time.time()
                changed = True
                self.emit("guest_left", {"guest": gi})
        for uid in current:
            gk = "user:" + uid
            if gk in self.guests and not self.guests[gk].get("left"):
                continue
            known = self._lookup(uid)
            gi = {"key": gk, "id": uid, "handle": (known or {}).get("handle", ""),
                  "nickname": (known or {}).get("nickname", ""), "avatar": (known or {}).get("avatar", ""),
                  "joined": time.time(), "resolved": bool(known), "initial": initial}
            self.guests[gk] = gi
            changed = True
            self.emit("guest_join", {"guest": gi})
            if uid in self.spot_ids or (gi["handle"] and gi["handle"].lower() in self.spot_handles):
                self.emit("spotted", {"user": gi, "kind": "guest", "detail": tr("on screen as a guest")})
        if changed:
            self._log({"t": "guests", "guests": list(self.guests.values()), "ts": time.time()})
            self._emit_stats(force=True)

    def _resolve_guest(self, info: dict) -> None:
        """A guest we only knew by ID just showed up in chat/likes/ranks: fill in the name."""
        gi = self.guests.get("user:" + info["id"])
        if gi and not gi.get("resolved"):
            gi.update(handle=info["handle"], nickname=info["nickname"], avatar=info.get("avatar", ""), resolved=True)
            self.emit("guest_named", {"guest": gi})
            self._log({"t": "guests", "guests": list(self.guests.values()), "ts": time.time()})
            self._emit_stats(force=True)

    def mark(self, note: str = "") -> float:
        """Drop a marker into the chat log (a moment the user wants to find again when editing)."""
        ts = time.time()
        self._log({"t": "marker", "ts": ts, "note": note})
        return ts

    def _emit_stats(self, force: bool = False) -> None:
        now = time.time()
        if now - getattr(self, "_last_stats_log", 0.0) >= 15:  # viewer curve for the broadcast report
            self._last_stats_log = now
            st = self.stats
            self._log({"t": "stats", "ts": now, "viewers": st.viewers, "likes": st.likes,
                       "total_viewers": st.total_viewers})
            if self._like_buf:
                buf, self._like_buf = self._like_buf, {}
                self._log({"t": "likes", "ts": now, "by": [
                    {"user": (self.stats.people.get(k) or {}).get("user") or {"id": k}, "count": n}
                    for k, n in sorted(buf.items(), key=lambda x: -x[1])[:300]]})
        if force or now - self._last_stats_emit > 2:
            self._last_stats_emit = now
            self.emit("stats", self.stats.as_dict() | {"guests": [g_ for g_ in self.guests.values() if not g_.get("left")]})

    def _name_of(self, uid: str) -> dict | None:
        """Who a user id on screen is: the host, a named guest, or anyone seen in the room."""
        if uid and uid == self.host_id:
            return {"handle": self.handle, "nickname": ""}
        gst = self.guests.get("user:" + uid)
        if gst and (gst.get("handle") or gst.get("nickname")):
            return gst
        return self._lookup(uid)

    def _guest_scores(self, e) -> None:
        """Everyone on screen has points (the bar under each box in a multi-guest game): keep the
        standings for the scoreboard and save them with the chat."""
        try:
            d = e.to_dict()
        except Exception:  # noqa: BLE001 - fall back to reading the fields one by one
            lst = g(e, "fan_ticket_room_notice", "user_fan_ticket") or []
            d = {"fanTicketRoomNotice": {
                "matchId": g(e, "fan_ticket_room_notice", "match_id") or 0,
                "playId": g(e, "fan_ticket_room_notice", "play_id") or 0,
                "totalLinkmicFanTicket": g(e, "fan_ticket_room_notice", "total_linkmic_fan_ticket") or 0,
                "userFanTicket": [{"userId": getattr(x, "user_id", 0), "fanTicket": getattr(x, "fan_ticket", 0),
                                   "matchTotalScore": getattr(x, "match_total_score", 0), "matchRank": getattr(x, "match_rank", 0),
                                   "topGuestRank": getattr(x, "top_guest_rank", 0),
                                   "playInfo": {"score": g(x, "play_info", "score") or 0, "rank": g(x, "play_info", "rank") or 0,
                                                "targetScore": g(x, "play_info", "target_score") or 0}} for x in lst]}}
        now = time.time()
        self.scores.host_id = self.host_id or self.scores.host_id
        st = self.scores.update(d, now, self._name_of)
        if st is None or len(st["rows"]) < 2:
            return
        if now - self._scores_shown >= 1.0:
            self._scores_shown = now
            self.emit("scores", st)
        rec = self.scores.record(now)
        if rec:
            self._log(rec)

    def _battle(self, e, announce: bool) -> None:
        """A battle started, ended or its score moved: update the scoreboard and save the score."""
        try:
            d = e.to_dict()
        except Exception:  # noqa: BLE001 - a message we cannot read is skipped, the room stays connected
            return
        now = time.time()
        self.battles.host_id = self.host_id or self.battles.host_id
        st = self.battles.on_battle(d, now) if announce else self.battles.on_armies(d, now)
        if st is None:
            return
        for uid in self.battles.unnamed():  # name the hosts TikTok did not name: guests on screen, people seen
            who = self._name_of(uid)
            if who and (who.get("handle") or who.get("nickname")):
                self.battles.name_host(dict(who, id=uid))
        for h in (self.battles.cur or {}).get("hosts", {}).values():  # a rival host is a person too
            if h.get("handle"):
                self.users_seen.setdefault(h["id"], {"id": h["id"], "handle": h["handle"], "nickname": h.get("nickname") or ""})
        ended = st["status"] == "ended"
        if announce or ended or now - self._battle_shown >= 1.0:  # the score can move many times a second
            self._battle_shown = now
            self.emit("battle", self.battles.state(now) or st)
        rec = self.battles.record(now, force=announce)
        if rec:
            self._log(rec)

    def _log(self, rec: dict) -> None:
        if not self._fh:
            return
        if self.keep_out is not None:
            rec = self.keep_out(rec)
            if rec is None:
                return
        line = json.dumps(rec, ensure_ascii=False, default=str) + "\n"
        with self._fh_lock:  # markers are written from the window's thread, everything else from the room's
            fh = self._fh
            if fh is None:
                return
            try:
                fh.write(line)
                fh.flush()
            except (OSError, ValueError):  # ValueError: the file was closed meanwhile
                pass
