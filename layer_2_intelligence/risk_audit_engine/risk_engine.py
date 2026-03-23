from __future__ import annotations
import numpy as np
def apply_markups(base_costs: dict, ladders: dict) -> dict:
    subtotal = sum(base_costs.values())
    total = subtotal * (1 + ladders.get('ohp',0.0))
    total *= (1 + ladders.get('tax',0.0))
    total *= (1 + ladders.get('contingency',0.0))
    out = dict(base_costs); out.update({'subtotal': subtotal, 'total': total}); return out
def monte_carlo_total(base: float, sigma_pct: float=0.12, iters: int=2000):
    draws = np.random.lognormal(mean=0.0, sigma=sigma_pct, size=iters)*base
    import numpy as np2
    p10,p50,p90 = np2.percentile(draws,[10,50,90])
    return float(p10),float(p50),float(p90)
