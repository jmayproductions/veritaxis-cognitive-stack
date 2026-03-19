FROM python:3.10-slim

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy Metadata
COPY pyproject.toml README.md ./

# Install dependencies (only) first for caching
RUN pip install --no-cache-dir .[dev]

# Copy Codebase
COPY mayskull ./mayskull
COPY config ./config
COPY scripts ./scripts

# Install package in editable mode
RUN pip install -e .

# Default Command
CMD ["mayskull", "info"]
