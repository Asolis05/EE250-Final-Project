# Market Sentiment Tracker

A real-time stock market sentiment analysis system that scrapes Reddit discussions, analyzes sentiment using AI, and displays trending stocks on a web dashboard.

## Quick Start

**On Raspberry Pi:**
```bash
# 1. Install dependencies (lightweight, no ML frameworks!)
pip3 install -r requirements_rpi.txt

# 2. Run collector (in one terminal)
python3 collector.py
# Starts immediately - no model download needed!

# 3. Run server (in another terminal)
python3 rpi_server.py
```

**On Laptop:**
```bash
# 1. Install dependencies
pip install -r requirements_laptop.txt

# 2. Run dashboard
streamlit run dashboard.py
```

## Project Structure

- **`collector.py`** - Runs on Raspberry Pi, scrapes Reddit and analyzes sentiment
- **`rpi_server.py`** - Runs on Raspberry Pi, serves data via Flask API
- **`dashboard.py`** - Runs on laptop, displays interactive dashboard using Streamlit

## Installation

### Raspberry Pi Setup

1. **Install Python dependencies:**
   
   Simply install all dependencies (no ML frameworks needed!):
   ```bash
   pip3 install -r requirements_rpi.txt
   ```
   
   Or install individually:
   ```bash
   pip3 install vaderSentiment flask flask-cors requests
   ```
   
   **Note:** 
   - We use VADER Sentiment instead of ML models to avoid framework installation issues
   - VADER is specifically designed for social media text (perfect for Reddit!)
   - No model downloads, instant startup
   - Works on all Raspberry Pi models (32-bit and 64-bit)

2. **Files needed on Pi:**
   - `collector.py`
   - `rpi_server.py`
   - `requirements_rpi.txt`

3. **Run the collector** (scrapes Reddit and stores data):
   ```bash
   python3 collector.py
   ```
   - This will create a `finance.db` SQLite database
   - Runs continuously, checking Reddit every 5 minutes
   - Starts immediately - no model download needed!
   - Uses VADER Sentiment (designed for social media)

4. **Run the server** (serves data to dashboard):
   ```bash
   python3 rpi_server.py
   ```
   - Server runs on `http://0.0.0.0:5000`
   - Keep this running while using the dashboard

**Note:** You can run both in separate terminal windows, or use `screen`/`tmux` to run them in the background.

### Laptop Setup

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements_laptop.txt
   ```

2. **Files needed on laptop:**
   - `dashboard.py`
   - `requirements_laptop.txt`

3. **Run the dashboard:**
   ```bash
   streamlit run dashboard.py
   ```
   - Dashboard will open in your browser automatically
   - Default connects to Pi at `172.20.10.3:5000`
   - You can change the IP in the sidebar if needed

## Configuration

### Update Pi IP Address

If your Pi's IP changes, update it in `dashboard.py`:
```python
ip = st.sidebar.text_input("Pi IP Address", "YOUR_PI_IP_HERE")
```

### Network Requirements

- Pi and laptop must be on the same network
- Pi's firewall should allow connections on port 5000
- If connection fails, check:
  - Pi IP address is correct
  - `rpi_server.py` is running on the Pi
  - Both devices are on the same WiFi network

## How It Works

1. **Collector** (`collector.py`):
   - Scrapes Reddit posts from r/stocks, r/wallstreetbets, r/investing
   - Extracts stock ticker symbols (e.g., AAPL, TSLA, GME)
   - Uses AI sentiment analysis to determine positive/negative sentiment
   - Stores data in SQLite database (`finance.db`)

2. **Server** (`rpi_server.py`):
   - Provides REST API endpoints:
     - `/top` - Top trending stocks with sentiment scores
     - `/feed` - Recent stock mentions feed
   - Serves data from the SQLite database

3. **Dashboard** (`dashboard.py`):
   - Connects to Pi server
   - Displays interactive charts and tables
   - Shows trending stocks and sentiment analysis

## Troubleshooting

### Collector Issues
- **No data appearing**: Wait a few minutes for Reddit scraping to populate database
- **Connection errors**: Check internet connection on Pi
- **ModuleNotFoundError: vaderSentiment**: 
  - Make sure you installed dependencies: `pip3 install -r requirements_rpi.txt`
  - Or install directly: `pip3 install vaderSentiment`

### Server Issues
- **Can't connect from laptop**: 
  - Verify Pi IP address
  - Check if `rpi_server.py` is running
  - Try `curl http://172.20.10.3:5000/` from laptop to test connection

### Dashboard Issues
- **"Could not connect to Pi"**: 
  - Check Pi IP address in sidebar
  - Verify `rpi_server.py` is running on Pi
  - Ensure both devices on same network

## Dependencies

### Raspberry Pi
- `requests` - HTTP requests for Reddit scraping
- `vaderSentiment` - Sentiment analysis (rule-based, perfect for social media, no ML framework needed)
- `flask` - Web server framework
- `flask-cors` - CORS support for API

**Note:** We use VADER Sentiment instead of ML models because:
- ✅ No TensorFlow/PyTorch installation issues
- ✅ Works on all Pi models (32-bit and 64-bit)
- ✅ Specifically designed for social media text
- ✅ Fast and lightweight
- ✅ Great accuracy for Reddit posts

### Laptop
- `streamlit` - Dashboard framework
- `pandas` - Data manipulation
- `requests` - API requests
- `plotly` - Interactive charts

## Why VADER Instead of ML Models?

**The Problem with ML Models on Raspberry Pi:**
- TensorFlow 2.x often doesn't install on Pi (especially 32-bit)
- PyTorch has similar ARM compatibility issues
- Both require 200-500MB+ of dependencies
- Model downloads are slow and take up space
- Installation can fail on many Pi configurations

**Why VADER is Perfect for This Project:**
- ✅ **No ML framework needed** - avoids all installation issues
- ✅ **Designed for social media** - VADER was specifically created for Twitter, Reddit, etc.
- ✅ **Fast and lightweight** - starts instantly, uses minimal memory
- ✅ **Works everywhere** - 32-bit Pi, 64-bit Pi, any Python version
- ✅ **Great accuracy** - validated for social media sentiment analysis
- ✅ **No model downloads** - rule-based, so it's always ready

**When to Use ML Models:**
- If you need state-of-the-art accuracy for complex text
- If you're running on a powerful machine (not Pi)
- If you need to analyze very long documents (not social media posts)

**For Reddit stock sentiment, VADER is actually the better choice!** It's designed exactly for this use case.

## Notes

- No Reddit API keys needed (uses public JSON endpoints)
- Database file (`finance.db`) is created automatically
- Collector runs continuously - let it run to build up data
- Server must be running for dashboard to work
- **First-time setup**: Installation takes only a few minutes (no heavy dependencies!)
- **Memory**: VADER is lightweight - only needs ~100MB for all dependencies

