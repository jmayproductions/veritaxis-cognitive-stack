# LLM Stack Deployment Guide

Comprehensive guide for deploying the Local LLM Stack in development, staging, and production environments.

## Overview

The LLM Stack provides local-first multimodal AI inference capabilities as part of MaySkull Core. It can be deployed standalone or integrated with the full MaySkull system.

### Architecture

```
┌─────────────────────────────────────────────┐
│         MaySkull Agent/Orchestrator         │
│  (mayskull.agents, mayskull.orchestration)  │
└────────────────────┬────────────────────────┘
                     │
┌────────────────────▼────────────────────────┐
│        Local LLM Stack Integration          │
│    (Python SDK + REST API Access)           │
└────────────────────┬────────────────────────┘
                     │
    ┌────────────────┼────────────────┐
    │                │                │
┌───▼────┐      ┌────▼────┐      ┌──▼──────┐
│ MixBot │      │ Monitor  │      │ Ollama  │
│(8010)  │      │  (8020)  │      │ (11434) │
└────────┘      └──────────┘      └─────────┘
    │                │                │
┌───▼────────────────▼────────────────▼─────┐
│          Model Registry & Cache             │
│  (model_registry.json + agent_memory.json)  │
└──────────────────────────────────────────────┘
```

## Deployment Scenarios

### 1. Development (Local Machine)

**Use Case:** Testing, development, prototyping

**Setup:**

```bash
# Install dependencies
cd scripts/llm_stack
pip install -r requirements.txt

# Optional: GPU support (CUDA 11.8+)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Start all services
jam_mode.bat          # Windows
./jam_mode.sh         # Linux/Mac
```

**Configuration:**

```json
{
  "environment": "development",
  "services": {
    "mixbot": {"port": 8010, "workers": 2},
    "monitor": {"port": 8020, "workers": 1},
    "ollama": {"port": 11434, "offline": true}
  },
  "models": {
    "auto_download": true,
    "cache_dir": "./.data/models",
    "lazy_load": true
  },
  "logging": {
    "level": "DEBUG",
    "file": "logs/development.log"
  }
}
```

**Validation:**

```bash
# Check all services
curl http://localhost:8010/health
curl http://localhost:8020/health

# Test inference
python -c "
from skull_orchestrator import SkullOrchestrator
o = SkullOrchestrator()
print('✓ Development setup complete')
"
```

---

### 2. Staging (Shared Server)

**Use Case:** Integration testing, performance validation, pre-production

**Requirements:**
- 16GB+ RAM
- Multi-core CPU (8+ cores recommended)
- 50GB+ disk space (models)
- Optional: NVIDIA GPU with 8GB+ VRAM

**Setup with Systemd (Linux/Mac):**

Create `/etc/systemd/system/mayskull-mixbot.service`:

```ini
[Unit]
Description=MaySkull MixBot Inference API
After=network.target
Wants=mayskull-ollama.service

[Service]
Type=simple
User=mayskull
WorkingDirectory=/opt/mayskull/scripts/llm_stack
ExecStart=/usr/bin/python -m uvicorn multimodal_mixbot:app --host 0.0.0.0 --port 8010 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Create `/etc/systemd/system/mayskull-monitor.service`:

```ini
[Unit]
Description=MaySkull System Monitor API
After=network.target

[Service]
Type=simple
User=mayskull
WorkingDirectory=/opt/mayskull/scripts/llm_stack
ExecStart=/usr/bin/python monitor_api.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start services:

```bash
sudo systemctl daemon-reload
sudo systemctl enable mayskull-mixbot mayskull-monitor
sudo systemctl start mayskull-mixbot mayskull-monitor

# Check status
sudo systemctl status mayskull-mixbot mayskull-monitor
```

**Network Configuration:**

```bash
# Allow through firewall
sudo ufw allow 8010/tcp  # MixBot
sudo ufw allow 8020/tcp  # Monitor
sudo ufw allow 11434/tcp # Ollama (if local)

# Reverse proxy (nginx example)
upstream mayskull_api {
    server 127.0.0.1:8010;
    keepalive 32;
}

server {
    listen 443 ssl http2;
    server_name api-staging.mayskull.internal;
    
    ssl_certificate /etc/ssl/certs/mayskull.crt;
    ssl_certificate_key /etc/ssl/private/mayskull.key;
    
    location /api/v1/ {
        proxy_pass http://mayskull_api;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

**Scaling for Staging:**

```python
# Environment variables for production-mode
export MAYSKULL_WORKERS=4          # CPU cores
export MAYSKULL_LOG_LEVEL=INFO
export MAYSKULL_MODEL_CACHE_SIZE=50GB
export MAYSKULL_REQUEST_TIMEOUT=60

