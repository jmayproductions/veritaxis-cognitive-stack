
from collections import defaultdict
import math, time

class ReputationSignal:
    def __init__(self):
        self.account_age_days=0; self.phone_verified=False; self.email_verified=False; self.two_factor_enabled=False
        self.followers=0; self.following=0; self.posts_last_24h=0; self.likes_last_24h=0; self.comments_last_24h=0; self.shares_last_24h=0
        self.view_like_ratio=0.0; self.view_comment_ratio=0.0; self.unique_devices_30d=1; self.unique_ips_7d=1; self.country_switches_7d=0
        self.comment_text_entropy=1.0; self.caption_similarity_7d=0.0; self.last_updated_ts=0

class ReputationStore:
    def __init__(self):
        self.signals=defaultdict(ReputationSignal); self.risk_scores=defaultdict(float); self.neighbors=defaultdict(set); self.actions={}
    def set_neighbors(self, user_id, neighbor_ids): self.neighbors[user_id]=set(neighbor_ids)

class AntiBotReputation:
    def __init__(self, store=None):
        self.store=store or ReputationStore()
        self.age_new_days=7; self.post_burst_threshold=20; self.device_diversity_threshold=5; self.ip_diversity_threshold=5; self.country_switch_threshold=2
        self.ff_ratio_threshold=5.0; self.low_entropy_threshold=0.3; self.high_similarity_threshold=0.7
        self.like_view_upper=0.5; self.comment_view_upper=0.1
        self.soft_limit_threshold=0.35; self.captcha_threshold=0.5; self.shadowban_threshold=0.75
        self.propagation_alpha=0.2; self.max_neighbors_considered=20
    def update_signals(self, user_id, **kwargs):
        s=self.store.signals[user_id]
        for k,v in kwargs.items():
            if hasattr(s,k): setattr(s,k,v)
        s.last_updated_ts=time.time()
    def link_users(self, a, b):
        self.store.neighbors[a].add(b); self.store.neighbors[b].add(a)
    def compute_risk(self, user_id):
        s=self.store.signals[user_id]; comps=[]
        age_new = 1.0 if s.account_age_days < self.age_new_days else 0.0
        burst = min(1.0, s.posts_last_24h / self.post_burst_threshold); comps.append(0.18*max(age_new, burst))
        unver = 1.0 - (1.0 if (s.phone_verified or s.email_verified) else 0.0)
        twofa = 1.0 - (1.0 if s.two_factor_enabled else 0.0); comps.append(0.12*(0.7*unver+0.3*twofa))
        ff_ratio = s.following / max(1, s.followers); ff_anom = min(1.0, ff_ratio / self.ff_ratio_threshold); comps.append(0.14*ff_anom)
        like_view = 1.0 if s.view_like_ratio > self.like_view_upper else s.view_like_ratio / self.like_view_upper
        comment_view = 1.0 if s.view_comment_ratio > self.comment_view_upper else s.view_comment_ratio / self.comment_view_upper
        comps.append(0.16*max(like_view, comment_view))
        dev_div = min(1.0, (s.unique_devices_30d-1)/max(1, self.device_diversity_threshold-1))
        ip_div = min(1.0, (s.unique_ips_7d-1)/max(1, self.ip_diversity_threshold-1))
        country_hop = min(1.0, s.country_switches_7d / max(1, self.country_switch_threshold)); comps.append(0.16*max(dev_div, ip_div, country_hop))
        low_entropy = 1.0 - s.comment_text_entropy; dup = s.caption_similarity_7d
        text_anom = max(min(1.0, low_entropy / max(1e-9, (1 - self.low_entropy_threshold))), min(1.0, dup / max(1e-9, self.high_similarity_threshold)))
        comps.append(0.14*text_anom)
        base_risk = sum(comps)
        neigh=list(self.store.neighbors[user_id])[:self.max_neighbors_considered]
        if neigh:
            avg_neighbor=sum(self.store.risk_scores[n] for n in neigh)/len(neigh)
            risk=(1-self.propagation_alpha)*base_risk + self.propagation_alpha*avg_neighbor
        else:
            risk=base_risk
        risk=max(0.0, min(1.0, risk)); self.store.risk_scores[user_id]=risk; return risk
    def decide(self, user_id):
        risk=self.store.risk_scores.get(user_id, self.compute_risk(user_id))
        if risk>=self.shadowban_threshold: action='shadowban'
        elif risk>=self.captcha_threshold: action='captcha'
        elif risk>=self.soft_limit_threshold: action='soft_limit'
        else: action='allow'
        self.store.actions[user_id]=action; return {'user_id': user_id, 'risk': risk, 'action': action}
