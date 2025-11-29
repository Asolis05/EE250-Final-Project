from flask import Flask, jsonify
from flask_cors import CORS
import sqlite3

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    return "Server is on"

@app.route('/top')
def top_stocks():
    # Connect to db
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    
    # Simple query to get counts, avg sentiment, and most recent mention time
    # Look at last 24 hours
    c.execute("""
        SELECT ticker, COUNT(*) as count, AVG(sentiment_score) as sentiment, MAX(timestamp) as last_mentioned
        FROM records 
        WHERE timestamp >= datetime('now', '-1 day') 
        GROUP BY ticker 
        ORDER BY count DESC 
        LIMIT 10
    """)
    
    data = c.fetchall()
    conn.close()
    
    # Manual formatting
    results = []
    for row in data:
        results.append({
            "ticker": row[0],
            "count": row[1],
            "sentiment": row[2],
            "last_mentioned": row[3]
        })
        
    return jsonify(results)

@app.route('/feed')
def feed():
    conn = sqlite3.connect('finance.db')
    c = conn.cursor()
    c.execute("SELECT * FROM records ORDER BY timestamp DESC LIMIT 20")
    data = c.fetchall()
    conn.close()
    
    # Convert list of tuples to list of dicts
    results = []
    for row in data:
        results.append({
            "timestamp": row[0],
            "ticker": row[1],
            "score": row[2],
            "title": row[3],
            "subreddit": row[4] if len(row) > 4 else "unknown"
        })
        
    return jsonify(results)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
