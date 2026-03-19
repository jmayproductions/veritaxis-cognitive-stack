# GEOPOL Setup & Deployment Guide

## Prerequisites

### System Requirements
- **OS**: Windows 10/11, Linux, macOS
- **Python**: 3.10 or higher
- **RAM**: 8GB minimum, 16GB recommended
- **Storage**: 5GB for dependencies and data
- **Network**: Internet connection for API access

### Required Knowledge
- Python programming basics
- Command line interface usage
- Understanding of geopolitical concepts
- (Optional) Blockchain/Web3 basics
- (Optional) API integration experience

## Installation Steps

### 1. Navigate to GEOPOL Directory
```bash
cd "s:\\Stack Template\\Modules\\GEOPOL"
```

### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\\Scripts\\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Core Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify Installation
```bash
python -c "import GEOPOL; print(GEOPOL.__version__)"
```

Expected output: `1.0.0`

## Configuration

### 1. Create Configuration File

Create `config.py` in the GEOPOL root directory:

```python
# GEOPOL Configuration
# ====================

# Blockchain & Web3
CHAINALYSIS_API_KEY = "your_key_here"
THE_GRAPH_API_KEY = "your_key_here"
COVALENT_API_KEY = "your_key_here"
PYTH_NETWORK_ENDPOINT = "https://pyth.network/api"
CHAINLINK_NODE_URL = "your_chainlink_node"

# Social Media APIs
TWITTER_API_KEY = "your_key_here"
TWITTER_API_SECRET = "your_secret_here"
TWITTER_BEARER_TOKEN = "your_token_here"
META_ACCESS_TOKEN = "your_token_here"
WEIBO_API_KEY = "your_key_here"

# Financial Data
BLOOMBERG_API_KEY = "your_key_here"
REFINITIV_API_KEY = "your_key_here"
OPENFEC_API_KEY = "your_key_here"

# Forensic & Verification
DEEPWARE_API_KEY = "your_key_here"
BOTOMETER_API_KEY = "your_key_here"

# Oracle Configuration
ENABLE_REAL_TIME_ORACLES = True
ORACLE_UPDATE_FREQUENCY = 60  # seconds

# Analysis Configuration
DEFAULT_CONFIDENCE_THRESHOLD = 0.70
ENABLE_CACHING = True
CACHE_TTL = 3600  # seconds
MAX_CONCURRENT_ANALYSES = 5

# Export Configuration
DEFAULT_EXPORT_FORMAT = "json"
ENABLE_VISUALIZATIONS = True
OUTPUT_DIRECTORY = "./output"
```

### 2. Environment Variables (Alternative)

Create `.env` file:
```bash
CHAINALYSIS_API_KEY=your_key
TWITTER_API_KEY=your_key
BLOOMBERG_API_KEY=your_key
# ... etc
```

Load in Python:
```python
from dotenv import load_dotenv
load_dotenv()
```

## Basic Usage

### 1. Test Installation with Demo

```bash
python -m GEOPOL demo
```

This runs an interactive demonstration of all features.

### 2. Analyze a Country

```bash
python -m GEOPOL analyze "United States" --type country --all-dimensions
```

### 3. Generate Report

```bash
python -m GEOPOL report "China" --format nfo --output china_report.txt
```

### 4. Python API Usage

```python
from GEOPOL import GeopoliticalEngine, EntityType

# Initialize
engine = GeopoliticalEngine()

# Analyze
result = engine.analyze_entity(
    name="Russia",
    entity_type=EntityType.COUNTRY,
    include_blockchain=True,
    include_social_media=True,
    include_financial=True
)

# Display
print(result.get_summary())

# Export
result.save("russia_analysis.json")
```

## Advanced Configuration

### Custom Analyzer Configuration

```python
from GEOPOL import GeopoliticalEngine

config = {
    'cultural': {
        'enable_hofstede': True,
        'enable_world_values_survey': True,
        'language_models': ['mBERT', 'XLM-R']
    },
    'financial': {
        'enable_illicit_flow_detection': True,
        'enable_sanctions_check': True,
        'enable_crypto_tracking': True,
        'minimum_flow_threshold': 10000  # USD
    },
    'social_media': {
        'platforms': ['twitter', 'meta', 'weibo', 'telegram'],
        'enable_bot_detection': True,
        'bot_detection_threshold': 0.70,
        'enable_real_time_monitoring': True,
        'monitoring_keywords': ['crisis', 'conflict', 'protest']
    },
    'blockchain': {
        'networks': ['ethereum', 'polygon', 'algorand', 'binance_smart_chain'],
        'enable_zkp': True,
        'enable_defi_tracking': True,
        'oracle_providers': ['chainlink', 'pyth', 'band']
    },
    'forensic': {
        'enable_deepfake_detection': True,
        'enable_zkp_verification': True,
        'enable_attribution_analysis': True,
        'minimum_authenticity_score': 0.75
    }
}

engine = GeopoliticalEngine(config)
```

