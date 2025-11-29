import streamlit as st
import pandas as pd
import requests
import plotly.express as px

st.title("Market Sentiment Tracker")

# Sidebar
ip = st.sidebar.text_input("Pi IP Address", "172.20.10.3")
url = f"http://{ip}:5000"

st.write("Connecting to:", url)

if st.button("Refresh"):
    st.rerun()

# Tabs
tab1, tab2 = st.tabs(["Charts", "Raw Data"])

with tab1:
    try:
        # Get data from Pi
        r = requests.get(url + "/top", timeout=5)
        r.raise_for_status()  # Raise an exception for bad status codes
        data = r.json()
        
        if len(data) > 0:
            df = pd.DataFrame(data)
            
            # Convert timestamp to datetime if it exists
            if 'last_mentioned' in df.columns:
                df['last_mentioned'] = pd.to_datetime(df['last_mentioned'])
            
            # Show top stock
            top = df.iloc[0]
            st.header(f"Top Trending: {top['ticker']}")
            st.write(f"Mentions: {top['count']}")
            st.write(f"Sentiment: {top['sentiment']:.3f}")
            if 'last_mentioned' in top:
                last_time = pd.to_datetime(top['last_mentioned'])
                st.write(f"Last mentioned: {last_time.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Bubble chart
            fig = px.scatter(df, x="count", y="sentiment", 
                             size="count", color="sentiment", text="ticker",
                             color_continuous_scale="RdYlGn", 
                             range_color=[-1, 1],
                             title="Stock Hype vs Sentiment (Last 24 Hours)")
            st.plotly_chart(fig)
            
            # Table with formatted timestamps
            display_df = df.copy()
            if 'last_mentioned' in display_df.columns:
                display_df['last_mentioned'] = pd.to_datetime(display_df['last_mentioned']).dt.strftime('%Y-%m-%d %H:%M:%S')
            st.dataframe(display_df)
            
        else:
            st.write("No data yet. Make sure collector.py is running on the Pi.")
            
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {e}")
        st.write("Make sure rpi_server.py is running on the Pi at", url)
    except Exception as e:
        st.error(f"Error: {e}")
        st.write("Check that the server is running and has data.")

with tab2:
    try:
        r = requests.get(url + "/feed", timeout=5)
        r.raise_for_status()
        data = r.json()
        
        if len(data) > 0:
            df = pd.DataFrame(data)
            
            # Convert timestamp to datetime and format nicely
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df['time'] = df['timestamp'].dt.strftime('%Y-%m-%d %H:%M:%S')
            
            # Reorder columns to show time and subreddit prominently
            if 'subreddit' in df.columns and 'time' in df.columns:
                cols = ['time', 'ticker', 'subreddit', 'score', 'title']
                cols = [c for c in cols if c in df.columns]
                df = df[cols]
            elif 'timestamp' in df.columns:
                # Fallback if time column wasn't created
                df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M:%S')
                cols = ['timestamp', 'ticker', 'subreddit', 'score', 'title']
                cols = [c for c in cols if c in df.columns]
                df = df[cols]
            
            st.dataframe(df)
        else:
            st.write("No feed data yet.")
            
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error: {e}")
    except Exception as e:
        st.error(f"Error: {e}")