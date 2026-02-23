#!/bin/bash
# Landlord News Aggregator - Simple runner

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
python3 main.py

echo "Done! Check articles.csv for results."