# Start with Gunicorn for staging
gunicorn multimodal_mixbot:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8010 \
    --timeout 120 \
    --access-logfile logs/access.log \
    --error-logfile logs/error.log
```

---

### 3. Production (Distributed Cluster)

**Use Case:** Multi-region, high-availability, enterprise

**Requirements:**
- Kubernetes cluster (or Docker Swarm)
- Load balancer (HAProxy, AWS ELB, etc.)
- Monitoring stack (Prometheus + Grafana)
- Secrets management (Vault, AWS Secrets Manager)
- Distributed logging (ELK, Datadog, etc.)

**Docker Deployment:**

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy code
COPY scripts/llm_stack /app

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Pre-download models (optional, for faster startup)
# RUN python -c "from transformers import AutoTokenizer, AutoModelForImageToText; ..."

EXPOSE 8010 8020

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8010/health || exit 1

# Run as non-root
RUN useradd -m -u 1000 mayskull && chown -R mayskull:mayskull /app
USER mayskull

CMD ["python", "-m", "uvicorn", "multimodal_mixbot:app", "--host", "0.0.0.0", "--port", "8010"]
```

Build and push:

```bash
docker build -t mayskull/llm-stack:v1.0.0 .
docker push mayskull/llm-stack:v1.0.0
```

**Kubernetes Deployment:**

Create `k8s/mayskull-llm-stack.yaml`:

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: mayskull-llm-config
data:
  model_registry.json: |
    {
      "models": {
        "llava_captioner": {
          "type": "vision",
          "model_path": "llava-hf/llava-1.5-7b-hf",
          "framework": "transformers",
          "device": "auto"
        },
        "audio_genre_lora": {
          "type": "audio",
          "model_path": ".data/models/audio_genre_lora.pt",
          "framework": "transformers",
          "processor_class": "Wav2Vec2Processor"
        }
      }
    }

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mayskull-mixbot
spec:
  replicas: 3
  selector:
    matchLabels:
      app: mayskull-mixbot
  template:
    metadata:
      labels:
        app: mayskull-mixbot
    spec:
      containers:
      - name: mixbot
        image: mayskull/llm-stack:v1.0.0
        ports:
        - containerPort: 8010
        env:
        - name: LOG_LEVEL
          value: "INFO"
        - name: MODEL_CACHE_SIZE
          value: "50GB"
        resources:
          requests:
            memory: "8Gi"
            cpu: "2"
          limits:
            memory: "16Gi"
            cpu: "4"
        livenessProbe:
          httpGet:
            path: /health
            port: 8010
          initialDelaySeconds: 40
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8010
          initialDelaySeconds: 20
          periodSeconds: 5
        volumeMounts:
        - name: config
          mountPath: /app/model_registry.json
          subPath: model_registry.json
        - name: models
          mountPath: /app/.data/models
      volumes:
      - name: config
        configMap:
          name: mayskull-llm-config
      - name: models
        persistentVolumeClaim:
          claimName: mayskull-models-pvc

---
apiVersion: v1
kind: Service
metadata:
  name: mayskull-mixbot
spec:
  selector:
    app: mayskull-mixbot
  ports:
  - port: 80
    targetPort: 8010
    protocol: TCP
  type: LoadBalancer

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: mayskull-monitor
spec:
  replicas: 1
  selector:
    matchLabels:
      app: mayskull-monitor
  template:
    metadata:
      labels:
        app: mayskull-monitor
    spec:
      containers:
      - name: monitor
        image: mayskull/llm-stack:v1.0.0
        command: ["python", "monitor_api.py"]
        ports:
        - containerPort: 8020
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
        livenessProbe:
          httpGet:
            path: /health
            port: 8020
          initialDelaySeconds: 20
          periodSeconds: 10

---
apiVersion: v1
kind: Service
metadata:
  name: mayskull-monitor
spec:
  selector:
    app: mayskull-monitor
  ports:
  - port: 8020
    targetPort: 8020
