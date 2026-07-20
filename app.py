"""
Streamlit Dashboard - Multi-Agent Stock Intelligence System
===========================================================
Beautiful, interactive UI for the complete investment analysis pipeline.

Run: streamlit run app.py

Features:
- Ticker input with suggestion
- Real-time analysis with progress indicators
- Price chart with technical indicators
- News feed with sentiment tags
- Sentiment breakdown visualization
- Knowledge context display
- Final investment recommendation (color-coded)
- Caching for performance
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from orchestrator import Orchestrator

# Page config
st.set_page_config(
    page_title="Stock Intelligence System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS
st.markdown("""
<style>
    .recommendation-buy {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 20px;
        border-radius: 5px;
    }
    .recommendation-sell {
        background-color: #f8d7da;
        border-left: 5px solid #dc3545;
        padding: 20px;
        border-radius: 5px;
    }
    .recommendation-hold {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 20px;
        border-radius: 5px;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .sentiment-positive {
        color: #28a745;
        font-weight: bold;
    }
    .sentiment-negative {
        color: #dc3545;
        font-weight: bold;
    }
    .sentiment-neutral {
        color: #6c757d;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "orchestrator" not in st.session_state:
    st.session_state.orchestrator = Orchestrator()

if "last_ticker" not in st.session_state:
    st.session_state.last_ticker = None

if "last_result" not in st.session_state:
    st.session_state.last_result = None


@st.cache_data(ttl=3600)
def run_analysis(ticker):
    """Run orchestrator analysis with caching (1 hour TTL)."""
    return st.session_state.orchestrator.analyze(ticker)


def plot_price_chart(market_data):
    """Create price chart with technical indicators."""
    if not market_data or not market_data.get("success"):
        return None
    
    history = market_data.get("history")
    if history is None or history.empty:
        return None
    
    # Prepare data
    df = history.tail(60).copy()  # Last 60 days
    
    fig = go.Figure()
    
    # Candlestick would be ideal, but simpler line chart for demo
    fig.add_trace(go.Scatter(
        x=df.index,
        y=df["Close"],
        mode='lines',
        name='Price',
        line=dict(color='#1f77b4', width=2)
    ))
    
    # Add SMA if available
    if "sma_20" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df["sma_20"],
            mode='lines',
            name='SMA 20',
            line=dict(color='#ff7f0e', width=1, dash='dash')
        ))
    
    if "sma_50" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df["sma_50"],
            mode='lines',
            name='SMA 50',
            line=dict(color='#d62728', width=1, dash='dash')
        ))
    
    fig.update_layout(
        title="60-Day Price Chart",
        xaxis_title="Date",
        yaxis_title="Price (₹)",
        hovermode='x unified',
        height=400,
        template='plotly_white'
    )
    
    return fig


def plot_sentiment_pie(sentiment_data):
    """Create sentiment breakdown pie chart."""
    if not sentiment_data or not sentiment_data.get("success"):
        return None
    
    agg = sentiment_data.get("aggregate", {})
    
    labels = ["Positive", "Negative", "Neutral"]
    values = [
        agg.get("positive_count", 0),
        agg.get("negative_count", 0),
        agg.get("neutral_count", 0)
    ]
    
    # Only show if there are values
    if sum(values) == 0:
        return None
    
    colors = ["#28a745", "#dc3545", "#6c757d"]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=colors),
        textinfo='label+percent'
    )])
    
    fig.update_layout(
        title="Sentiment Breakdown",
        height=400,
        template='plotly_white'
    )
    
    return fig


