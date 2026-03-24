#!/bin/bash
# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull JAM MODE - One-Click Local AI Stack Launcher (Bash/Linux/Mac)
# ═══════════════════════════════════════════════════════════════════════════════

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "  🎛️  MAYSKULL JAM MODE - Local AI Stack Launcher"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Set paths
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
MAYSKULL_ROOT="$SCRIPT_DIR/../../.."
SCRIPTS_DIR="$MAYSKULL_ROOT/scripts/llm_stack"
VENV="$MAYSKULL_ROOT/.venv/bin"
LOGS_DIR="$SCRIPTS_DIR/logs"

# Create logs directory
mkdir -p "$LOGS_DIR"

# Check virtual environment
if [ ! -f "$VENV/activate" ]; then
    echo "❌ Virtual environment not found at: $VENV"
    echo "Please run: python -m venv .venv"
    exit 1
fi

echo "📋 Starting services..."
echo ""

# 1. Check Ollama
echo "[1/4] 🚀 Checking Ollama..."
if command -v ollama &> /dev/null; then
    echo "  ✅ Ollama found - starting server..."
    ollama serve > "$LOGS_DIR/ollama.log" 2>&1 &
    sleep 2
else
    echo "  ⚠️  Ollama not installed - skipping"
    echo "  Install from: https://ollama.com/download"
fi

# 2. MixBot API
echo "[2/4] 🎤 Starting MixBot API (port 8010)..."
cd "$SCRIPTS_DIR"
source "$VENV/activate"
python multimodal_mixbot.py > "$LOGS_DIR/mixbot.log" 2>&1 &
MIXBOT_PID=$!
sleep 2

# 3. Monitor API
echo "[3/4] 📈 Starting Monitor API (port 8020)..."
python monitor_api.py > "$LOGS_DIR/monitor.log" 2>&1 &
MONITOR_PID=$!
sleep 2

# 4. Open UI (macOS/Linux)
echo "[4/4] 🖥️  Opening MixBot UI..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    open "$SCRIPTS_DIR/frontend/mixbot_ui.html"
elif command -v xdg-open &> /dev/null; then
    xdg-open "$SCRIPTS_DIR/frontend/mixbot_ui.html"
else
    echo "  ℹ️  Open manually: file://$SCRIPTS_DIR/frontend/mixbot_ui.html"
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "  ✅ JAM MODE ONLINE"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "  Services running:"
echo "  • MixBot API:    http://localhost:8010"
echo "  • Monitor API:   http://localhost:8020"
echo "  • Ollama:        http://localhost:11434"
echo ""
echo "  API docs at:     http://localhost:8010/docs"
echo "  Logs in:         $LOGS_DIR"
echo ""
echo "  PIDs: MixBot=$MIXBOT_PID, Monitor=$MONITOR_PID"
echo ""
echo "  To stop services:"
echo "    kill $MIXBOT_PID $MONITOR_PID"
echo "    pkill -f 'ollama serve'"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Keep script running
wait
