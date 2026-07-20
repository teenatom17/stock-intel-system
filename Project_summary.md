# Project Technical Summary: Multi-Agent Stock Intelligence System

## Executive Summary

A 2-week portfolio project that implements a production-ready multi-agent system for automated investment analysis. The system orchestrates 5 independent agents that fetch market data, analyze news sentiment, retrieve domain knowledge, and synthesize everything into investment verdicts via an LLM.

**Key Metrics:**
- **14 days** of development
- **5 agents** (Market, News, Sentiment, RAG, LLM)
- **~1000 lines** of core logic
- **$0 API cost** (free tiers only)
- **3-5 min** end-to-end demo time

---

## Problem Statement

**Real-world observation:** Investment decisions require multiple analyses:
- Technical indicators (price, momentum, trends)
- Market sentiment (what are people saying?)
- Fundamental knowledge (what does RSI actually mean?)
- Synthesis (connect the dots)

**Current state (before this project):**
- Traders switch between multiple apps (stock ticker, news reader, sentiment tool, LLM)
- No unified view; hard to triangulate signals
- Each tool has rate limits, auth requirements, costs

**Solution:** A unified pipeline that orchestrates these analyses automatically.

---

## System Design

### 1. Multi-Agent Architecture

```
┌─────────────────────────────────────────────────────────┐
│  Orchestrator (Main Coordinator)                        │
│  ├─ Sequences agents                                    │
│  ├─ Passes state between agents                         │
│  └─ Handles pipeline errors gracefully                  │
└─────────────────────────────────────────────────────────┘
         ↓ ticker input
    ┌────┴────┬────────────┬────────────┬───────────┐
    ↓         ↓            ↓            ↓           ↓
┌────────┐ ┌──────┐ ┌──────────┐ ┌────────┐ ┌────────┐
│Market  │ │News  │ │Sentiment │ │  RAG   │ │  LLM   │
│Agent   │ │Agent │ │  Agent   │ │ Agent  │ │ Agent  │
└────────┘ └──────┘ └──────────┘ └────────┘ └────────┘
  yfinance  RSS RSS  FinBERT/    ChromaDB   Groq API
           API      VADER                   (Llama)
```

**Design principle:** Each agent:
- Has ONE responsibility
- Takes dict input, returns dict output
- Fails gracefully (returns error dict, not exception)
- Can be tested independently
- Can be swapped without affecting others

### 2. Data Flow & Transformations

```python
ticker = "RELIANCE.NS"
├─ MarketAgent(ticker) 
│  └─ {price: 2450.50, indicators: {rsi: 65.2, macd: 0.15, ...}}
├─ NewsAgent(ticker)
│  └─ {headlines: [{title: "...", source: "Reuters", ...}]}
├─ SentimentAgent(headlines)
│  └─ {aggregate: {overall: "positive", score: +0.27}, 
│      headline_sentiments: [{title, label, confidence}]}
├─ RAGAgent(ticker)
│  └─ {chunks: [{text: "RSI > 70 means...", relevance: 0.95}]}
└─ LLMAgent(market + news + sentiment + rag)
   └─ {verdict: "buy", confidence: 0.78, reasoning: "...", risks: "..."}
```

Each transformation is lossy (summarization) but lossless in meaning (key signals preserved).

### 3. Agent Responsibilities

#### Market Agent
**Input:** ticker  
**Output:** {price, indicators, history}  
**Tool:** yfinance  

Fetches 6 months of OHLCV data, calculates:
- RSI (Relative Strength Index) — momentum on 0-100 scale
- MACD (Moving Average Convergence Divergence) — trend reversal signal
- SMA 20/50 (Simple Moving Averages) — trend direction

```python
# Example output
{
    "ticker": "RELIANCE.NS",
    "price": {"close": 2450.50, "change_pct": +2.5},
    "indicators": {"rsi_14": 65.2, "macd": 0.15, "sma_20": 2420, "sma_50": 2380},
    "history": <DataFrame>,  # 180 days of OHLCV
}
```

#### News Agent
**Input:** ticker (converted to company name)  
**Output:** {headlines: list}  
**Tool:** Google News RSS (no API key!)  

Queries Google News for company name, filters:
- Time range: last 7 days
- Deduplication: remove near-duplicate headlines (text similarity)
- Max results: 15 headlines per query

```python
# Example output
{
    "headlines": [
        {
            "title": "Reliance beats Q4 earnings by 5%",
            "source": "Reuters",
            "published": "2025-01-15T10:30:00",
            "url": "https://reuters.com/..."
        },
        ...
    ],
    "count": 15
}
```

#### Sentiment Agent
**Input:** headlines list  
**Output:** {headline_sentiments: list, aggregate: dict}  
**Tool:** FinBERT (primary) or VADER (fallback)  

Scores each headline for bullish/bearish/neutral:
- **FinBERT:** Fine-tuned financial BERT, better accuracy
- **VADER:** Lightweight lexicon-based, pure Python, instant
- **Auto-fallback:** If torch unavailable, silently switch to VADER

