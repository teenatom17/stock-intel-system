"""
LLM Recommendation Agent
========================
Synthesizes market data, news sentiment, and knowledge into a structured investment verdict.

Days 9-10 implementation.
- Takes output from all previous agents (Market, News, Sentiment, RAG)
- Constructs a prompt grounding reasoning in retrieved knowledge
- Calls Groq API (free tier, Llama 3.3 70B) for LLM synthesis
- Returns structured verdict: {buy/hold/sell, confidence, reasoning, risks, price_target}
"""

import json
import logging
from typing import Dict, Optional
import os
from dotenv import load_dotenv

try:
    from groq import Groq
except ImportError:
    Groq = None

from config import GROQ_MODEL

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables from .env
load_dotenv()


class LLMRecommendationAgent:
    """
    Synthesizes all agent outputs into a structured investment recommendation.
    
    Uses Groq API (free tier, Llama 3.3 70B) to reason about:
    - Technical indicators (RSI, MACD, SMA)
    - Sentiment analysis (headline bullishness)
    - Company-specific factors (from RAG knowledge)
    - Market context (from RAG knowledge)
    
    Returns structured JSON: {verdict, confidence, reasoning, risks, price_target}
    """
    
    def __init__(self, groq_api_key: Optional[str] = None):
        """
        Initialize LLM agent with Groq API.
        
        Args:
            groq_api_key: Groq API key (defaults to GROQ_API_KEY env var)
        """
        self.api_key = groq_api_key or os.getenv("GROQ_API_KEY")
        self.model = GROQ_MODEL
        self.client = None
        self._init_groq()
    
    def _init_groq(self):
        """Initialize Groq client."""
        if not self.api_key:
            logger.error("GROQ_API_KEY not found in environment or parameter")
            raise ValueError(
                "GROQ_API_KEY not set. Please:\n"
                "1. Get key from https://console.groq.com/keys\n"
                "2. Add to .env file: GROQ_API_KEY=your_key_here\n"
                "3. Or set env var: export GROQ_API_KEY=your_key"
            )
        
        if Groq is None:
            raise ImportError("Groq library not installed. Run: pip install groq --break-system-packages")
        
        try:
            self.client = Groq(api_key=self.api_key)
            logger.info(f"✓ Groq client initialized (model: {self.model})")
        except Exception as e:
            logger.error(f"Failed to initialize Groq: {e}")
            raise
    
    def recommend(self, ticker: str, market_data: Dict, sentiment_data: Dict, 
                rag_context: Dict) -> Dict:
        """
        Generate investment recommendation by synthesizing all agent outputs.
    
        Args:
            ticker: Stock ticker (e.g., 'RELIANCE.NS')
            market_data: Output from MarketAgent (price, indicators)
            sentiment_data: Output from SentimentAgent (overall_label, sentiment_score)
            rag_context: Output from RAGAgent (retrieved knowledge chunks)
    
        Returns:
            Dict with keys:
            - success: bool
            - ticker: stock ticker
            - verdict: "buy", "hold", or "sell"
            - confidence: 0-1 confidence score
            - reasoning: detailed explanation
            - risks: key risks to monitor
            - price_target: 12-month target (optional)
            - error: error message if success=False
        """
    
        if not self.client:
            return self._error_result(ticker, "Groq client not initialized")
    
        try:
            # Build prompt from all context
            prompt = self._build_prompt(ticker, market_data, sentiment_data, rag_context)
        
            logger.info(f"Calling Groq API for {ticker}...")
        
            # FIXED: Use correct Groq SDK API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                max_tokens=500
            )
        
            # Parse response
            response_text = response.choices[0].message.content
            logger.debug(f"Raw Groq response: {response_text}")
        
            # Extract JSON from response
            try:
                verdict_json = json.loads(response_text)
            except json.JSONDecodeError:
                # If response isn't pure JSON, try to extract it
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    verdict_json = json.loads(json_match.group())
                else:
                    raise ValueError("Could not parse JSON from response")
        
            # Validate required fields
            required_fields = ["verdict", "confidence", "reasoning"]
            for field in required_fields:
                if field not in verdict_json:
                    verdict_json[field] = "N/A"
        
            # Ensure verdict is valid
            if verdict_json.get("verdict", "").lower() not in ["buy", "hold", "sell"]:
                verdict_json["verdict"] = "hold"
        
            logger.info(f"✓ Recommendation generated: {verdict_json['verdict'].upper()}")
        
            return {
                "success": True,
                "ticker": ticker,
                "verdict": verdict_json.get("verdict", "hold").lower(),
                "confidence": float(verdict_json.get("confidence", 0.5)),
                "reasoning": verdict_json.get("reasoning", ""),
                "risks": verdict_json.get("risks", ""),
                "price_target": verdict_json.get("price_target", ""),
                "error": None
            }
    
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Recommendation generation failed: {error_msg}")
            return self._error_result(ticker, error_msg)

    def _build_prompt(self, ticker: str, market_data: Dict, sentiment_data: Dict, 
                     rag_context: Dict) -> str:
        """Construct the prompt for the LLM with all relevant context."""
        
        # Extract market indicators
        price = market_data.get("price", {})
        indicators = market_data.get("indicators", {})
        
        # Extract sentiment
        sentiment = sentiment_data.get("aggregate", {})
        
        # Extract knowledge context
        knowledge_chunks = rag_context.get("chunks", [])
        knowledge_text = "\n".join([
            f"- {c['metadata'].get('title', 'Unknown')}: {c['text'][:150]}..."
            for c in knowledge_chunks[:3]  # Top 3 chunks
        ])
        
        prompt = f"""You are an expert financial analyst. Based on the following market data, sentiment analysis, and financial knowledge, provide an investment recommendation for {ticker}.

MARKET DATA:
- Current Price: ₹{price.get('close', 'N/A')}
- 24h Change: {price.get('change_pct', 'N/A')}%
- RSI (14): {indicators.get('rsi_14', 'N/A')}
- MACD: {indicators.get('macd', 'N/A')}
- SMA 20: ₹{indicators.get('sma_20', 'N/A')}
- SMA 50: ₹{indicators.get('sma_50', 'N/A')}

SENTIMENT ANALYSIS:
- Overall Sentiment: {sentiment.get('overall_label', 'neutral').upper()}
- Sentiment Score: {sentiment.get('sentiment_score', 0):.2f} (range: -1 to +1)
- Positive Headlines: {sentiment.get('positive_count', 0)}
- Negative Headlines: {sentiment.get('negative_count', 0)}
- Neutral Headlines: {sentiment.get('neutral_count', 0)}

RELEVANT KNOWLEDGE:
{knowledge_text}

DISCLAIMER: This is educational analysis only, not financial advice. Always consult with a qualified financial advisor before making investment decisions.

Based on this context, provide your assessment in the following JSON format:
{{
    "verdict": "buy" | "hold" | "sell",
    "confidence": 0.0-1.0,
    "reasoning": "Brief explanation of the verdict based on the data above",
    "risks": "Key risks to monitor",
    "price_target": "12-month price target (if applicable)"
}}

Key analysis points to consider:
1. RSI > 70 = overbought (bearish), RSI < 30 = oversold (bullish)
2. Price vs moving averages: above SMA50 = uptrend, below = downtrend
3. Sentiment score: positive sentiment supports bullish case, negative supports bearish
4. Company-specific factors from the knowledge base
5. Current market conditions and economic outlook

Respond ONLY with valid JSON, no additional text."""
        
        return prompt
    
    def _error_result(self, ticker: str, error_msg: str) -> Dict:
        """Helper to build standardized error response."""
        return {
            "success": False,
            "ticker": ticker,
            "verdict": None,
            "confidence": 0.0,
            "reasoning": "",
            "risks": "",
            "price_target": "",
            "error": error_msg
        }


