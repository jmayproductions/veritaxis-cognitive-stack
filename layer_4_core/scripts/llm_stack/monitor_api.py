"""
MaySkull Monitor API
System metrics endpoint: CPU, RAM, GPU, QPS
"""
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import psutil
import time
import threading
from typing import Dict

try:
    import torch
    from pynvml import nvmlInit, nvmlDeviceGetHandleByIndex, nvmlDeviceGetMemoryInfo
    HAS_GPU = torch.cuda.is_available()
    if HAS_GPU:
        nvmlInit()
        GPU_HANDLE = nvmlDeviceGetHandleByIndex(0)
except ImportError:
    print("⚠️  GPU monitoring not available (install pynvml)")
    HAS_GPU = False

app = FastAPI(
    title="MaySkull Monitor API",
    description="System resource monitoring and metrics",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# QPS tracking
qps_counter: Dict[str, Dict[str, int]] = {}

def monitor_qps_loop():
    """Background thread to calculate QPS every second"""
    while True:
        for key in qps_counter:
            qps_counter[key]["qps"] = qps_counter[key]["count"]
            qps_counter[key]["count"] = 0
        time.sleep(1)

threading.Thread(target=monitor_qps_loop, daemon=True).start()

def count_request(task: str):
    """Increment request counter for QPS calculation"""
    if task not in qps_counter:
        qps_counter[task] = {"count": 0, "qps": 0}
    qps_counter[task]["count"] += 1


@app.get("/")
def root():
    """API info"""
    return {
        "service": "MaySkull Monitor API",
        "version": "1.0.0",
        "endpoints": {
            "metrics": "GET /metrics - system resource usage",
            "ping": "GET /ping - health check"
        }
    }


@app.get("/metrics")
def get_metrics():
    """
    Get system resource metrics
    
    Returns:
        - CPU usage %
        - RAM used/total (MB)
        - GPU VRAM used/total (MB) if available
        - QPS per endpoint
    """
    count_request("metrics")
    
    # CPU & RAM
    cpu_percent = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory()
    
    metrics = {
        "cpu_percent": round(cpu_percent, 2),
        "ram_used_mb": int(mem.used / 1e6),
        "ram_total_mb": int(mem.total / 1e6),
        "ram_percent": round(mem.percent, 2),
    }
    
    # GPU (if available)
    if HAS_GPU:
        try:
            gpu_mem = nvmlDeviceGetMemoryInfo(GPU_HANDLE)
            metrics.update({
                "gpu_vram_used_mb": int(gpu_mem.used / 1e6),
                "gpu_vram_total_mb": int(gpu_mem.total / 1e6),
                "gpu_vram_percent": round(100 * gpu_mem.used / gpu_mem.total, 2)
            })
        except Exception as e:
            metrics["gpu_error"] = str(e)
    else:
        metrics["gpu_available"] = False
    
    # QPS
    metrics["qps"] = {k: v["qps"] for k, v in qps_counter.items()}
    
    return JSONResponse(content=metrics)


@app.get("/ping")
def ping():
    """Health check"""
    count_request("ping")
    return {"status": "ok", "timestamp": time.time()}


if __name__ == "__main__":
    import uvicorn
    print("\n📈 Starting Monitor API on http://127.0.0.1:8020")
    print("📊 Metrics at http://127.0.0.1:8020/metrics")
    uvicorn.run(app, host="127.0.0.1", port=8020)
