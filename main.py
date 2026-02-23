#!/usr/bin/env python3
"""
Landlord News Aggregator
Monitors RSS feeds for relevant news, ranks by relevance using local LLM
"""

import json
import csv
import hashlib
from datetime import datetime
import feedparser
import requests
import sys
from pathlib import Path
from urllib.parse import urlparse

class LandlordNewsAggregator:
    def __init__(self, config_path="config.json"):
        self.config = self.load_config(config_path)
        self.articles_seen = self.load_seen_urls()
        self.new_articles = []
        
    def load_config(self, config_path):
        """Load configuration from JSON file"""
        with open(config_path, 'r') as f:
            return json.load(f)
    
    def load_seen_urls(self):
        """Load previously seen URLs from CSV to avoid duplicates"""
        seen = set()
        output_file = self.config.get("output_file", "articles.csv")
        
        if Path(output_file).exists():
            try:
                with open(output_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        if row.get('url'):
                            url_hash = hashlib.md5(row['url'].encode()).hexdigest()
                            seen.add(url_hash)
            except:
                pass
        
        return seen
    
    def get_url_hash(self, url):
        """Get hash of URL for duplicate detection"""
        return hashlib.md5(url.encode()).hexdigest()
    
    def is_duplicate(self, url):
        """Check if URL has been seen before"""
        url_hash = self.get_url_hash(url)
        return url_hash in self.articles_seen
    
    def matches_keywords(self, title, description):
        """Check if article matches any keywords"""
        keywords = self.config.get("keywords", [])
        text = (title + " " + description).lower()
        found = [kw for kw in keywords if kw.lower() in text]
        return found
    
    def fetch_articles(self):
        """Fetch articles from all RSS feeds"""
        articles = []
        feeds = self.config.get("rss_feeds", [])
        
        print(f"📰 Fetching from {len(feeds)} RSS feeds...")
        
        for feed_url in feeds:
            try:
                feed = feedparser.parse(feed_url)
                source = feed.feed.get('title', feed_url)
                
                for entry in feed.entries[:10]:  # Limit per feed
                    article = {
                        'source': source,
                        'title': entry.get('title', 'No title'),
                        'url': entry.get('link', ''),
                        'description': entry.get('summary', entry.get('description', '')),
                        'published': entry.get('published', datetime.now().isoformat()),
                    }
                    
                    # Check for duplicates
                    if article['url'] and not self.is_duplicate(article['url']):
                        # Check for keyword match
                        keywords = self.matches_keywords(article['title'], article['description'])
                        if keywords:
                            article['keywords_found'] = ', '.join(keywords)
                            articles.append(article)
                            self.articles_seen.add(self.get_url_hash(article['url']))
            
            except Exception as e:
                print(f"⚠️  Error fetching {feed_url}: {str(e)}")
        
        self.new_articles = articles
        print(f"✓ Found {len(articles)} relevant new articles")
        return articles
    
    def rank_with_llm(self, article):
        """Use local Ollama llama3.1:8b to rank article relevance (1-10)"""
        model = self.config.get("ollama_model", "llama3.1:8b")
        ollama_url = self.config.get("ollama_url", "http://localhost:11434")
        
        prompt = f"""You are a real estate expert evaluating news for landlords. 
Rate how relevant this article is for a landlord (1-10), where 10 is extremely relevant.

Title: {article['title']}
Description: {article['description'][:300]}

Consider: credit issues, tenant issues, lease/eviction law, retail closures/openings, property market, debt/bankruptcy.

Respond with ONLY:
SCORE: [1-10]
REASON: [one sentence explaining the score]

Go:"""
        
        try:
            response = requests.post(
                f"{ollama_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "temperature": 0.3,
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                text = result.get('response', '').strip()
                
                # Parse response
                score = 5  # Default
                reason = "No reasoning provided"
                
                for line in text.split('\n'):
                    if line.startswith('SCORE:'):
                        try:
                            score = int(line.replace('SCORE:', '').strip().split()[0])
                            score = max(1, min(10, score))  # Clamp 1-10
                        except:
                            pass
                    elif line.startswith('REASON:'):
                        reason = line.replace('REASON:', '').strip()
                
                return score, reason
        
        except Exception as e:
            print(f"⚠️  LLM error: {str(e)}")
        
        return 5, "LLM unavailable"
    
    def rank_all_articles(self):
        """Rank all new articles with LLM"""
        print(f"\n🤖 Ranking {len(self.new_articles)} articles with llama3.1:8b...")
        
        for i, article in enumerate(self.new_articles, 1):
            score, reason = self.rank_with_llm(article)
            article['score'] = score
            article['reasoning'] = reason
            print(f"  [{i}/{len(self.new_articles)}] {article['title'][:50]}... → Score: {score}")
    
    def save_to_csv(self):
        """Append articles to CSV"""
        output_file = self.config.get("output_file", "articles.csv")
        
        # Check if file exists to determine if we write headers
        file_exists = Path(output_file).exists()
        
        with open(output_file, 'a', newline='', encoding='utf-8') as f:
            fieldnames = ['date', 'source', 'title', 'url', 'keywords_found', 'score', 'reasoning']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            if not file_exists:
                writer.writeheader()
            
            for article in self.new_articles:
                writer.writerow({
                    'date': datetime.now().isoformat(),
                    'source': article['source'],
                    'title': article['title'],
                    'url': article['url'],
                    'keywords_found': article.get('keywords_found', ''),
                    'score': article.get('score', 'N/A'),
                    'reasoning': article.get('reasoning', ''),
                })
        
        print(f"\n✅ Saved {len(self.new_articles)} articles to {output_file}")
    
    def run(self):
        """Main run: fetch → filter → rank → save"""
        print("🚀 Starting Landlord News Aggregator\n")
        
        # Fetch articles
        articles = self.fetch_articles()
        
        if not articles:
            print("\n✓ No new relevant articles found")
            return
        
        # Rank with LLM
        self.rank_all_articles()
        
        # Save to CSV
        self.save_to_csv()
        
        print("\n✨ Done!")

if __name__ == "__main__":
    try:
        agg = LandlordNewsAggregator()
        agg.run()
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)
