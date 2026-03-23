# ux_prediction_engine.py
# Simulated AI-driven attention/UX prediction

import random
from typing import Dict

class UXPredictionEngine:
    def predict_attention(self, page_layout: Dict[str, int]) -> Dict[str, float]:
        """Return pseudo attention score in [0,1] scaled by declared importance."""
        out = {}
        for eid, importance in page_layout.items():
            base = random.uniform(0.3, 0.9)
            out[eid] = min(1.0, base * max(0.2, float(importance)))
        return out

    def heatmap(self, predictions: Dict[str, float]) -> str:
        lines = []
        for eid, score in predictions.items():
            bars = int(score * 10)
            lines.append(f"{eid:20s} | {'█'*bars} {score:.2f}")
        return "\n".join(lines)
