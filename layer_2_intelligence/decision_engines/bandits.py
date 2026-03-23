
import random

class ThompsonBandit:
    def __init__(self, sources=('follow','similar','trending','hashtag'), prior_a=1.0, prior_b=1.0):
        self.sources=list(sources); self.a={s: prior_a for s in self.sources}; self.b={s: prior_b for s in self.sources}; self.horizon=50
    def record_outcome(self, source, engaged):
        if engaged: self.a[source]+=1.0
        else: self.b[source]+=1.0
    def suggest_mix(self):
        draws={s: random.betavariate(self.a[s], self.b[s]) for s in self.sources}; total=sum(draws.values()) or 1.0
        return {s: v/total for s,v in draws.items()}
