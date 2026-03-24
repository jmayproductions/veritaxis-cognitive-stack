# AST Installation Guide

## Quick Start

### For Users

```bash
# Install from PyPI (when available)
pip install assumption-to-system-translator

# Set your API key
export ANTHROPIC_API_KEY="sk-ant-..."

# Initialize a project
ast init ./my-system

# Run the full pipeline
ast run ./my-system \
  --idea "Your product idea" \
  --system-name "My System" \
  --version "1.0.0" \
  --purpose "System purpose" \
  --owner "Your Team"
```

### For Developers

```bash
# Clone the repository
git clone https://github.com/your-org/assumption-to-system-translator.git
cd assumption-to-system-translator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e ".[dev]"

# Set up environment
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# Run tests
make test

# Run example
make run-example
```

## Prerequisites

- **Python 3.8+** (tested on 3.8, 3.9, 3.10, 3.11, 3.12)
- **Anthropic API Key** (get from https://console.anthropic.com/account/keys)
- **Git** (for cloning repository)
- **Virtual environment** (recommended)

## Installation Methods

### 1. From PyPI (Recommended for Users)

```bash
pip install assumption-to-system-translator
```

Update:
```bash
pip install --upgrade assumption-to-system-translator
```

### 2. From Source (Development)

```bash
git clone https://github.com/your-org/assumption-to-system-translator.git
cd assumption-to-system-translator

pip install -e .
```

With development tools:
```bash
pip install -e ".[dev]"
```

### 3. From Local Directory

```bash
cd /path/to/assumption-to-system-translator
pip install -e .
```

## Configuration

### 1. Set API Key

Required for running any AST pipelines.

**Option A: Environment Variable (Recommended)**
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

**Option B: .env File**
```bash
cp .env.example .env
# Edit .env and add ANTHROPIC_API_KEY=sk-ant-...
```

**Option C: .ast.config.json**
```json
{
  "api_key": "sk-ant-...",
  "log_level": "INFO",
  "mode": "batch"
}
```

### 2. Verify Installation

```bash
# Check version
python -m assumption_to_system_translator --version

# Show help
ast --help

# Run simple test
ast init ./test-project --api-key $ANTHROPIC_API_KEY
ast status ./test-project
```

## Common Installation Issues

### Issue: "command not found: ast"

**Solution**: The package isn't in your PATH. Either:
1. Install with `pip install -e .` (development mode)
2. Use `python -m assumption_to_system_translator <command>`
3. Ensure your Python bin directory is in PATH

### Issue: "ModuleNotFoundError: No module named 'anthropic'"

**Solution**: Install dependencies:
```bash
pip install -r requirements.txt
# or
pip install assumption-to-system-translator
```

### Issue: "ANTHROPIC_API_KEY not set"

**Solution**: Set your API key (see Configuration section above)

### Issue: "Permission denied" on Linux/Mac

**Solution**: Run with proper permissions:
```bash
# For user installation
pip install --user assumption-to-system-translator

# Or use virtualenv (recommended)
python -m venv venv
source venv/bin/activate
pip install assumption-to-system-translator
```

### Issue: "Python version not supported"

**Solution**: Upgrade Python to 3.8+:
```bash
python --version
# Upgrade if needed using your system's package manager
```

## Virtual Environment (Recommended)

### Using venv

```bash
# Create
python -m venv venv

# Activate
source venv/bin/activate              # Linux/Mac
# or
venv\Scripts\activate                 # Windows

# Deactivate
deactivate
```

### Using virtualenv

```bash
pip install virtualenv
virtualenv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
```

### Using conda

```bash
conda create --name ast-env python=3.10
conda activate ast-env
pip install assumption-to-system-translator
```

## Docker Installation

### Using Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install AST
RUN pip install assumption-to-system-translator

# Set API key from environment
ENV ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}

# Default command
ENTRYPOINT ["ast"]
```

Build and run:
```bash
docker build -t ast:latest .
docker run -e ANTHROPIC_API_KEY="sk-ant-..." ast init /app/my-system
```

## Verification Tests

After installation, verify everything works:

```bash
# Test 1: Version check
python -c "import assumption_to_system_translator; print(assumption_to_system_translator.__version__)"

# Test 2: Import core modules
python -c "from assumption_to_system_translator import WorkflowOrchestrator, WorkflowMode; print('✅ Imports successful')"

# Test 3: CLI availability
ast --help

# Test 4: API key configuration
python -c "import os; print('API Key set' if os.environ.get('ANTHROPIC_API_KEY') else 'API Key NOT set')"

# Test 5: Full integration (requires API key)
ast init ./test-ast --api-key $ANTHROPIC_API_KEY
```

## Updating

### Update from PyPI

```bash
pip install --upgrade assumption-to-system-translator
```

### Update from Source

```bash
cd /path/to/assumption-to-system-translator
git pull
pip install -e .
```

## Uninstall

```bash
pip uninstall assumption-to-system-translator
```

Or if installed from source:
```bash
pip uninstall assumption-to-system-translator
rm -rf /path/to/assumption-to-system-translator
```

## Getting Help

1. **Check documentation**: [README.md](README.md)
2. **CLI help**: `ast --help`
3. **Example usage**: [PROMPT_7_SUMMARY.md](PROMPT_7_SUMMARY.md)
4. **Development guide**: [CONTRIBUTING.md](CONTRIBUTING.md)
5. **Open an issue**: https://github.com/your-org/assumption-to-system-translator/issues

## Next Steps

After installation:

1. **Read the README**: `README.md` for framework overview
2. **Review examples**: Check `workflow_example_cli.py`
3. **Initialize a project**: `ast init ./my-system --api-key $KEY`
4. **Run the pipeline**: `ast run ./my-system --idea "Your idea" ...`

Happy building! 🚀