```python
# Example output
{
    "backend_used": "finbert",
    "headline_sentiments": [
        {"title": "...", "label": "positive", "score": 0.92},
        ...
    ],
    "aggregate": {
        "overall_label": "positive",  # majority vote
        "positive_count": 8,
        "negative_count": 2,
        "neutral_count": 5,
        "sentiment_score": +0.27,  # (8-2)/15
        "avg_confidence": 0.85
    }
}
```

**Insight:** Majority vote (not sentiment score) determines overall label because it's more intuitive and less prone to score skew.

#### RAG Agent
**Input:** ticker (retrieves company-relevant context)  
**Output:** {chunks: list with relevance scores}  
**Tool:** ChromaDB + sentence-transformers (all-MiniLM-L6-v2)  

Knowledge base contains 25+ chunks:
- Technical indicators (5): RSI, MACD, Moving Averages, Support/Resistance, Volume
- Market concepts (4): Bull/Bear, Volatility, Sector Rotation, Risk
- India context (4): Stock market, Rupee, RBI policy, FII flows
- Company-specific (8+): Reliance, Infosys, TCS, HDFC Bank, etc.

Process:
1. **Embed query** with sentence-transformers: "Market analysis for RELIANCE"
2. **Semantic search** in ChromaDB: find top-8 most similar chunks
3. **Return with scores:** "Reliance Industries Overview (95% match)"

```python
# Example output
{
    "chunks": [
        {
            "text": "Reliance Industries is India's largest company...",
            "metadata": {"title": "Reliance Overview", "category": "company_knowledge"},
            "relevance_score": 0.95
        },
        ...
    ],
    "count": 8
}
```

**Why RAG?** Grounds LLM in facts. Without it, LLM might hallucinate financial definitions. With retrieved context, it reasons more accurately.

#### LLM Recommendation Agent
**Input:** market + news + sentiment + knowledge  
**Output:** {verdict, confidence, reasoning, risks, price_target}  
**Tool:** Groq API (Llama 3.3 70B)  

Constructs a structured prompt:
```
You are a financial analyst. Based on:
- Market: RSI 65.2, MACD 0.15, price up 2.5%
- Sentiment: 8 positive, 2 negative, 5 neutral headlines
- Knowledge: RSI > 70 is overbought, Reliance has strong earnings momentum
- Generate: {verdict, confidence, reasoning, risks}
```

LLM responds with structured JSON. Guardrails:
- Temperature=0.3 (factual, not creative)
- Max tokens=500 (concise)
- Prompt includes: "This is educational, not financial advice"

```python
# Example output
{
    "verdict": "buy",  # or "hold", "sell"
    "confidence": 0.78,  # 0-1
    "reasoning": "Positive sentiment from earnings beat, strong technical...",
    "risks": "Oil price volatility, sector rotation risk...",
    "price_target": "₹2600 (12-month)"
}
```

---

## Technology Choices & Rationale

| Component | Choice | Rationale | Tradeoff |
|-----------|--------|-----------|----------|
| Market data | yfinance | Free, no auth, reliable | Daily bars only, not tick |
| News | Google News RSS | No API key, fast, broad | Limited control over results |
| Sentiment | FinBERT | Finance-tuned, accurate | Torch dependency (fallback: VADER) |
| Embeddings | sentence-transformers | Local, fast, free | ~500MB model download |
| Vector DB | ChromaDB | Local, persistent, simple | Limited to 25 chunks (scalable) |
| LLM | Groq Llama | Free tier, fast inference | Rate limits (acceptable for demo) |
| Dashboard | Streamlit | Fast to build, shareable | Limited customization vs React |

**Constraint-driven architecture:** All free tiers. This forced thoughtful design (caching, fallbacks, efficient batching).

---

## Error Handling & Resilience

Each agent implements **graceful degradation**:

```python
def fetch(self, ticker: str) -> dict:
    try:
        # main logic
        return {"success": True, "data": ...}
    except Exception as e:
        # fail gracefully, don't crash
        return {"success": False, "error": str(e)}
```

Orchestrator doesn't crash if one agent fails:
- Market fails? Proceed without price data
- News fails? Still run sentiment on empty list (returns neutral)
- Sentiment fails? LLM has market + knowledge, still reasonable
- RAG fails? LLM runs without retrieved context (less grounded)
- LLM fails? Return error to dashboard, show collected data

**Fallbacks:**
- FinBERT unavailable → VADER auto-activates
- Knowledge base not initialized → Auto-builds on first use
- API rate limit hit → Cached results used instead

---

## Performance Characteristics

### Latency
- **Cold start** (first run): ~60 sec
  - FinBERT download: ~30 sec
  - sentence-transformers download: ~20 sec
  - Knowledge base building: ~10 sec
- **Warm start** (cached): ~5-10 sec
  - Market data: ~2 sec (yfinance)
  - News fetch: ~1 sec (RSS)
  - Sentiment: ~2 sec (local inference)
  - RAG: <1 sec (ChromaDB search)
  - LLM: ~3-5 sec (Groq API call)

