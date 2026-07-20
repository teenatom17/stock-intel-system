# Multi-Agent Stock Market Intelligence System

A sophisticated AI-powered investment analysis platform that combines 5 specialized agents to synthesize real-time market data, news sentiment, and financial knowledge into actionable investment recommendations.

## 🎯 Project Overview

This system addresses a real problem: **investment decisions require multiple data sources and analyses**, but they're fragmented across different platforms. This project unifies them using a **multi-agent architecture** where each agent has a single responsibility:

1. **Market Agent** → Fetches live price data + technical indicators
2. **News Agent** → Scrapes latest headlines (no API keys!)
3. **Sentiment Agent** → Analyzes headlines for bullish/bearish signals
4. **RAG Agent** → Retrieves relevant financial knowledge
5. **LLM Agent** → Synthesizes everything into a final verdict

**Result:** A Streamlit dashboard showing color-coded investment recommendations with full reasoning.

---

## ✨ Key Features

- **No API Keys Required** for market data, news, or sentiment (FinBERT/VADER)
- **Free-Tier Only** - Uses Groq API free tier (generous rate limits)
- **Real-Time Analysis** - Pipeline executes in ~30 seconds
- **Transparent Reasoning** - Shows market data, news breakdown, knowledge context
- **Mobile-Friendly Dashboard** - Streamlit responsive UI
- **Automatic Fallbacks** - VADER falls back when FinBERT unavailable

---

## 🏗️ Architecture

```
User Input (Ticker)
    ↓
[Market Agent] ← yfinance (price, RSI, MACD, SMA)
    ↓
[News Agent] ← Google News RSS (headlines, no API key)
    ↓
[Sentiment Agent] ← FinBERT or VADER (sentiment scores)
    ↓
[RAG Agent] ← ChromaDB (financial knowledge retrieval)
    ↓
[LLM Agent] ← Groq API / Llama 3.3 (synthesis)
    ↓
Streamlit Dashboard → 🟢 BUY / 🟡 HOLD / 🔴 SELL (color-coded verdict)
```

Each agent:
- Runs independently
- Takes dict input, returns dict output
- Has graceful error handling
- Can be tested in isolation

---

## 🛠️ Technology Stack

| Component | Technology | Why |
|-----------|-----------|-----|
| Market Data | yfinance | Free, reliable, no auth |
| News | Google News RSS | No API key, no rate limits |
| Sentiment | FinBERT + VADER | Finance-tuned + lightweight fallback |
| Embeddings | sentence-transformers | Local, free, fast |
| Vector DB | ChromaDB | Persistent, local, simple |
| LLM | Groq (Llama 3.3 70B) | Free tier, fast inference |
| Dashboard | Streamlit | Instant, shareable, responsive |

---

## 📋 Setup Instructions

### 1. Clone and Setup
```bash
git clone <your-repo>
cd stock-intel-system

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt --break-system-packages
```

### 2. Get Groq API Key
1. Go to https://console.groq.com/keys
2. Create free account → Create API key
3. Copy key (looks like `gsk_...`)

### 3. Configure .env
Create `.env` file in project root:
```
GROQ_API_KEY=gsk_your_actual_key_here
```

### 4. Initialize Knowledge Base (First Time Only)
```bash
python3 setup_rag.py
```
This embeds financial knowledge into ChromaDB (~2 minutes). Subsequent runs use the cached DB.

### 5. Run Dashboard
```bash
streamlit run app.py
```
Opens at `http://localhost:8501`

---

## 🚀 Usage

### Via Dashboard (Recommended for demos)
1. Open `streamlit run app.py`
2. Select ticker from sidebar (RELIANCE.NS, INFY.NS, etc.)
3. Click "Analyze Stock"
4. Wait ~30 sec (first run) or ~5 sec (cached)
5. See results with charts, sentiment, recommendation

### Via Command Line (Testing)
```bash
# Test full pipeline
python3 orchestrator.py

# Test individual agents
python3 -c "from agents.market_agent import MarketAgent; m = MarketAgent(); print(m.fetch('RELIANCE.NS'))"
python3 -c "from agents.news_agent import NewsAgent; n = NewsAgent(); print(n.fetch('RELIANCE.NS'))"
```

---

## 📊 Dashboard Features

### Summary Metrics
- Current price + 24h change
- Sentiment (overall label + score)
- Headlines analyzed
- Knowledge chunks retrieved

### Visualizations
- **60-day price chart** with SMA 20/50
- **Sentiment pie chart** (Positive/Negative/Neutral)
- **News feed** with sentiment tags
- **Knowledge context** (expandable)

### Final Recommendation (Color-Coded)
- **🟢 BUY** (Green) → Strong buy signal + confidence %
- **🟡 HOLD** (Yellow) → Mixed signals
- **🔴 SELL** (Red) → Strong sell signal
- Shows reasoning + risks + price target

---

## 🎯 Interview Talking Points

**Opening (30 sec):**
> "I built a multi-agent stock intelligence system that combines 5 specialized AI agents to analyze stocks. Each agent has a single responsibility — market data, news, sentiment, knowledge retrieval, and LLM synthesis — and they work together to produce an investment recommendation."

