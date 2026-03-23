class TikTokRecommendationEngine:
    ...
    # [Truncated for brevity: unchanged code above remains the same]


# --- For You Feed Mixer -------------------------------------------------------
# Assumptions:
# - Takes scored candidates from multiple sources (rec model, trending, follow, ads).
# - Applies blending rules, diversity constraints, and source quotas.
# - Outputs a ranked list for the For You feed.

import heapq

class Candidate:
    def __init__(self, video_id, score, source, meta=None):
        self.video_id = video_id
        self.score = score
        self.source = source  # 'rec' | 'trending' | 'follow' | 'ad'
        self.meta = meta or {}

    def __lt__(self, other):
        return self.score < other.score


class ForYouMixer:
    def __init__(self, source_quota=None, diversity_gap=5):
        self.source_quota = source_quota or {'ad': 0.1, 'trending': 0.2, 'follow': 0.3, 'rec': 0.4}
        self.diversity_gap = diversity_gap

    def mix(self, candidates, limit=20):
        grouped = {}
        for c in candidates:
            grouped.setdefault(c.source, []).append(c)
        for g in grouped.values():
            g.sort(key=lambda x: x.score, reverse=True)
        out = []
        used_recent = []
        counts = {s: 0 for s in self.source_quota}
        total = 0
        while total < limit and any(grouped.values()):
            best_source = max(grouped.keys(), key=lambda s: (grouped[s][0].score if grouped[s] else -1))
            if not grouped[best_source]:
                grouped.pop(best_source)
                continue
            c = grouped[best_source].pop(0)
            if c.video_id in used_recent[-self.diversity_gap:]:
                continue
            out.append(c)
            used_recent.append(c.video_id)
            counts[c.source] += 1
            total += 1
        return out


# --- Livestream Core ----------------------------------------------------------
# Assumptions:
# - Creator starts a session, viewers join and chat, send gifts.
# - Moderation: slow mode, ban list, auto-mute spam.
# - Gifts are tokens convertible to payout via wallet.

import time
from collections import defaultdict

class LiveSession:
    def __init__(self, session_id, creator_id, title):
        self.session_id = session_id
        self.creator_id = creator_id
        self.title = title
        self.start_ts = time.time()
        self.end_ts = None
        self.viewers = set()
        self.chat = []  # list of (ts, user_id, text)
        self.gifts = []  # list of (ts, user_id, gift_type, amount)
        self.banned = set()
        self.slow_mode = 0  # seconds between messages per user
        self.last_msg_ts = defaultdict(float)

    def join(self, user_id):
        self.viewers.add(user_id)

    def leave(self, user_id):
        self.viewers.discard(user_id)

    def send_chat(self, user_id, text):
        now = time.time()
        if user_id in self.banned:
            return False
        if self.slow_mode > 0 and (now - self.last_msg_ts[user_id]) < self.slow_mode:
            return False
        if self._is_spam(text):
            return False
        self.chat.append((now, user_id, text))
        self.last_msg_ts[user_id] = now
        return True

    def _is_spam(self, text):
        return len(text) > 300 or text.count('http') > 2

    def ban(self, user_id):
        self.banned.add(user_id)

    def add_gift(self, user_id, gift_type, amount):
        self.gifts.append((time.time(), user_id, gift_type, amount))

    def end(self):
        self.end_ts = time.time()


class GiftLedger:
    def __init__(self):
        self.ledger = defaultdict(list)  # creator_id -> list of (ts, user_id, type, amt)

    def record(self, session: LiveSession):
        for ts, uid, gtype, amt in session.gifts:
            self.ledger[session.creator_id].append((ts, uid, gtype, amt))

    def total_for_creator(self, creator_id):
        return sum(amt for _, _, _, amt in self.ledger.get(creator_id, []))


class PayoutService:
    def __init__(self, ledger: GiftLedger, rate=0.01):
        self.ledger = ledger
        self.rate = rate  # $ per token

    def compute_payout(self, creator_id):
        tokens = self.ledger.total_for_creator(creator_id)
        return tokens * self.rate