# ============================================================================
# TESTING (Standalone test with mock data)
# ============================================================================

if __name__ == "__main__":
    # Mock data for testing
    mock_market = {
        "ticker": "RELIANCE.NS",
        "success": True,
        "price": {
            "close": 2450.50,
            "change_pct": 2.5,
        },
        "indicators": {
            "rsi_14": 65.2,
            "macd": 0.15,
            "sma_20": 2420.0,
            "sma_50": 2380.0,
        }
    }
    
    mock_sentiment = {
        "success": True,
        "aggregate": {
            "overall_label": "positive",
            "positive_count": 8,
            "negative_count": 2,
            "neutral_count": 5,
            "sentiment_score": 0.27,
            "avg_confidence": 0.85
        }
    }
    
    mock_rag = {
        "success": True,
        "chunks": [
            {
                "metadata": {"title": "Reliance Industries Overview"},
                "text": "Reliance is India's largest company with core businesses in petrochemicals, oil & gas, retail, and telecom..."
            },
            {
                "metadata": {"title": "RSI Technical Analysis"},
                "text": "RSI above 70 indicates overbought conditions suggesting potential pullback or consolidation..."
            },
        ]
    }
    
    print("\n" + "="*70)
    print("LLM RECOMMENDATION AGENT TEST")
    print("="*70)
    
    try:
        agent = LLMRecommendationAgent()
        
        print("\nGenerating recommendation for RELIANCE.NS...")
        result = agent.recommend("RELIANCE.NS", mock_market, mock_sentiment, mock_rag)
        
        if result["success"]:
            print("\n✓ Recommendation generated successfully!\n")
            print(f"Ticker: {result['ticker']}")
            print(f"Verdict: {result['verdict'].upper()}")
            print(f"Confidence: {result['confidence']:.1%}")
            print(f"Reasoning: {result['reasoning']}")
            print(f"Risks: {result['risks']}")
            if result['price_target']:
                print(f"Price Target: {result['price_target']}")
        else:
            print(f"\n✗ Error: {result['error']}")
    
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    print("\n" + "="*70)