# 🚀 mayskull.core v1.1.0 - Deployment & Installation Guide

**Date:** 2026-01-27  
**Status:** Production Ready  
**Target Audience:** DevOps, Platform Engineers, System Administrators

---

## Table of Contents

1. [Quick Start (5 minutes)](#quick-start)
2. [System Requirements](#system-requirements)
3. [Installation Options](#installation-options)
4. [Configuration](#configuration)
5. [Health Checks & Diagnostics](#health-checks)
6. [Deployment Paths](#deployment-paths)
7. [Troubleshooting](#troubleshooting)
8. [Production Checklist](#production-checklist)

---

## Quick Start

### Option 1: Local Development (Fastest)

```bash
# 1. Prerequisites (Python 3.10+)
python --version  # Must be 3.10+

# 2. Clone/Extract Framework
cd mayskull.core

# 3. Create Virtual Environment
python -m venv .venv

# 4. Activate (choose based on OS)
# Linux/macOS:
source .venv/bin/activate

# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

# Windows (CMD):
.\.venv\Scripts\activate.bat

# 5. Install Core
pip install -e .

# 6. Verify Installation
python -m mayskull.core health

# 7. Start API Server
export OPENAI_API_KEY=sk-your-key-here  # macOS/Linux
# OR
$env:OPENAI_API_KEY="sk-your-key-here"  # PowerShell

python -m mayskull.core serve --port 8000
```

### Option 2: Docker (10 seconds)

```bash
# 1. Build
docker build -t s-tier-llm-core:latest .

# 2. Run
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=sk-your-key-here \
  s-tier-llm-core:latest

# 3. Test
curl http://localhost:8000/health
```

---

## System Requirements

### Minimum

- **Python:** 3.10, 3.11, 3.12, or 3.13
- **RAM:** 1 GB
- **Disk:** 500 MB
- **OS:** Windows 10+, macOS 12.0+, Ubuntu 20.04+

### Recommended (Production)

- **Python:** 3.11 or 3.12 (most stable)
- **RAM:** 4+ GB
- **Disk:** 10+ GB (for logs, cache, database)
- **CPU:** 2+ cores
- **Network:** 10+ Mbps
- **Docker:** 20.10+ (for containerization)
- **Kubernetes:** 1.20+ (for orchestration)

### Unsupported

- ❌ Python 3.9 or earlier
- ❌ Python 3.14+ (not yet tested)
- ❌ 32-bit Python
- ❌ Windows 7 or earlier
- ❌ macOS 11 or earlier

---

## Installation Options

### 1. Pip Install (Development)

```bash
pip install -e .
```

**Pros:** Simple, fast, editable  
**Cons:** Requires Python 3.10+ locally  
**Use For:** Local development, testing

### 2. Requirements Files (Reproducible)

```bash
# Install production dependencies
pip install -r requirements.txt

# Install with development tools
pip install -r requirements-dev.txt

# Install specific provider
pip install -r requirements-providers.txt
```

**Pros:** Reproducible, pinned versions, flexible  
**Cons:** Manual management  
**Use For:** Production, CI/CD pipelines

### 3. Optional Extras (Feature Selection)

```bash
# Just OpenAI provider
pip install -e ".[openai]"

# Just Anthropic provider
pip install -e ".[anthropic]"

# All providers
pip install -e ".[providers]"

# Full installation (everything)
pip install -e ".[all]"
```

**Pros:** Install only what you need  
**Cons:** Must know which extras you want  
**Use For:** Specific use cases

### 4. Docker (Containerized)

```bash
# Build image
docker build -t s-tier-llm-core:1.1.0 .

# Run container
docker run -p 8000:8000 \
  -v $PWD/config:/app/config \
  -v $PWD/data:/app/data \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  s-tier-llm-core:1.1.0
```

**Pros:** Platform-independent, consistent, secure  
**Cons:** Requires Docker  
**Use For:** Production, cloud deployment

### 5. Docker Compose (Full Stack)

```bash
# Start entire stack (API + Redis + PostgreSQL)
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop
docker-compose down
```

**Pros:** One-command full stack, handles dependencies  
**Cons:** Requires Docker Compose  
**Use For:** Local dev, staging, production

### 6. Kubernetes (Cloud Production)

```bash
# Deploy to K8s cluster
kubectl apply -f k8s/

# Monitor
kubectl -n s-tier-llm-core get pods

# Scale
kubectl -n s-tier-llm-core scale deployment s-tier-api --replicas=5
```

**Pros:** Auto-scaling, self-healing, enterprise-grade  
**Cons:** Requires K8s cluster  
**Use For:** Cloud production, multi-region

---

## Configuration

### Environment Variables

**Critical:**
```bash
OPENAI_API_KEY=sk-...      # Only truly required variable
```

**Common:**
```bash
# API Server
API_HOST=0.0.0.0           # Listen on all interfaces
API_PORT=8000              # HTTP port
API_WORKERS=4              # Worker processes

# Environment Mode
S_TIER_ENV=development     # or: production, test

# Database
DATABASE_URL=postgresql://user:pass@localhost/s-tier-db
# Or use SQLite (default):
DATABASE_URL=sqlite:///./data/s-tier.db

# Caching
REDIS_URL=redis://localhost:6379/0

# Logging
LOG_LEVEL=INFO             # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

**Optional:**
```bash
# Anthropic (if using)
ANTHROPIC_API_KEY=sk-ant-...

# Security
JWT_SECRET=your-secret-key
DEBUG=false

# Observability
PROMETHEUS_PORT=9090
OTEL_ENABLED=true
```

### Configuration Files

**Option 1: .env File**
```bash
cp .env.template .env
# Edit .env with your values
```

**Option 2: Docker Environment**
```bash
docker run -e OPENAI_API_KEY=sk-... s-tier-llm-core
```

**Option 3: Kubernetes Secrets**
```bash
kubectl create secret generic s-tier-secrets \
  --from-literal=OPENAI_API_KEY=sk-...
```

**Option 4: Environment Variables**
```bash
export OPENAI_API_KEY=sk-...
export API_PORT=8000
python -m mayskull.core serve
```

---

## Health Checks & Diagnostics

### Health Check Endpoint

```bash
# If API is running:
curl http://localhost:8000/health

# Response:
{
  "status": "healthy",
  "version": "1.1.0",
  "python": "3.11.0",
  "platform": "Linux",
  "environment": "development"
}
```

### CLI Health Command

```bash
python -m mayskull.core health

# Output:
# ══════════════════════════════════════════════════════════════
# mayskull.core v1.1.0 - System Health Check
# ══════════════════════════════════════════════════════════════
# 
# Platform:          Linux
# Python:            CPython 3.11.0
# Environment Mode:  development
# 
# System Checks:
# ──────────────────────────────────────────────────────────────
# ✅ Python Version       Python 3.11.0
# ✅ Dependencies         All required dependencies installed
# ✅ Disk Space           45GB available
# ✅ File Permissions     Can read/write current directory
# ⚠️  Environment Variables OPENAI_API_KEY not configured
# 
# ══════════════════════════════════════════════════════════════
# ✅ Status: READY TO SERVE (with warnings)
# ══════════════════════════════════════════════════════════════
```

### Full Diagnostic Report

```bash
python -m mayskull.core diagnose --verbose

# Runs comprehensive checks:
# - Python version & compatibility
# - All required dependencies
# - Disk space & permissions
# - Environment configuration
# - Network connectivity (if applicable)
# - Database connections (if configured)
```

---

## Deployment Paths

### Path 1: Local Development

**Timeline:** 5 minutes  
**Complexity:** Low  
**Use Case:** Development, testing, prototyping

```bash
1. pip install -e .
2. python -m mayskull.core health
3. export OPENAI_API_KEY=...
4. python -m mayskull.core serve
```

### Path 2: Docker Container

**Timeline:** 10 minutes  
**Complexity:** Low  
**Use Case:** Individual deployment, testing

```bash
1. docker build -t s-tier-llm-core .
2. docker run -p 8000:8000 -e OPENAI_API_KEY=... s-tier-llm-core
```

### Path 3: Docker Compose Stack

**Timeline:** 15 minutes  
**Complexity:** Medium  
**Use Case:** Full stack with databases, caching

```bash
1. docker-compose up -d
2. curl http://localhost:8000/health
3. docker-compose logs -f
```

### Path 4: Kubernetes Cluster

**Timeline:** 30 minutes  
**Complexity:** High  
**Use Case:** Production, multi-region, auto-scaling

```bash
1. kubectl apply -f k8s/namespace.yaml
2. kubectl apply -f k8s/configmap.yaml
3. kubectl apply -f k8s/
4. kubectl -n s-tier-llm-core get pods
```

---

## Troubleshooting

### Problem: Python Version Error

```
RuntimeError: Python 3.10+ required, got 3.9.0
```

**Solution:**
```bash
# Install Python 3.11 or 3.12
# macOS:
brew install python@3.11

# Ubuntu:
sudo apt-get install python3.11

# Windows:
# Download from python.org or use windows package manager
```

### Problem: Missing OPENAI_API_KEY

```
⚠️  Environment Variables OPENAI_API_KEY not configured
```

**Solution:**
```bash
export OPENAI_API_KEY=sk-your-key-here
# Or create .env file:
echo "OPENAI_API_KEY=sk-..." > .env
```

### Problem: Port Already in Use

```
OSError: [Errno 48] Address already in use
```

**Solution:**
```bash
# Use different port:
python -m mayskull.core serve --port 8001

# Or kill existing process:
lsof -i :8000  # Find process
kill -9 <PID>  # Kill it
```

### Problem: Permission Denied

```
PermissionError: [Errno 13] Permission denied
```

**Solution:**
```bash
# Fix directory permissions:
chmod -R u+rwx .

# Or use sudo (not recommended):
sudo python -m mayskull.core serve
```

### Problem: Docker Build Fails

**Solution:**
```bash
# Check Docker daemon:
docker ps

# Clean build (no cache):
docker build --no-cache -t s-tier-llm-core .

# Check logs:
docker build --progress=plain -t s-tier-llm-core .
```

### Problem: K8s Deployment Fails

**Solution:**
```bash
# Check pod status:
kubectl -n s-tier-llm-core describe pod <pod-name>

# View logs:
kubectl -n s-tier-llm-core logs <pod-name>

# Check events:
kubectl -n s-tier-llm-core get events
```

### Get Help

```bash
# Check diagnostics
python -m mayskull.core diagnose --verbose

# View logs
tail -f logs/s-tier-llm-core.log

# Check configuration
echo $OPENAI_API_KEY  # Verify env var

# Test connectivity
curl -v http://localhost:8000/health
```

---

## Production Checklist

Before deploying to production, verify:

### Security ✅
- [ ] All API keys secure (not in version control)
- [ ] HTTPS/TLS enabled
- [ ] RBAC configured
- [ ] Input validation enabled
- [ ] Rate limiting configured
- [ ] Audit logging enabled

### Reliability ✅
- [ ] Health checks configured
- [ ] Error handling tested
- [ ] Graceful degradation works
- [ ] Database backups configured
- [ ] Log retention configured
- [ ] Monitoring alerts set up

### Performance ✅
- [ ] Load testing completed
- [ ] Caching optimized
- [ ] Database indexes created
- [ ] Connection pooling configured
- [ ] Resource limits set
- [ ] Auto-scaling configured (if K8s)

### Operations ✅
- [ ] Deployment documented
- [ ] Runbooks created
- [ ] On-call procedures established
- [ ] Backup/restore tested
- [ ] Disaster recovery plan ready
- [ ] Team trained on deployment

### Compliance ✅
- [ ] Security audit completed
- [ ] Data privacy reviewed
- [ ] Compliance requirements met
- [ ] Terms of service reviewed
- [ ] License compliance verified
- [ ] Support plan established

---

## Next Steps

1. **Choose Installation Method**
   - Development? → Local pip install
   - Testing? → Docker
   - Production? → Docker Compose or K8s

2. **Set Configuration**
   - Copy `.env.template` → `.env`
   - Add API keys
   - Configure optional features

3. **Verify Installation**
   - Run `python -m mayskull.core health`
   - Check all systems green
   - Test API endpoint

4. **Deploy**
   - Follow chosen path's steps
   - Monitor logs
   - Verify health checks pass

5. **Monitor**
   - Set up alerts
   - Create dashboards
   - Establish runbooks

---

## Support & Documentation

- **Quick Start:** [QUICKSTART.md](QUICKSTART.md)
- **API Reference:** [api/](api/) documentation
- **Configuration:** [.env.template](.env.template)
- **Kubernetes:** [k8s/README.md](k8s/README.md)
- **Issues:** GitHub issue tracker
- **Community:** Discord/Slack channels

---

**Version:** 1.1.0  
**Last Updated:** 2026-01-27  
**Status:** Production Ready