class Leaderboard:
    def __init__(self):
        self.top_gifters = defaultdict(lambda: defaultdict(int))  # creator -> user -> total

    def ingest_session(self, session: LiveSession):
        for _, uid, _, amt in session.gifts:
            self.top_gifters[session.creator_id][uid] += amt

    def top(self, creator_id, k=10):
        items = list(self.top_gifters[creator_id].items())
        items.sort(key=lambda x: x[1], reverse=True)
        return items[:k]


# --- Watch-Time Signals & Real-Time Feedback Loop -----------------------------
# Assumptions:
# - Events come from client pings (heartbeats), actions (like, share), and dwell.
# - SessionTracker aggregates per-session watch metrics; emits per-video signals.
# - WatchTimeSignalAggregator maintains rolling windows (short/long) per video & creator.
# - Reco loop consumes signals to update quality priors used by the feed scorer.

from collections import deque, defaultdict
import time

class WatchEvent:
    def __init__(self, user_id, video_id, ts, play_ms, visible=True, muted=False, interacted=False):
        self.user_id = user_id
        self.video_id = video_id
        self.ts = ts                 # unix seconds
        self.play_ms = play_ms       # delta since last event
        self.visible = visible
        self.muted = muted
        self.interacted = interacted # any interaction in window (tap, pause, scrub)


class ActionEvent:
    def __init__(self, user_id, video_id, ts, action):
        self.user_id = user_id
        self.video_id = video_id
        self.ts = ts
        self.action = action  # 'like'|'comment'|'share'|'follow'|'replay'|'skip'


class SessionTracker:
    """
    Tracks per-user session metrics for the current video being watched.
    Emits a compact summary when user skips or video ends.
    """
    def __init__(self):
        self.active = {}  # (user_id) -> {video_id, start_ts, watch_ms, engaged, actions}

    def start_video(self, user_id, video_id, ts=None):
        ts = ts or time.time()
        self.active[user_id] = {
            'video_id': video_id,
            'start_ts': ts,
            'watch_ms': 0,
            'engaged': False,
            'actions': set(),
        }

    def on_watch(self, evt: WatchEvent):
        st = self.active.get(evt.user_id)
        if not st or st['video_id'] != evt.video_id:
            # implicit start
            self.start_video(evt.user_id, evt.video_id, evt.ts)
            st = self.active[evt.user_id]
        if evt.visible:
            st['watch_ms'] += max(0, int(evt.play_ms))
        if evt.interacted and not st['engaged']:
            st['engaged'] = True

    def on_action(self, evt: ActionEvent):
        st = self.active.get(evt.user_id)
        if st and st['video_id'] == evt.video_id:
            st['actions'].add(evt.action)

    def finish_video(self, user_id, ts=None, reason='skip'):
        st = self.active.pop(user_id, None)
        if not st:
            return None
        ts = ts or time.time()
        return {
            'user_id': user_id,
            'video_id': st['video_id'],
            'session_len_ms': int((ts - st['start_ts']) * 1000),
            'watch_ms': st['watch_ms'],
            'engaged': st['engaged'],
            'actions': sorted(list(st['actions'])),
            'reason': reason,
        }


class RollingStats:
    """Maintains a rolling window of numeric samples with sum and count."""
    def __init__(self, maxlen=500):
        self.samples = deque(maxlen=maxlen)
        self.sum = 0.0
        self.count = 0

    def add(self, x):
        if len(self.samples) == self.samples.maxlen:
            old = self.samples.popleft()
            self.sum -= old
            self.count -= 1
        self.samples.append(x)
        self.sum += x
        self.count += 1

    def mean(self):
        return self.sum / self.count if self.count else 0.0


