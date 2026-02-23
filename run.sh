#!/bin/bash
# Landlord News Aggregator - Simple runner
# Usage: ./run.sh [start_date]
# Example: ./run.sh 2026-02-20
# Example: ./run.sh 7 (days back)

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR"

# Check if Ollama is running
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "❌ Ollama is not running. Start it with: ollama serve"
    exit 1
fi

# Check if llama3.1:8b is available
if ! curl -s http://localhost:11434/api/tags | grep -q "llama3.1:8b"; then
    echo "❌ llama3.1:8b not found. Pull it with: ollama pull llama3.1:8b"
    exit 1
fi

# Install dependencies if needed
if ! python3 -c "import feedparser" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install feedparser requests
fi

# Run the aggregator
echo "Starting aggregator..."
if [ -z "$1" ]; then
    python3 main.py
else
    # Pass start date as stdin for first run override
    echo "$1" | python3 main.py
fi

echo "Done! Check articles.csv for results."
