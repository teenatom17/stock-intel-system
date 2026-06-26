"""
Static finance knowledge base for RAG.

This file contains the core financial concepts, technical indicators,
and company-specific facts that will be embedded and stored in ChromaDB.
"""

# Technical Indicators & Market Concepts
TECHNICAL_INDICATORS = [
    {
        "title": "RSI (Relative Strength Index)",
        "content": "RSI measures momentum on a 0-100 scale. Values above 70 indicate overbought conditions (potential pullback), below 30 indicate oversold (potential rebound). RSI is calculated using average gains and losses over the last 14 periods. Readings around 50 indicate neutral momentum. RSI divergences (price makes new high but RSI doesn't) often signal reversals."
    },
    {
        "title": "MACD (Moving Average Convergence Divergence)",
        "content": "MACD is a trend-following momentum indicator showing the relationship between two moving averages. It consists of the MACD line (12-day EMA minus 26-day EMA), signal line (9-day EMA of MACD), and histogram. Bullish signals occur when MACD crosses above the signal line. MACD above zero suggests uptrend, below zero suggests downtrend."
    },
    {
        "title": "Moving Averages (SMA)",
        "content": "Simple Moving Averages smooth price data to identify trends. The 20-day SMA is short-term trend, 50-day SMA is intermediate trend, 200-day SMA is long-term trend. Price above moving averages suggests uptrend, below suggests downtrend. SMA crossovers (e.g. 20-day crossing above 50-day) are bullish signals. Golden Cross (50-day above 200-day) is a major bullish signal."
    },
    {
        "title": "Support and Resistance",
        "content": "Support is a price level where buying interest is expected to be strong enough to prevent further declines. Resistance is a price level where selling interest is expected to be strong enough to prevent further increases. When support breaks, it can become resistance. Volume at these levels matters — high-volume moves through resistance are more significant."
    },
    {
        "title": "Volume Analysis",
        "content": "Volume indicates the strength of a move. High volume on price increases suggests strong buying interest (bullish). High volume on price decreases suggests strong selling interest (bearish). Low volume on a move suggests weakness — may be prone to reversal. Volume should ideally increase on breakouts through support/resistance levels."
    }
]

# Market & Economic Context
MARKET_CONCEPTS = [
    {
        "title": "Bull Market vs Bear Market",
        "content": "A bull market is characterized by rising prices, investor confidence, and economic strength. Bull markets are typically driven by economic growth, low interest rates, and positive sentiment. A bear market features declining prices, investor pessimism, and economic weakness. Bear markets are typically triggered by recession fears, high interest rates, or major negative events. Market psychology shifts from greed to fear."
    },
    {
        "title": "Volatility and Market Risk",
        "content": "Volatility measures the magnitude and frequency of price swings. High volatility (large swings) increases both upside and downside risk. Low volatility (small swings) suggests a stable price range. Volatility often increases during uncertain times (earnings, Fed decisions, macroeconomic shocks). High-growth stocks tend to have higher volatility than mature/defensive stocks."
    },
    {
        "title": "Sector Rotation",
        "content": "Different stock sectors perform differently depending on economic conditions. Defensive sectors (utilities, consumer staples, healthcare) perform well in downturns. Cyclical sectors (industrials, technology, consumer discretionary) perform well in expansions. Energy and materials are sensitive to commodity prices. Sector rotation is driven by interest rates, inflation expectations, and growth outlook."
    },
    {
        "title": "Risk vs Reward",
        "content": "Higher potential returns come with higher risk. Conservative investors prioritize capital preservation and dividends. Aggressive investors seek capital appreciation. A diversified portfolio balances risk across multiple holdings. Risk tolerance depends on time horizon, financial goals, and personal circumstances. Younger investors can typically tolerate more volatility than those near retirement."
    }
]

# Indian Market & Economy
INDIA_MARKET_CONTEXT = [
    {
        "title": "Indian Stock Market Characteristics",
        "content": "The National Stock Exchange (NSE) is India's primary stock exchange. Key indices include Nifty 50 (top 50 large-cap stocks) and Sensex (top 30 large-cap stocks). The Indian market is driven by monsoon seasons (impact on agriculture and power), government policy changes, and corporate earnings. Foreign institutional investors (FIIs) have significant influence on market volatility."
    },
    {
        "title": "Rupee Impact on Exports",
        "content": "A weaker Indian rupee (more rupees per dollar) makes exports cheaper and more competitive globally. IT and pharmaceutical companies benefit from rupee depreciation. A stronger rupee reduces export competitiveness. Import costs rise with rupee weakness. Indian companies with significant overseas revenue are sensitive to currency movements."
    },
    {
        "title": "RBI Monetary Policy",
        "content": "The Reserve Bank of India (RBI) sets interest rates and monetary policy. Rate cuts reduce borrowing costs and stimulate growth (bullish for equities). Rate hikes combat inflation but increase borrowing costs and slow growth (bearish for equities). RBI inflation targets are typically 4% (with 2% tolerance band). Policy decisions are made every 6 weeks."
    },
    {
        "title": "FII Flows & Capital Flows",
        "content": "Foreign Institutional Investors (FIIs) and Foreign Direct Investment (FDI) significantly impact Indian markets. FII inflows typically lead to rupee appreciation and stock rallies. FII outflows (often triggered by US rate hikes or global risk-off sentiment) can cause sharp declines. India's current account deficit and forex reserves also affect currency and market stability."
    }
]