class WatchTimeSignalAggregator:
    """
    Aggregates per-video and per-creator signals used as priors in ranking:
      - avg watch rate: watch_ms / session_len_ms
      - completion proxy: watch_ms / assumed_video_len_ms (if available via meta)
      - interaction rate: P(action | exposure)
    Maintains short (last N) and long (last M) windows for stability.
    """
    def __init__(self, short_n=100, long_n=2000):
        self.short = defaultdict(lambda: RollingStats(maxlen=short_n))  # key -> stats
        self.long = defaultdict(lambda: RollingStats(maxlen=long_n))
        self.actions_short = defaultdict(lambda: RollingStats(maxlen=short_n))
        self.actions_long = defaultdict(lambda: RollingStats(maxlen=long_n))
        self.creator_map = {}  # video_id -> creator_id (optional wiring)
        self.video_len_ms = {} # video_id -> length_ms (optional)

    def register_video(self, video_id, creator_id=None, length_ms=None):
        if creator_id is not None:
            self.creator_map[video_id] = creator_id
        if length_ms is not None:
            self.video_len_ms[video_id] = length_ms

    def ingest_summary(self, summary):
        vid = summary['video_id']
        watch_ms = summary['watch_ms']
        session_ms = max(1, summary['session_len_ms'])
        wr = watch_ms / session_ms
        self.short[('v', vid)].add(wr)
        self.long[('v', vid)].add(wr)
        if vid in self.video_len_ms:
            cr = min(1.0, watch_ms / max(1, self.video_len_ms[vid]))
            self.short[('c', vid)].add(cr)
            self.long[('c', vid)].add(cr)
        acted = 1.0 if summary['actions'] else 0.0
        self.actions_short[('v', vid)].add(acted)
        self.actions_long[('v', vid)].add(acted)
        # propagate to creator if known
        cid = self.creator_map.get(vid)
        if cid:
            self.short[('creator_wr', cid)].add(wr)
            self.long[('creator_wr', cid)].add(wr)
            self.actions_short[('creator_act', cid)].add(acted)
            self.actions_long[('creator_act', cid)].add(acted)

    def priors_for_video(self, video_id):
        return {
            'wr_short': self.short[('v', video_id)].mean(),
            'wr_long': self.long[('v', video_id)].mean(),
            'cr_short': self.short[('c', video_id)].mean(),
            'cr_long': self.long[('c', video_id)].mean(),
            'act_short': self.actions_short[('v', video_id)].mean(),
            'act_long': self.actions_long[('v', video_id)].mean(),
        }

    def priors_for_creator(self, creator_id):
        return {
            'wr_short': self.short[('creator_wr', creator_id)].mean(),
            'wr_long': self.long[('creator_wr', creator_id)].mean(),
            'act_short': self.actions_short[('creator_act', creator_id)].mean(),
            'act_long': self.actions_long[('creator_act', creator_id)].mean(),
        }


# --- Online Tuner: Thompson Sampling for Source Weights -----------------------
# Assumptions:
# - Treat each source (follow/similar/trending/hashtag/sound) as an arm.
# - Reward = binary engagement within T seconds of exposure (e.g., like or 3s+ dwell).
# - Maintains Beta(a,b) per arm; selects proportions for the next mixing horizon.

import random

class ThompsonBandit:
    def __init__(self, sources=('follow','similar','trending','hashtag'), prior_a=1.0, prior_b=1.0):
        self.sources = list(sources)
        self.a = {s: prior_a for s in self.sources}
        self.b = {s: prior_b for s in self.sources}
        self.horizon = 50

    def record_outcome(self, source, engaged):
        if engaged:
            self.a[source] += 1.0
        else:
            self.b[source] += 1.0

    def suggest_mix(self):
        draws = {s: random.betavariate(self.a[s], self.b[s]) for s in self.sources}
        total = sum(draws.values()) or 1.0
        return {s: v/total for s, v in draws.items()}


# --- Wiring: Updating FeedScorer with Priors ----------------------------------
# Assumptions:
# - External orchestrator calls `apply_priors` before scoring batch.

class QualityCalibrator:
    def __init__(self, aggregator: WatchTimeSignalAggregator):
        self.agg = aggregator
        # weights for combining priors into a quality boost
        self.wr_w = 0.6
        self.cr_w = 0.2
        self.act_w = 0.2

    def apply_priors(self, candidate: Candidate):
        pri = self.agg.priors_for_video(candidate.video_id)
        # combine short/long with more weight on short for responsiveness
        wr = 0.7*pri['wr_short'] + 0.3*pri['wr_long']
        cr = 0.7*pri['cr_short'] + 0.3*pri['cr_long']
        act = 0.7*pri['act_short'] + 0.3*pri['act_long']
        boost = self.wr_w*wr + self.cr_w*cr + self.act_w*act
        # clamp and blend with existing global_quality
        candidate.global_quality = max(0.0, min(1.0, 0.5*candidate.global_quality + 0.5*boost))
        return candidate
