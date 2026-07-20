# Quick Start Guide

Get the system running in 5 minutes.

## Prerequisites

- Python 3.8+
- Internet connection (first run downloads models)

## Installation (2 minutes)

```bash
# Clone or navigate to project
cd stock-intel-system

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt --break-system-packages
```

## Configuration (1 minute)

1. Get Groq API key from https://console.groq.com/keys (free, instant)
2. Create `.env` file in project root:
   ```
   GROQ_API_KEY=gsk_your_key_here
   ```

## First Run (2 minutes)

### Option A: Dashboard (Recommended for demos)
```bash
streamlit run app.py
```
Opens at `http://localhost:8501`
- Select ticker (RELIANCE.NS, INFY.NS, TCS.NS, etc.)
- Click "Analyze Stock"
- Wait 30 sec (first run), then 5 sec (cached)

### Option B: Command Line
```bash
python3 orchestrator.py
```
Outputs JSON recommendation to terminal.

## What Happens Next?

**First run only:**
- Downloads FinBERT model (~500 MB)
- Downloads embeddings model (~500 MB)
- Builds knowledge base (25 chunks) → ChromaDB

**All runs:**
1. Fetches live market data (yfinance)
2. Scrapes news headlines (Google News RSS)
3. Analyzes sentiment (FinBERT or VADER)
4. Retrieves knowledge (ChromaDB similarity search)
5. Calls LLM (Groq API) for final verdict
6. Displays results

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `GROQ_API_KEY not found` | Create `.env` with valid key |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt --break-system-packages` |
| Streamlit won't open | Port 8501 in use; try `streamlit run app.py --server.port 8502` |
| FinBERT unavailable | Auto-fallback to VADER (check logs) |
| No headlines found | Google News RSS can be flaky; retry or try different ticker |
| Slow first run | Models downloading (~2-3 min); normal |

## Testing

```bash
# Test orchestrator
python3 orchestrator.py

# Test individual agents
python3 agents/market_agent.py
python3 agents/news_agent.py
python3 agents/sentiment_agent.py
python3 agents/rag_agent.py
python3 agents/llm_agent.py

# Run integration tests
python3 tests/test_full_pipeline.py
```

## Demo Tickers

Tested and working:
- `RELIANCE.NS` — Large-cap energy + retail
- `INFY.NS` — IT services
- `TCS.NS` — IT services
- `HDFCBANK.NS` — Banking
- `WIPRO.NS` — IT services

## Next Steps

- **For interviews:** See `INTERVIEW_GUIDE.md`
- **For technical depth:** See `PROJECT_SUMMARY.md`
- **For setup details:** See `README.md`
- **For design:** Upcoming — Option 2 (Modern Fintech) UI enhancement

## Key Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit dashboard |
| `orchestrator.py` | Agent orchestrator (main entry point) |
| `agents/*.py` | Individual agents (market, news, sentiment, rag, llm) |
| `config.py` | Configuration (tickers, models, paths) |
| `.env` | API keys (create this, don't commit) |
| `requirements.txt` | Dependencies |
| `setup_rag.py` | Knowledge base initialization (first run only) |

## One-Liner Demo

```bash
# Setup + Run in one go
python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt --break-system-packages && echo "GROQ_API_KEY=gsk_your_key" > .env && streamlit run app.py
```

---

**You're ready!** 🚀