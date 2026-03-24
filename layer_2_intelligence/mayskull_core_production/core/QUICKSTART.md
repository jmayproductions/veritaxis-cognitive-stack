# 🚀 mayskull.core - Quick Start Guide

## Installation

```bash
# Clone the repository
git clone https://github.com/your-org/s-tier-llm-core.git
cd s-tier-llm-core/mayskull.core

# Install with all features
pip install -e .[all]

# Or install minimal (core only)
pip install -e .
```

## Configuration

```bash
# Copy environment template
cp .env.template .env

# Edit .env and add your API keys
nano .env  # or use your preferred editor
```

**Required variables:**
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` (at least one)
- `POSTGRES_PASSWORD`
- `REDIS_PASSWORD`
- `JWT_SECRET`

## Local Development

### Option 1: Python Virtual Environment

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -e .[all]

# Start API server
python -m mayskull.core serve --port 8000

# Or run interactive REPL
python -m mayskull.core repl
```

### Option 2: Docker Compose (Recommended)

```bash
# Start all services (API, Redis, PostgreSQL)
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

### Option 3: Just Docker

```bash
# Build image
docker build -t s-tier-llm-core .

# Run container
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=sk-... \
  s-tier-llm-core
```

## Usage Examples

### Basic Chat

```python
import asyncio
from mayskull.core import OpenAIProvider, ChatAgent

async def main():
    provider = OpenAIProvider()
    agent = ChatAgent(provider=provider)
    
    async with agent.lifecycle():
        response = await agent.chat("Hello! What can you do?")
        print(response)

asyncio.run(main())
```

### Task Agent with Tools

```python
from mayskull.core import TaskAgent, OpenAIProvider, WebFetchTool

async def main():
    provider = OpenAIProvider()
    agent = TaskAgent(
        provider=provider,
        tools=[WebFetchTool()]
    )
    
    async with agent.lifecycle():
        result = await agent.execute_task(
            "Fetch content from python.org"
        )
        print(result)
```

### RAG Pipeline

```python
from mayskull.core import RAGPipeline, OpenAIProvider

async def main():
    provider = OpenAIProvider()
    rag = RAGPipeline(provider=provider)
    
    async with rag.lifecycle():
        # Index document
        await rag.index_document(
            content="Python is a programming language...",
            metadata={"source": "wiki"}
        )
        
        # Query
        result = await rag.query("What is Python?")
        print(result.answer)
```

## CLI Commands

```bash
# Start API server
python -m mayskull.core serve --port 8000

# Check health
python -m mayskull.core health

# Interactive REPL
python -m mayskull.core repl --provider openai

# Show version
python -m mayskull.core version --verbose

# Create new project
python -m mayskull.core init my_project --template full

# Run tests
python -m mayskull.core test --coverage
```

## API Endpoints

Once the server is running at http://localhost:8000:

### Health Check
```bash
curl http://localhost:8000/health
```

### Chat Completion
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [
      {"role": "user", "content": "Hello!"}
    ]
  }'
```

### Streaming
```bash
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-4",
    "messages": [{"role": "user", "content": "Count to 10"}],
    "stream": true
  }'
```

## Kubernetes Deployment

```bash
# Create namespace and secrets
kubectl create namespace s-tier-llm
kubectl create secret generic stier-secrets \
  --from-literal=openai-api-key=sk-... \
  --from-literal=postgres-password=... \
  --from-literal=redis-password=... \
  -n s-tier-llm

# Deploy
kubectl apply -f k8s/

# Check status
kubectl get pods -n s-tier-llm

# Port forward
kubectl port-forward svc/stier-api-service 8000:8000 -n s-tier-llm
```

See [k8s/README.md](k8s/README.md) for comprehensive Kubernetes deployment guide.

## Troubleshooting

### Import Errors

```bash
# Ensure all dependencies are installed
pip install -e .[all]

# Check Python version (requires 3.10+)
python --version
```

### API Server Won't Start

```bash
# Check logs
docker-compose logs api

# Verify environment variables
cat .env

# Check port availability
netstat -an | grep 8000
```

### Database Connection Issues

```bash
# Check Redis
redis-cli ping

# Check PostgreSQL
psql -h localhost -U stier -d stier_llm
```

## Next Steps

- 📖 Read the [full documentation](README.md)
- 🔧 Explore [configuration options](core_config.yaml)
- 🎯 Check out [example scripts](../examples/)
- 🛡️ Review [security best practices](security/README.md)
- 📊 Set up [monitoring and observability](observability/README.md)

## Support

- **GitHub Issues**: https://github.com/your-org/s-tier-llm-core/issues
- **Documentation**: https://s-tier-llm-core.readthedocs.io
- **Discord**: https://discord.gg/s-tier-llm

## License

MIT License - see [LICENSE](LICENSE) file for details.