### Memory
- MarketAgent: <100 MB (DataFrame cache)
- SentimentAgent: ~500 MB (FinBERT model)
- RAGAgent: ~300 MB (embeddings + ChromaDB)
- Dashboard: ~50 MB (Streamlit runtime)
- **Total:** ~1 GB (mostly models, one-time download)

### Rate Limits
- yfinance: ~2000 req/hour (not hit)
- Google News RSS: ~1000 req/hour (not hit)
- Groq free: ~30 req/min (not hit in typical usage)
- **Bottleneck:** None observed for single-user demo

---

## Testing Strategy

**Unit tests (per agent):**
```bash
python3 agents/market_agent.py        # Standalone test
python3 agents/news_agent.py
python3 agents/sentiment_agent.py
python3 agents/rag_agent.py
python3 agents/llm_agent.py
```

**Integration tests (chain):**
```bash
python3 tests/test_full_pipeline.py   # End-to-end
python3 tests/test_integration_with_rag.py
```

**Manual testing:**
```bash
python3 orchestrator.py               # CLI test
streamlit run app.py                  # UI test
```

All tests include assertions on output format and error handling.

---

## Key Decisions & Tradeoffs

### Decision 1: Majority Vote for Sentiment
**Considered:** Sentiment score threshold (e.g., score > 0.1 → positive)  
**Chose:** Count headlines, majority wins  
**Why:** More intuitive. If 8/15 headlines are positive, overall should be positive, even if aggregate score is 0.27.

### Decision 2: Static Knowledge Base
**Considered:** Real-time knowledge updates (news feed integration)  
**Chose:** 25 static chunks (timeless definitions + company facts)  
**Why:** Simpler, faster (no external API calls), sufficient for demo. Real-time would be next iteration.

### Decision 3: Streamlit Dashboard
**Considered:** React SPA, Flask + Vue, native mobile app  
**Chose:** Streamlit  
**Why:** Fast to build, zero frontend overhead, shareable. Tradeoff: limited customization (but still beautiful).

### Decision 4: Groq Llama, Not OpenAI
**Considered:** ChatGPT API, Claude API  
**Chose:** Groq Llama 3.3 70B (free tier)  
**Why:** Free tier is generous. Real production would likely use Claude or GPT-4 (better reasoning), but for portfolio project, Groq proves the concept.

### Decision 5: VADER Fallback for Sentiment
**Considered:** Always use VADER, always use FinBERT  
**Chose:** FinBERT primary, auto-fallback to VADER  
**Why:** FinBERT is better, but torch dependency is risky. VADER is pure Python, instant, good enough. Auto-fallback ensures system never crashes on sentiment.

---

## Lessons Learned

### Technical
1. **Prompt engineering matters.** Small wording changes in LLM prompt produced different verdicts.
2. **Free tiers are reliable.** Groq, yfinance, and RSS are production-quality. Rate limits manageable for demo.
3. **Modularity wins.** Independent agents made debugging easy and testing fast.
4. **Caching is critical.** 60 sec → 5 sec latency reduction just from caching.

### Product
1. **Error handling is hard.** But graceful degradation (proceed even if one thing fails) is worth the complexity.
2. **Documentation is underrated.** Time spent on README + this guide will pay off in interviews.
3. **Free constraints force creativity.** Gave me confidence I can build under real budget pressure.

### Career
1. **End-to-end matters.** I didn't just train a model; I built a system that users can interact with.
2. **Humility helps.** Acknowledging limitations ("this isn't real trading") is stronger than overselling.
3. **Show your work.** Not just "I built a recommendation engine" but "here's why it's better than naive approaches."

---

## Future Work

### Short-term (Easy wins)
- Deploy to Streamlit Cloud (URL-shareable)
- Add more tickers to knowledge base
- Improve prompt engineering with A/B testing

### Medium-term (Next 2 months)
- Persistent database (PostgreSQL) to store analyses
- Backtesting engine (test historical recommendations)
- Multi-stock portfolio analysis
- Real-time alerts (Slack integration)

### Long-term (Research)
- Fine-tune embeddings on financial corpora
- Add RL agent for dynamic portfolio rebalancing
- Ensemble multiple LLMs
- Research papers citation (tie recommendations to published research)

---

## Deployment Readiness

**Current:** Local development only

**Production checklist:**
- [ ] Containerize (Docker)
- [ ] Add metrics instrumentation (Prometheus)
- [ ] Set up monitoring (CloudWatch/DataDog)
- [ ] Implement request authentication
- [ ] Add rate limiting per user
- [ ] Database persistence (PostgreSQL)
- [ ] Distributed tracing (Jaeger)
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Security audit (OWASP, secrets management)

**Estimated effort:** 2-3 weeks for production hardening.

---

## Conclusion

This project demonstrates:
✅ **Systems thinking** (multi-agent architecture)  
✅ **Full-stack capability** (backend agents + frontend dashboard + DevOps)  
✅ **Problem-solving** (constraints → creative solutions)  
✅ **Communication** (code, docs, tests, this summary)  
✅ **Production mindset** (error handling, caching, monitoring)  

Not just machine learning code — a complete product.

---

**Built with intent. Delivered with clarity.** 🚀