def display_recommendation_card(recommendation):
    """Display the final investment recommendation."""
    if not recommendation or not recommendation.get("success"):
        st.error("Could not generate recommendation")
        return
    
    verdict = recommendation.get("verdict", "hold").upper()
    confidence = recommendation.get("confidence", 0)
    reasoning = recommendation.get("reasoning", "")
    risks = recommendation.get("risks", "")
    price_target = recommendation.get("price_target", "")
    
    # Color-coded card
    if verdict == "BUY":
        css_class = "recommendation-buy"
        emoji = "📈"
    elif verdict == "SELL":
        css_class = "recommendation-sell"
        emoji = "📉"
    else:
        css_class = "recommendation-hold"
        emoji = "➡️"
    
    # Display card
    st.markdown(f"""
    <div class="{css_class}">
        <h2>{emoji} {verdict}</h2>
        <p><strong>Confidence:</strong> {confidence:.0%}</p>
        <p><strong>Reasoning:</strong><br>{reasoning}</p>
        {f'<p><strong>Risks:</strong><br>{risks}</p>' if risks else ''}
        {f'<p><strong>Price Target:</strong> {price_target}</p>' if price_target else ''}
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main dashboard."""
    
    # Header
    st.title("📊 Stock Market Intelligence System")
    st.markdown("Multi-agent AI-powered investment analysis")
    
    # Sidebar - Input
    st.sidebar.header("Analysis Settings")
    
    # Suggested tickers
    suggested_tickers = ["RELIANCE.NS", "INFY.NS", "TCS.NS", "HDFCBANK.NS", "WIPRO.NS"]
    
    ticker_input = st.sidebar.selectbox(
        "Select Stock Ticker",
        options=suggested_tickers + ["Other (Enter below)"],
        help="Choose from Indian NSE-listed stocks"
    )
    
    if ticker_input == "Other (Enter below)":
        ticker = st.sidebar.text_input(
            "Enter ticker (e.g., TATAMOTORS.NS)",
            placeholder="TATAMOTORS.NS"
        ).upper()
    else:
        ticker = ticker_input
    
    # Run button
    run_button = st.sidebar.button("🔍 Analyze Stock", use_container_width=True)
    
    # Info section
    st.sidebar.markdown("---")
    st.sidebar.info(
        """
        **How it works:**
        1. Fetch live market data (OHLCV, indicators)
        2. Scrape latest news headlines
        3. Analyze sentiment (FinBERT/VADER)
        4. Retrieve relevant knowledge context
        5. Synthesize with LLM (Groq API)
        6. Generate investment recommendation
        
        **Disclaimer:** Educational analysis only. Not financial advice.
        """
    )
    
    # Main content
    if run_button and ticker:
        # Run analysis with progress
        with st.spinner(f"Analyzing {ticker}..."):
            result = run_analysis(ticker)
        
        if result.get("success") or result.get("market"):
            st.session_state.last_result = result
            
            # Summary metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                if result["market"] and result["market"].get("success"):
                    price = result["market"].get("price", {})
                    st.metric(
                        "Current Price",
                        f"₹{price.get('close', 'N/A')}",
                        f"{price.get('change_pct', 'N/A')}%"
                    )
            
            with col2:
                if result["sentiment"] and result["sentiment"].get("success"):
                    sentiment = result["sentiment"].get("aggregate", {})
                    label = sentiment.get("overall_label", "neutral").upper()
                    score = sentiment.get("sentiment_score", 0)
                    st.metric(
                        "Sentiment",
                        label,
                        f"Score: {score:.2f}"
                    )
            
            with col3:
                if result["news"] and result["news"].get("success"):
                    st.metric(
                        "News Headlines",
                        result["news"].get("count", 0),
                        "Headlines analyzed"
                    )
            
            with col4:
                if result["knowledge"] and result["knowledge"].get("success"):
                    st.metric(
                        "Knowledge Context",
                        result["knowledge"].get("count", 0),
                        "Chunks retrieved"
                    )
            
            st.markdown("---")
            
            # Charts
            col1, col2 = st.columns(2)
            
            with col1:
                price_chart = plot_price_chart(result["market"])
                if price_chart:
                    st.plotly_chart(price_chart, use_container_width=True)
            
            with col2:
                sentiment_chart = plot_sentiment_pie(result["sentiment"])
                if sentiment_chart:
                    st.plotly_chart(sentiment_chart, use_container_width=True)
            
            st.markdown("---")
            
            # News feed
            if result["news"] and result["news"].get("success"):
                st.subheader("📰 Latest News")
                headlines = result["news"].get("headlines", [])
                
                if headlines:
                    # Get sentiment scores
                    sentiment_scores = {}
                    if result["sentiment"] and result["sentiment"].get("success"):
                        for h_sent in result["sentiment"].get("headline_sentiments", []):
                            sentiment_scores[h_sent["title"]] = h_sent
                    
                    for i, headline in enumerate(headlines[:5], 1):  # Show top 5
                        title = headline.get("title", "")
                        source = headline.get("source", "")
                        date = headline.get("published", "")
                        url = headline.get("url", "#")
                        
                        # Get sentiment for this headline
                        h_sentiment = sentiment_scores.get(title, {})
                        sentiment_label = h_sentiment.get("label", "neutral").lower()
                        sentiment_score = h_sentiment.get("score", 0)
                        
                        # Color-coded label
                        if sentiment_label == "positive":
                            label_html = f'<span class="sentiment-positive">✓ Positive</span>'
                        elif sentiment_label == "negative":
                            label_html = f'<span class="sentiment-negative">✗ Negative</span>'
                        else:
                            label_html = f'<span class="sentiment-neutral">➜ Neutral</span>'
                        
                        st.markdown(f"""
                        **{i}. {title[:70]}...**
                        
                        {label_html} | {source} | {date[:10]}
                        """)
                else:
                    st.info("No headlines found for this ticker")
            
            st.markdown("---")
            
            # Knowledge context
            if result["knowledge"] and result["knowledge"].get("success"):
                with st.expander("📚 Knowledge Context (Retrieved for LLM Reasoning)"):
                    chunks = result["knowledge"].get("chunks", [])
                    if chunks:
                        for chunk in chunks[:3]:  # Show top 3
                            title = chunk.get("metadata", {}).get("title", "Unknown")
                            relevance = chunk.get("relevance_score", 0)
                            st.markdown(f"**{title}** (Relevance: {relevance:.0%})")
            
            st.markdown("---")
            
            # Final recommendation
            st.subheader("🎯 Investment Recommendation")
            if result["recommendation"] and result["recommendation"].get("success"):
                display_recommendation_card(result["recommendation"])
            else:
                st.warning("Could not generate recommendation. Check LLM connection.")
        
        else:
            st.error(f"Analysis failed: {result.get('error', 'Unknown error')}")
    
    elif run_button:
        st.warning("Please enter a ticker symbol")
    
    else:
        # Show example on load
        st.info(
            """
            👈 **Select a ticker from the sidebar and click "Analyze Stock" to begin**
            
            **Pipeline:**
            1. **Market Agent** — Fetches live price data and technical indicators (RSI, MACD, Moving Averages)
            2. **News Agent** — Scrapes latest headlines from Google News RSS
            3. **Sentiment Agent** — Analyzes headlines for bullish/bearish signals (FinBERT or VADER)
            4. **RAG Agent** — Retrieves relevant financial knowledge to ground reasoning
            5. **LLM Agent** — Synthesizes all signals into investment verdict via Groq API
            
            **Result:** Color-coded recommendation (BUY 📈 | HOLD ➡️ | SELL 📉) with confidence score
            """
        )


if __name__ == "__main__":
    main()