**Why it's cool (1 min):**
- **Modular:** Each agent is independent, testable, replaceable
- **Free-tier only:** Uses Groq (free), yfinance, Google News RSS — no expensive APIs
- **Transparent:** Shows all reasoning (market + sentiment + knowledge)
- **Production-ready:** Error handling, fallbacks, caching

**Technical depth (1 min):**
- **FinBERT for sentiment:** Finance-tuned NLP (better than generic VADER)
- **RAG for grounding:** Retrieved knowledge prevents LLM hallucination
- **ChromaDB for vectors:** Local persistence, no external DB needed
- **Streamlit for UX:** Instant dashboard, no frontend overhead

**Challenges solved:**
- Free-tier rate limits → Caching + aggressive batching
- FinBERT torch compatibility → VADER fallback (automatic)
- Knowledge base initialization → Auto-builds on first use

---

## 📁 Project Structure

```
stock-intel-system/
├── agents/
│   ├── market_agent.py       # OHLCV + indicators (yfinance)
│   ├── news_agent.py         # Headlines (Google News RSS)
│   ├── sentiment_agent.py    # Sentiment scores (FinBERT/VADER)
│   ├── rag_agent.py          # Knowledge retrieval (ChromaDB)
│   └── llm_agent.py          # Synthesis (Groq Llama)
├── knowledge_base/
│   ├── finance_knowledge.py  # Static knowledge chunks
│   └── chroma_db/            # Vector DB (auto-built)
├── tests/
│   ├── test_full_pipeline.py # End-to-end test
│   └── test_integration.py   # Agent chain test
├── app.py                    # Streamlit dashboard
├── orchestrator.py           # Chains all agents
├── config.py                 # Shared constants
├── requirements.txt          # Dependencies
├── setup_rag.py             # Knowledge base setup
└── .env                      # API keys (create this)
```

---

## 🧪 Testing

### Run Full Pipeline
```bash
python3 orchestrator.py
```
Expected: Markets → News → Sentiment → RAG → LLM → Recommendation

### Run Integration Tests
```bash
python3 tests/test_full_pipeline.py
python3 tests/test_integration_with_rag.py
```

### Test Individual Agents
```bash
python3 agents/market_agent.py
python3 agents/news_agent.py
python3 agents/sentiment_agent.py
python3 agents/rag_agent.py
python3 agents/llm_agent.py
```

---

## ⚙️ Configuration

Edit `config.py` to customize:

```python
TICKER_TO_NAME = { ... }              # Add/remove tickers
NEWS_LOOKBACK_DAYS = 7                # News age filter
MAX_HEADLINES = 15                    # Max headlines per query
FINBERT_MODEL = "ProsusAI/finbert"   # Sentiment model
GROQ_MODEL = "llama-3.3-70b-versatile" # LLM model
CHROMA_DIR = "knowledge_base/chroma_db" # Vector DB path
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `GROQ_API_KEY not found` | Create `.env` with `GROQ_API_KEY=gsk_...` |
| `No headlines found` | Google News RSS can be flaky — retry or try different ticker |
| `FinBERT model unavailable` | VADER fallback auto-activates (check logs) |
| `Knowledge base not initialized` | Run `python3 setup_rag.py` (one-time) |
| Slow first run | Downloading FinBERT/embeddings model (~1GB) — cached after |
| Dashboard won't open | Check `pip install streamlit` and port 8501 free |

---

## 📈 Performance & Limitations

### Performance
- **First run:** ~60 sec (model downloads)
- **Cached queries:** ~5-10 sec
- **Rate limits:** Groq free tier is generous; no bottleneck observed

### Limitations
- **No real-time tick data** (daily snapshot only)
- **No backtesting** (analysis only, no historical testing)
- **Sentiment ≠ causation** (news reflects market, not prediction)
- **Limited knowledge base** (25 chunks; can expand)
- **Indian stocks only** (but easily adaptable to any market)

---

## 🚀 Future Enhancements

- Deploy to Streamlit Cloud (share with interviewers)
- Add more agents: macro indicators, earnings analysis, technical patterns
- Persistent DB: Store historical analyses, build trend data
- Advanced RAG: Real-time knowledge updates, custom fine-tuning
- Live alerts: Notify on major sentiment shifts
- Multi-stock comparison: Analyze portfolio sector exposure

---

## 📚 Learning Outcomes

Building this project exposed me to:
- **Multi-agent systems** (modularity, orchestration, error handling)
- **NLP at scale** (FinBERT fine-tuning, sentiment classification)
- **RAG implementations** (vector databases, semantic search)
- **Free-tier strategy** (building with constraints, creative APIs)
- **Production mindset** (caching, fallbacks, logging, testing)

---

## 📄 License

Open source. Feel free to fork, modify, and improve!

---

## 🙋 Questions?

**For placement interviews:**
- See `INTERVIEW_GUIDE.md` for talking points and demo flow
- Run `orchestrator.py` to show end-to-end pipeline
- Run `streamlit run app.py` to show dashboard

**For technical details:**
- Each agent file has docstrings explaining logic
- `config.py` documents all constants
- Tests show expected behavior

---

**Built with ❤️ as a portfolio project**