### Batch Processing Setup

```python
from GEOPOL import AnalysisPipeline, EntityType
from pathlib import Path

# Create pipeline
pipeline = AnalysisPipeline()

# Load entities from file
with open('entities.txt') as f:
    for line in f:
        name = line.strip()
        if name:
            pipeline.add_entity(name, EntityType.COUNTRY)

# Export results
output_dir = Path("batch_results")
pipeline.export_results(output_dir)

# Generate summary
summary = pipeline.get_summary_report()
print(summary)
```

## Integration Guide

### 1. REST API Integration (Planned)

```python
# Future feature
from GEOPOL.api import GEOPOLServer

server = GEOPOLServer(port=8080)
server.start()
```

Access via HTTP:
```bash
curl -X POST http://localhost:8080/analyze \
  -H "Content-Type: application/json" \
  -d '{"entity_name": "France", "entity_type": "country"}'
```

### 2. Database Integration

```python
# Example: PostgreSQL integration
import psycopg2
from GEOPOL import GeopoliticalEngine

engine = GeopoliticalEngine()

# Analyze
result = engine.analyze_entity("Germany", EntityType.COUNTRY)

# Store in database
conn = psycopg2.connect("dbname=geopol user=postgres")
cur = conn.cursor()

cur.execute("""
    INSERT INTO analyses (entity_name, analysis_data, timestamp)
    VALUES (%s, %s, %s)
""", (result.entity_name, result.to_json(), result.analysis_timestamp))

conn.commit()
```

### 3. Scheduled Analysis

```python
# Example: APScheduler integration
from apscheduler.schedulers.blocking import BlockingScheduler
from GEOPOL import GeopoliticalEngine, EntityType

def analyze_entity(name):
    engine = GeopoliticalEngine()
    result = engine.analyze_entity(name, EntityType.COUNTRY)
    result.save(f"{name}_analysis.json")
    print(f"Analysis complete: {name}")

scheduler = BlockingScheduler()

# Schedule daily analysis
scheduler.add_job(
    analyze_entity,
    'cron',
    hour=0,
    minute=0,
    args=['China']
)

scheduler.start()
```

## Troubleshooting

### Issue: Import Errors

**Problem**: `ModuleNotFoundError: No module named 'GEOPOL'`

**Solution**:
```bash
# Ensure you're in the correct directory
cd "s:\\Stack Template\\Modules"

# Or add to PYTHONPATH
set PYTHONPATH=%PYTHONPATH%;s:\\Stack Template\\Modules
```

### Issue: API Authentication Failures

**Problem**: `APIConnectionError: Unauthorized`

**Solution**:
- Verify API keys in config.py
- Check API rate limits
- Ensure API subscriptions are active

### Issue: Slow Analysis Performance

**Problem**: Analysis takes >60 seconds

**Solution**:
```python
# Enable caching
engine = GeopoliticalEngine({'enable_caching': True})

# Reduce dimensions
result = engine.analyze_entity(
    name="Brazil",
    entity_type=EntityType.COUNTRY,
    dimensions=['political_system', 'economic_strategy']  # Only 2 dimensions
)

# Use selective analysis
result = engine.analyze_entity(
    name="India",
    entity_type=EntityType.COUNTRY,
    include_blockchain=False,  # Skip blockchain analysis
    include_social_media=False  # Skip social media analysis
)
```

### Issue: Memory Usage

**Problem**: High memory consumption

**Solution**:
```python
# Process in batches
pipeline = AnalysisPipeline()

batch_size = 10
entities = [...]  # Large list

for i in range(0, len(entities), batch_size):
    batch = entities[i:i+batch_size]
    pipeline.add_entities(batch)
    pipeline.export_results(Path(f"batch_{i}"))
    pipeline.results.clear()  # Clear memory
```

## Testing

### Run Unit Tests
```bash
pytest tests/unit/ -v
```

### Run Integration Tests
```bash
pytest tests/integration/ -v --slow
```

### Run Full Test Suite
```bash
pytest tests/ -v --cov=GEOPOL --cov-report=html
```

### Manual Testing Checklist
- [ ] Entity creation works
- [ ] Fingerprinting generates unique hashes
- [ ] Analysis completes without errors
- [ ] Export generates valid JSON
- [ ] Comparison works with multiple entities
- [ ] Pipeline processes batch correctly
- [ ] Cache improves performance
- [ ] API integrations connect (if configured)