```

Deploy:

```bash
kubectl apply -f k8s/mayskull-llm-stack.yaml
kubectl rollout status deployment/mayskull-mixbot
```

**Production Configuration:**

```json
{
  "environment": "production",
  "services": {
    "mixbot": {
      "port": 8010,
      "workers": 8,
      "timeout": 120,
      "request_queue_size": 1000,
      "max_concurrent_requests": 100
    },
    "monitor": {
      "port": 8020,
      "workers": 2,
      "metrics_retention": "30d"
    },
    "ollama": {
      "port": 11434,
      "offline": false,
      "enable_clustering": true
    }
  },
  "security": {
    "ssl": true,
    "api_key_required": true,
    "rate_limiting": {
      "enabled": true,
      "requests_per_minute": 1000
    },
    "cors": {
      "allowed_origins": ["https://mayskull.ai"],
      "allowed_methods": ["GET", "POST"]
    }
  },
  "monitoring": {
    "prometheus_metrics": true,
    "log_aggregation": "datadog",
    "apm_enabled": true,
    "apm_service_name": "mayskull-llm-stack"
  },
  "models": {
    "auto_download": false,
    "cache_dir": "/models/cache",
    "lazy_load": false,
    "preload_on_startup": ["llava_captioner", "audio_genre_lora"]
  },
  "logging": {
    "level": "INFO",
    "format": "json",
    "file": "/var/log/mayskull/llm-stack.log",
    "retention_days": 30
  }
}
```

**Monitoring & Observability:**

```bash
# Prometheus scrape config
# /etc/prometheus/prometheus.yml
scrape_configs:
  - job_name: 'mayskull-llm-stack'
    static_configs:
      - targets: ['127.0.0.1:8010', '127.0.0.1:8020']

# View metrics
curl http://localhost:8020/metrics  # Prometheus format
```

---

## Integration with MaySkull Core

### Agent Integration

```python
from mayskull.agents import Agent, AgentConfig
from mayskull.integration import register_tool
from skull_orchestrator import SkullOrchestrator

# Initialize
agent = Agent(AgentConfig(name="multimodal_agent"))
orchestrator = SkullOrchestrator()

# Register LLM stack as tool
register_tool(
    agent,
    name="multimodal_inference",
    func=orchestrator.route,
    description="Perform image captioning, audio classification, or RAG queries"
)

# Use in agent workflows
response = agent.run("Analyze the image and describe what you see")
```

### Memory Integration

LLM stack automatically logs inference results to agent memory:

```python
# View inference history
from mayskull.memory import MemoryStore

memory = MemoryStore.load()
recent_inferences = memory.search("type:llm_stack", limit=10)

for inference in recent_inferences:
    print(f"{inference['task']}: {inference['result']}")
```

### Orchestration Integration

```python
from mayskull.orchestration import Workflow, Task, TaskDependency

# Create workflow using LLM stack
workflow = Workflow(name="image_analysis_pipeline")

# Task 1: Caption image
task1 = Task(
    name="caption_image",
    action="llm_stack:image_caption",
    input={"image": "image.jpg"}
)

# Task 2: Analyze caption with RAG
task2 = Task(
    name="analyze_caption",
    action="llm_stack:text_rag",
    input={"text": "${task1.result}"},
    dependencies=[TaskDependency(task1, "result")]
)

workflow.add_tasks(task1, task2)
results = workflow.execute()
```

---

## Performance Tuning

### Model Loading Strategy

```python
# Lazy loading (fast startup, slower first request)
orchestrator = SkullOrchestrator(lazy_load=True)

# Eager loading (slow startup, fast requests)
orchestrator = SkullOrchestrator(lazy_load=False)

# Pre-load specific models
orchestrator.preload_models(["llava_captioner", "audio_genre_lora"])
```

### Memory Management

```python
# Monitor memory usage
metrics = orchestrator.get_system_metrics()
print(f"Memory: {metrics['memory_percent']}%")
print(f"Models loaded: {metrics['models_loaded']}")

# Clear cache if needed
orchestrator.clear_model_cache()
```

### Concurrency Configuration

```python
# For staging/production
import os

os.environ["MAYSKULL_WORKERS"] = "8"           # CPU cores
os.environ["MAYSKULL_MAX_CONCURRENT"] = "100"  # Max requests
os.environ["MAYSKULL_QUEUE_SIZE"] = "1000"     # Queue depth
```

---

## Troubleshooting

### Out of Memory

```bash
# Check usage
nvidia-smi                    # GPU memory
free -h                       # System RAM

# Reduce model size
# Edit model_registry.json to use quantized versions
# Or run on smaller models (e.g., Phi instead of LLaMA)
```

### Port Conflicts

```bash
# Check what's using the ports
lsof -i :8010               # macOS/Linux
netstat -ano | findstr :8010 # Windows

# Use different ports
export MIXBOT_PORT=8011
export MONITOR_PORT=8021
```

### Model Download Failures

```bash
# Pre-download models
python -c "
from transformers import AutoTokenizer, AutoModelForImageToText
AutoTokenizer.from_pretrained('llava-hf/llava-1.5-7b-hf')
AutoModelForImageToText.from_pretrained('llava-hf/llava-1.5-7b-hf')
"

# Or use offline mode
orchestrator = SkullOrchestrator(offline=True)
```

---

## Next Steps

- [Installation Guide](../docs/getting-started/installation.md) - Detailed setup
- [API Documentation](../docs/INDEX.md) - All endpoints
- [Monitoring Guide](../docs/deployment/) - Observability setup
- [MaySkull Core Docs](../README.md) - Full system integration

