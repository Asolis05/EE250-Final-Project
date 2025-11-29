import sqlite3
import time
import requests
import re
from datetime import datetime
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# No API keys needed! Just use a descriptive user agent
USER_AGENT = 'MarketSentimentBot/1.0 (Educational Project)'

# Simple list of words to ignore unless they have a $
BAD_WORDS = ['A', 'I', 'FOR', 'GO', 'IS', 'IT', 'ON', 'UP', 'WE', 'ALL', 'AND', 'BUT', 'CAN', 'GET', 'HAS', 'OUT', 'NEW', 'NOW', 'ONE', 'SEE', 'YES', 'YOU', 'BUY', 'SELL', 'CEO']

def get_tickers():
    # Get the list from github
    r = requests.get("https://raw.githubusercontent.com/rreichel3/US-Stock-Symbols/main/all/all_tickers.txt")
    r.raise_for_status()  # Raise exception if request fails
    return r.text.splitlines()

def get_reddit_posts(subreddits, limit=15):
    """Scrape Reddit posts without API - uses public JSON endpoints"""
    all_posts = []
    headers = {'User-Agent': USER_AGENT}
    
    for subreddit in subreddits:
        try:
            # Reddit's JSON endpoint (no auth needed for public data)
            url = f"https://www.reddit.com/r/{subreddit}/new.json?limit={limit}"
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            for post_data in data['data']['children']:
                post = post_data['data']
                all_posts.append({
                    'id': post.get('id', ''),  # Reddit post ID for deduplication
                    'title': post.get('title', ''),
                    'selftext': post.get('selftext', ''),
                    'subreddit': post.get('subreddit', '')
                })
        except Exception as e:
            print(f"Error fetching {subreddit}: {e}")
    
    return all_posts

def main():
    # Setup VADER Sentiment Analyzer (works great on Pi, no ML framework needed!)
    print("Loading sentiment analyzer...")
    analyzer = SentimentIntensityAnalyzer()
    print("Sentiment analyzer ready!")
    
    valid_stocks = get_tickers()
    print("Loaded stock list...")

    # Connect DB
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS records (timestamp TEXT, ticker TEXT, sentiment_score REAL, text_snippet TEXT, subreddit TEXT)')
    # Add table to track processed posts to avoid duplicates
    c.execute('CREATE TABLE IF NOT EXISTS processed_posts (post_id TEXT PRIMARY KEY, processed_at TEXT)')
    conn.commit()
    conn.close()

    # Subreddits to monitor
    subreddits = ['stocks', 'wallstreetbets', 'investing', 'TheRaceTo10Million']
    
    print("Starting loop...")
    
    while True:
        try:
            print("Checking reddit...")
            conn = sqlite3.connect('finance.db')
            c = conn.cursor()
            
            # Get posts from all subreddits
            posts = get_reddit_posts(subreddits, limit=15)
            
            for post in posts:
                # Check if we've already processed this post by ID
                post_id = post.get('id', '')
                if post_id:
                    c.execute("SELECT 1 FROM processed_posts WHERE post_id = ?", (post_id,))
                    if c.fetchone():
                        continue  # Skip already processed posts
                
                text = post['title'] + " " + post['selftext']
                
                # Regex to find words that look like tickers (2-5 caps)
                words = re.findall(r'\$?[A-Z]{2,5}\b', text)
                
                found = []
                for w in words:
                    clean = w.replace('$', '')
                    
                    # Check if it's a real stock
                    if clean in valid_stocks:
                        # Check if it's a common word without a $
                        if clean in BAD_WORDS and '$' not in w:
                            continue
                        found.append(clean)
                
                # remove duplicates
                found = list(set(found))
                
                # Only process and mark as processed if post contains stock tickers
                if len(found) > 0:
                    # Mark post as processed (only if it has tickers)
                    if post_id:
                        now = datetime.now().isoformat()
                        c.execute("INSERT OR IGNORE INTO processed_posts VALUES (?, ?)", (post_id, now))
                    
                    # Run sentiment analysis using VADER
                    # VADER returns a compound score from -1 (very negative) to +1 (very positive)
                    sentiment = analyzer.polarity_scores(text)
                    score = sentiment['compound']  # Already in -1 to 1 range
                    
                    for ticker in found:
                        now = datetime.now().isoformat()
                        subreddit = post.get('subreddit', 'unknown')
                        c.execute("INSERT INTO records VALUES (?, ?, ?, ?, ?)", (now, ticker, score, post['title'][:50], subreddit))

            conn.commit()
            
            # Count how many records we added this cycle and show breakdown by subreddit
            c.execute("SELECT COUNT(*) FROM records")
            total_records = c.fetchone()[0]
            
            # Show breakdown by subreddit for this cycle
            c.execute("""
                SELECT subreddit, COUNT(*) 
                FROM records 
                WHERE timestamp >= datetime('now', '-1 minute')
                GROUP BY subreddit
            """)
            subreddit_counts = c.fetchall()
            
            conn.close()
            
            print(f"Processed posts. Total records in DB: {total_records}")
            if subreddit_counts:
                print("This cycle breakdown:")
                for subreddit, count in subreddit_counts:
                    print(f"  r/{subreddit}: {count} mentions")
            print("Sleeping for 5 mins...")
            time.sleep(300)

        except Exception as e:
            print("Error:", e)
            time.sleep(60)

if __name__ == "__main__":
    main()