## Production Deployment

### 1. Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY GEOPOL/ ./GEOPOL/
COPY config.py .

CMD ["python", "-m", "GEOPOL", "demo"]
```

Build and run:
```bash
docker build -t geopol:latest .
docker run -p 8080:8080 geopol:latest
```

### 2. Kubernetes Deployment

Create `deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: geopol
spec:
  replicas: 3
  selector:
    matchLabels:
      app: geopol
  template:
    metadata:
      labels:
        app: geopol
    spec:
      containers:
      - name: geopol
        image: geopol:latest
        ports:
        - containerPort: 8080
        env:
        - name: CHAINALYSIS_API_KEY
          valueFrom:
            secretKeyRef:
              name: geopol-secrets
              key: chainalysis-key
```

Deploy:
```bash
kubectl apply -f deployment.yaml
```

### 3. AWS Lambda Deployment (Serverless)

Create `lambda_handler.py`:
```python
import json
from GEOPOL import GeopoliticalEngine, EntityType

def lambda_handler(event, context):
    engine = GeopoliticalEngine()
    
    entity_name = event.get('entity_name')
    entity_type = EntityType(event.get('entity_type', 'country'))
    
    result = engine.analyze_entity(entity_name, entity_type)
    
    return {
        'statusCode': 200,
        'body': result.to_json()
    }
```

## Performance Optimization

### 1. Enable Caching

```python
from functools import lru_cache

@lru_cache(maxsize=100)
def analyze_cached(entity_name, entity_type):
    engine = GeopoliticalEngine()
    return engine.analyze_entity(entity_name, entity_type)
```

### 2. Parallel Processing

```python
from concurrent.futures import ThreadPoolExecutor
from GEOPOL import GeopoliticalEngine, EntityType

def analyze_parallel(entities):
    engine = GeopoliticalEngine()
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [
            executor.submit(engine.analyze_entity, name, etype)
            for name, etype in entities
        ]
        
        results = [future.result() for future in futures]
    
    return results
```

### 3. Database Optimization

```python
# Use connection pooling
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'postgresql://user:pass@localhost/geopol',
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

## Monitoring & Logging

### Setup Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('geopol.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('GEOPOL')
```

### Application Metrics

```python
from prometheus_client import Counter, Histogram, start_http_server

# Define metrics
analysis_counter = Counter('geopol_analyses_total', 'Total analyses')
analysis_duration = Histogram('geopol_analysis_duration_seconds', 'Analysis duration')

# Start metrics server
start_http_server(9090)

# Use in code
with analysis_duration.time():
    result = engine.analyze_entity(name, entity_type)
    analysis_counter.inc()
```

## Security Best Practices

1. **Never commit API keys**: Use environment variables or secret managers
2. **Encrypt sensitive data**: Use encryption at rest and in transit
3. **Validate inputs**: Sanitize all user inputs
4. **Rate limiting**: Implement rate limiting for API calls
5. **Access control**: Use RBAC for multi-user deployments
6. **Audit logging**: Log all analysis requests and results
7. **Regular updates**: Keep dependencies up to date

## Maintenance

### Regular Tasks
- [ ] Update API keys before expiration
- [ ] Review and update data source endpoints
- [ ] Refresh cached data periodically
- [ ] Monitor API rate limits
- [ ] Review analysis accuracy metrics
- [ ] Update dependency versions
- [ ] Backup analysis results
- [ ] Review and clean logs

### Monthly Tasks
- [ ] Review system performance metrics
- [ ] Analyze error patterns
- [ ] Update analyzer logic with new insights
- [ ] Refresh external data sources
- [ ] Review security vulnerabilities

### Quarterly Tasks
- [ ] Major dependency updates
- [ ] System architecture review
- [ ] Performance benchmarking
- [ ] Cost analysis (API usage)
- [ ] User feedback integration

## Support & Resources

- **Documentation**: See README.md and ARCHITECTURE.md
- **Examples**: Check examples/demo.py and examples/quickstart.py
- **Issues**: Review error logs in geopol.log
- **Updates**: Check for system updates regularly

## Next Steps

1. Complete the setup following this guide
2. Run the interactive demo: `python -m GEOPOL demo`
3. Analyze your first entity
4. Customize analyzers for your needs
5. Integrate with your data infrastructure
6. Deploy to production environment

---

**Setup Guide Version**: 1.0.0  
**Last Updated**: 2025-01-21  
**System Version**: GEOPOL 1.0.0
