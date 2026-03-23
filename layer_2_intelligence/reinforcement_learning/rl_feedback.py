# --- Recommendation Feedback Loop & RL ---------------------------------------
# Assumptions:
# - FeedbackCollector logs engagement per (user, video).
# - RewardModel maps events -> scalar reward.
# - BanditLearner updates arm (video/category) values.
# - RLTrainer skeleton for policy gradient updates (simplified).
# - Evaluation tracks CTR, average reward, etc.

import math
import random
from collections import defaultdict, deque

class FeedbackCollector:
    def __init__(self, maxlen=10000):
        self.events = deque(maxlen=maxlen)

    def log(self, user_id, video_id, event_type, value=1.0):
        self.events.append({'uid': user_id, 'vid': video_id, 'type': event_type, 'val': value})

    def batch(self, n=100):
        out = []
        for _ in range(min(n, len(self.events))):
            out.append(self.events.popleft())
        return out


class RewardModel:
    DEFAULT_WEIGHTS = {
        'watch_time': 0.5,  # seconds normalized
        'like': 2.0,
        'share': 3.0,
        'comment': 2.5,
        'skip': -1.0,
        'replay': 1.5,
    }

    def __init__(self, weights=None):
        self.w = dict(weights or self.DEFAULT_WEIGHTS)

    def compute(self, events):
        return sum(self.w.get(e['type'],0.0) * e['val'] for e in events)


class BanditLearner:
    """Multi-armed bandit with UCB1."""
    def __init__(self):
        self.counts = defaultdict(int)   # arm -> n
        self.values = defaultdict(float) # arm -> mean reward
        self.total = 0

    def select(self, arms):
        if not arms:
            return None
        for a in arms:
            if self.counts[a] == 0:
                return a
        # UCB
        ucb_scores = {}
        for a in arms:
            mean = self.values[a]
            n = self.counts[a]
            bonus = math.sqrt(2*math.log(self.total+1)/(n)) if n>0 else float('inf')
            ucb_scores[a] = mean + bonus
        return max(ucb_scores.items(), key=lambda kv: kv[1])[0]

    def update(self, arm, reward):
        self.total += 1
        self.counts[arm] += 1
        n = self.counts[arm]
        prev = self.values[arm]
        self.values[arm] += (reward - prev)/n


class RLTrainer:
    """Simplified policy gradient skeleton."""
    def __init__(self, lr=0.01):
        self.lr = lr
        self.policy = defaultdict(float)  # video_id -> weight

    def update(self, trajectory):
        # trajectory: list of (video_id, reward)
        for vid, r in trajectory:
            grad = r  # placeholder for ∇ log π * reward
            self.policy[vid] += self.lr * grad

    def sample(self, videos, k=1):
        weights = [math.exp(self.policy[v]) for v in videos]
        tot = sum(weights) or 1.0
        probs = [w/tot for w in weights]
        return random.choices(videos, weights=probs, k=k)


class Evaluator:
    def __init__(self):
        self.clicks = 0
        self.impressions = 0
        self.rewards = []

    def log_impression(self):
        self.impressions += 1

    def log_click(self):
        self.clicks += 1

    def log_reward(self, r):
        self.rewards.append(r)

    def summary(self):
        ctr = (self.clicks / self.impressions) if self.impressions else 0
        avg_r = (sum(self.rewards)/len(self.rewards)) if self.rewards else 0
        return {'ctr': round(ctr,4), 'avg_reward': round(avg_r,3), 'n': self.impressions}
