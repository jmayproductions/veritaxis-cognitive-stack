from __future__ import annotations
from typing import List, Tuple
def forecast_naive(ts: List[Tuple[str,float]], horizon: int=12) -> list[float]:
    last=ts[-1][1] if ts else 0.0; return [float(last)]*horizon
def forecast_arima(ts: List[Tuple[str,float]], horizon: int=12) -> list[float]:
    try:
        from statsmodels.tsa.arima.model import ARIMA
        import numpy as np
        if len(ts)<8: return forecast_naive(ts, horizon)
        y=[v for _,v in ts]
        res=ARIMA(y, order=(1,1,1)).fit()
        fc=res.forecast(steps=horizon)
        return [float(x) for x in fc]
    except Exception:
        return forecast_naive(ts, horizon)
def forecast_hf_remote(ts: List[Tuple[str,float]], horizon: int=12, model_id: str='amazon/tsmixer-energy-weekly'):
    import os
    try:
        import requests
    except Exception:
        return forecast_naive(ts, horizon)
    token=os.getenv('HUGGING_FACE_API_TOKEN','')
    if not token: return forecast_naive(ts, horizon)
    r=requests.post(f"https://api-inference.huggingface.co/models/{model_id}", headers={'Authorization': f'Bearer {token}'}, json={'inputs': {'past_values':[v for _,v in ts], 'prediction_length': horizon}}, timeout=60)
    if r.status_code!=200: return forecast_naive(ts, horizon)
    try:
        js=r.json()
        if isinstance(js, dict) and 'predictions' in js: preds=js['predictions']
        elif isinstance(js, list) and len(js) and 'forecast' in js[0]: preds=js[0]['forecast']
        else: preds=next((obj for obj in js if isinstance(obj,list)), [])
        return [float(x) for x in preds][:horizon]
    except Exception: return forecast_naive(ts, horizon)
