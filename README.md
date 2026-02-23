# Landlord News Aggregator

Monitors RSS feeds for news relevant to landlords. Uses local LLM (llama3.1:8b) to rank articles 1-10 on relevance. Skips duplicates automatically.

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Make sure Ollama is running
ollama serve

# In another terminal, pull the model if needed
ollama pull llama3.1:8b
```

## Usage

```bash
./run.sh
```

This will:
1. Fetch articles from configured RSS feeds
2. Filter by keywords (credit, eviction, lease, bankruptcy, etc.)
3. Skip articles you've already seen
4. Rank each with llama3.1:8b (1-10 relevance score)
5. Append results to `articles.csv`

## Configuration

Edit `config.json` to:
- Add/remove RSS feeds
- Change keywords to track
- Adjust output file location

## Output

`articles.csv` contains:
- `date` - When aggregator ran
- `source` - Feed source
- `title` - Article title
- `url` - Article link
- `keywords_found` - Matched keywords
- `score` - LLM relevance score (1-10)
- `reasoning` - Why it got that score

## Running Daily

Add to your crontab:
```bash
0 8 * * * cd /path/to/landlord-news-monitor && ./run.sh
```

Or run manually each morning.
