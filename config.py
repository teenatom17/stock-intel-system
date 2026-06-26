"""
Central config for the Multi-Agent Stock Intelligence System.

Indian NSE tickers (yfinance) need a ".NS" suffix, but Google News RSS
matches company names much better than ticker symbols. This map bridges
the two so the News Agent gets good search hits.
"""

# ticker (as used by yfinance) -> company name (as used for news search)
TICKER_TO_NAME = {
    "RELIANCE.NS": "Reliance Industries",
    "INFY.NS": "Infosys",
    "TCS.NS": "Tata Consultancy Services",
    "HDFCBANK.NS": "HDFC Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "TATAMOTORS.NS": "Tata Motors",
    "SBIN.NS": "State Bank of India",
    "WIPRO.NS": "Wipro",
    "ITC.NS": "ITC Limited",
    "BHARTIARTL.NS": "Bharti Airtel",
}

DEFAULT_TICKER = "RELIANCE.NS"

# How many days back to look for news
NEWS_LOOKBACK_DAYS = 7

# How many headlines max to pull per query (keeps sentiment + LLM prompt size sane)
MAX_HEADLINES = 15

# FinBERT model (free, local, finance-tuned)
FINBERT_MODEL = "ProsusAI/finbert"

# Embedding model for RAG (free, local, small & fast)
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Groq model for the recommendation agent
GROQ_MODEL = "llama-3.3-70b-versatile"

# ChromaDB persistence directory
CHROMA_DIR = "knowledge_base/chroma_db"


def get_company_name(ticker: str) -> str:
    """
    Map a ticker to its searchable company name, with a safe fallback.
    
    Args:
        ticker: Stock ticker symbol (e.g., 'RELIANCE.NS', 'INFY.NS')
    
    Returns:
        Company name for news search (e.g., 'Reliance Industries')
    """
    if ticker in TICKER_TO_NAME:
        return TICKER_TO_NAME[ticker]
    # Fallback: strip exchange suffix, title-case it (not perfect, but workable)
    return ticker.replace(".NS", "").replace(".BO", "").replace("-", " ").title()