# Company-Specific Knowledge
COMPANY_KNOWLEDGE = {
    "RELIANCE.NS": [
        {
            "title": "Reliance Industries Overview",
            "content": "Reliance Industries is India's largest company by market cap. Core businesses: petrochemicals, oil & gas exploration/refining, retail (Jio and Ajio), telecom (Jio 4G/5G). Key revenue drivers: crude oil prices, telecom subscriber growth, and retail expansion. Strong dividend payer with focus on capital efficiency."
        },
        {
            "title": "Reliance Oil & Gas Sensitivity",
            "content": "Reliance's profitability is highly sensitive to crude oil prices. Rising oil prices increase exploration/refining margins but also input costs. Falling oil prices reduce revenue but improve downstream margins. Geopolitical events affecting oil supply (OPEC decisions, Middle East conflicts) directly impact stock. Brent crude and natural gas prices are key monitors."
        },
        {
            "title": "Reliance Jio Growth Story",
            "content": "Jio disrupted Indian telecom with ultra-low prices and high-speed 4G. Subscriber base crossed 500M. Jio is driving telecom segment growth and bundled services revenue. 5G rollout is underway and expected to drive ARPU (average revenue per user) expansion. Jio is competing aggressively with Airtel and Vodafone."
        }
    ],
    "INFY.NS": [
        {
            "title": "Infosys Overview",
            "content": "Infosys is a leading IT services company providing consulting, technology, and outsourcing services. Major client concentrations in US (55% of revenue) and Europe. Services include digital transformation, cloud migration, AI/ML. Affected by US economic cycles, client spending patterns, and tech industry demand."
        },
        {
            "title": "IT Services Cycle Sensitivity",
            "content": "IT services companies thrive when client companies invest in digital transformation and IT infrastructure. Weakening US economy reduces client spending. Rising dollar increases rupee conversion gains for Indian IT firms (positive). Onshore/offshore cost dynamics affect margins. Visa policy changes impact staffing and profitability."
        }
    ],
    "TCS.NS": [
        {
            "title": "Tata Consultancy Services Overview",
            "content": "TCS is India's largest IT services company by revenue. Major sectors: BFSI (banking), retail, healthcare, manufacturing. Diversified client base reduces single-client risk. Strong brand and long-term client relationships. Recent focus on AI, cloud, and digital platforms."
        }
    ],
    "HDFCBANK.NS": [
        {
            "title": "HDFC Bank Overview",
            "content": "HDFC Bank is India's leading private sector bank. Core business: consumer banking, corporate lending, investment banking. Profitability driven by net interest margins (loan rates minus deposit rates), credit quality, and fee income. Asset quality (NPL ratio) is critical — rising non-performing loans reduce profitability."
        },
        {
            "title": "Banking Sector Dynamics",
            "content": "Bank profitability improves when interest rate spreads widen (RBI rate hikes make lending more profitable). Credit growth from rising corporate/consumer lending drives revenue. Low NPL (non-performing loan) ratios indicate good asset quality. Deposit growth funds lending expansion. Regulatory capital requirements constrain dividend payouts."
        }
    ]
}

def get_all_knowledge() -> list[dict]:
    """Retrieve all knowledge chunks for embedding."""
    chunks = []
    
    # Add technical indicators
    for chunk in TECHNICAL_INDICATORS:
        chunks.append({
            "category": "technical_indicator",
            "title": chunk["title"],
            "content": chunk["content"]
        })
    
    # Add market concepts
    for chunk in MARKET_CONCEPTS:
        chunks.append({
            "category": "market_concept",
            "title": chunk["title"],
            "content": chunk["content"]
        })
    
    # Add India-specific context
    for chunk in INDIA_MARKET_CONTEXT:
        chunks.append({
            "category": "india_context",
            "title": chunk["title"],
            "content": chunk["content"]
        })
    
    # Add company-specific knowledge
    for ticker, company_chunks in COMPANY_KNOWLEDGE.items():
        for chunk in company_chunks:
            chunks.append({
                "category": "company_knowledge",
                "ticker": ticker,
                "title": chunk["title"],
                "content": chunk["content"]
            })
    
    return chunks


if __name__ == "__main__":
    # Quick test: show how many chunks we have
    all_chunks = get_all_knowledge()
    print(f"Total knowledge chunks: {len(all_chunks)}")
    print(f"\nBreakdown by category:")
    for cat in ["technical_indicator", "market_concept", "india_context", "company_knowledge"]:
        count = sum(1 for c in all_chunks if c.get("category") == cat)
        print(f"  {cat}: {count}")