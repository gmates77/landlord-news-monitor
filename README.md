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

### First Run (Set Start Date)

```bash
./run.sh
# Prompts: Enter start date (YYYY-MM-DD) or days back [default: 7 days ago]
# Example responses:
# - 2026-02-20 (specific date)
# - 14 (last 14 days)
# - <blank> (default: 7 days)
```

### Subsequent Runs (Auto-tracks from last run)

```bash
./run.sh
# Automatically fetches only NEW articles since last run
```

### Override Start Date Anytime

```bash
./run.sh 2026-02-15
# or
./run.sh 30
```

## How It Works

1. **First run:** Prompts you to specify when to start collecting (date or days back)
2. **Each run:** Fetches articles from configured RSS feeds published **since last run**
3. **Filters:** By keywords (credit, eviction, lease, bankruptcy, etc.)
4. **Deduplication:** Skips articles you've already seen (by URL)
5. **Ranking:** Uses llama3.1:8b to score relevance 1-10
6. **Tracking:** Saves `.last_run` timestamp automatically

Only new, relevant articles are ranked and added to CSV.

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
