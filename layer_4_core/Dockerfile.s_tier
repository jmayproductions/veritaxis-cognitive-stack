# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Production Dockerfile
# ═══════════════════════════════════════════════════════════════════════════════
# Multi-stage build for optimized production image
# ═══════════════════════════════════════════════════════════════════════════════

# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 1: Builder
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim as builder

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy dependency files
WORKDIR /build
# Copy requirements and source code
COPY pyproject.toml MANIFEST.in README.md py.typed ./
# Copy all Python modules
COPY *.py ./
COPY core/ ./core/
COPY providers/ ./providers/
COPY agents/ ./agents/
COPY memory/ ./memory/
COPY tools/ ./tools/
COPY orchestration/ ./orchestration/
COPY rag/ ./rag/
COPY security/ ./security/
COPY observability/ ./observability/
COPY api/ ./api/
COPY plugins/ ./plugins/
COPY interfaces/ ./interfaces/
COPY adapters/ ./adapters/
COPY utils/ ./utils/
COPY confidence/ ./confidence/
COPY hardening/ ./hardening/
COPY governance/ ./governance/
COPY reliability/ ./reliability/
COPY safety/ ./safety/
COPY metrics/ ./metrics/
COPY profiling/ ./profiling/
COPY registries/ ./registries/
COPY enterprise/ ./enterprise/
COPY langchain_compat/ ./langchain_compat/

# Install dependencies
RUN pip install --upgrade pip setuptools wheel && \
    pip install -e .

# ═══════════════════════════════════════════════════════════════════════════════
# STAGE 2: Runtime
# ═══════════════════════════════════════════════════════════════════════════════
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/opt/venv/bin:$PATH" \
    S_TIER_ENV=production

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 -s /bin/bash stier && \
    mkdir -p /app /data /logs && \
    chown -R stier:stier /app /data /logs

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Copy application code
WORKDIR /app
COPY --chown=stier:stier pyproject.toml README.md py.typed ./
COPY --chown=stier:stier *.py ./
COPY --chown=stier:stier core/ ./core/
COPY --chown=stier:stier providers/ ./providers/
COPY --chown=stier:stier agents/ ./agents/
COPY --chown=stier:stier memory/ ./memory/
COPY --chown=stier:stier tools/ ./tools/
COPY --chown=stier:stier orchestration/ ./orchestration/
COPY --chown=stier:stier rag/ ./rag/
COPY --chown=stier:stier security/ ./security/
COPY --chown=stier:stier observability/ ./observability/
COPY --chown=stier:stier api/ ./api/
COPY --chown=stier:stier plugins/ ./plugins/
COPY --chown=stier:stier interfaces/ ./interfaces/
COPY --chown=stier:stier adapters/ ./adapters/
COPY --chown=stier:stier utils/ ./utils/
COPY --chown=stier:stier confidence/ ./confidence/
COPY --chown=stier:stier hardening/ ./hardening/
COPY --chown=stier:stier governance/ ./governance/
COPY --chown=stier:stier reliability/ ./reliability/
COPY --chown=stier:stier safety/ ./safety/
COPY --chown=stier:stier metrics/ ./metrics/
COPY --chown=stier:stier profiling/ ./profiling/
COPY --chown=stier:stier registries/ ./registries/
COPY --chown=stier:stier enterprise/ ./enterprise/
COPY --chown=stier:stier langchain_compat/ ./langchain_compat/

# Switch to non-root user
USER stier

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import S_TIER_LLM_CORE; print('healthy')" || exit 1

# Expose default API port
EXPOSE 8000

# Default command: Start API server
CMD ["python", "-m", "S_TIER_LLM_CORE.api.server"]

# Alternative commands (override CMD):
# - CLI: CMD ["python", "-m", "S_TIER_LLM_CORE"]
# - Shell: CMD ["/bin/bash"]
# - Custom script: CMD ["python", "your_script.py"]
