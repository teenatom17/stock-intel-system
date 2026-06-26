"""
Orchestrator
============
Chains all 5 agents together into a complete end-to-end pipeline.

Pipeline flow:
1. User provides ticker
2. MarketAgent fetches price + indicators
3. NewsAgent fetches headlines
4. SentimentAgent analyzes headlines
5. RAGAgent retrieves relevant knowledge
6. LLMAgent synthesizes everything into verdict

Days 9-10 orchestration.
"""

import logging
from typing import Dict

from agents.market_agent import MarketAgent
from agents.news_agent import NewsAgent
from agents.sentiment_agent import SentimentAgent
from agents.rag_agent import RAGAgent
from agents.llm_agent import LLMRecommendationAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Orchestrator:
    """
    End-to-end pipeline orchestrator.
    
    Coordinates all 5 agents and returns a complete analysis for a stock.
    """
    
    def __init__(self):
        """Initialize all agents."""
        logger.info("Initializing Orchestrator...")
        
        self.market_agent = MarketAgent()
        self.news_agent = NewsAgent()
        self.sentiment_agent = SentimentAgent(backend="finbert")
        self.rag_agent = RAGAgent()
        self.llm_agent = LLMRecommendationAgent()
        
        logger.info("✓ Orchestrator initialized with all 5 agents")
    
    def analyze(self, ticker: str) -> Dict:
        """
        Run complete analysis for a ticker.
        
        Args:
            ticker: Stock ticker (e.g., 'RELIANCE.NS')
        
        Returns:
            Dict containing:
            - ticker: input ticker
            - success: bool indicating if analysis completed
            - market: MarketAgent output
            - news: NewsAgent output
            - sentiment: SentimentAgent output
            - knowledge: RAGAgent output
            - recommendation: LLMAgent output
            - error: error message if any step failed
        """
        
        logger.info(f"\n{'='*80}")
        logger.info(f"ORCHESTRATOR: Analyzing {ticker}")
        logger.info('='*80)
        
        result = {
            "ticker": ticker,
            "success": True,
            "market": None,
            "news": None,
            "sentiment": None,
            "knowledge": None,
            "recommendation": None,
            "error": None
        }
        
        # Step 1: Market data
        logger.info(f"\n[1/5] Fetching market data...")
        try:
            market_result = self.market_agent.fetch(ticker)
            result["market"] = market_result
            if not market_result["success"]:
                logger.warning(f"  ⚠ Market data unavailable: {market_result['error']}")
                # Don't fail — proceed without market data
        except Exception as e:
            logger.error(f"  ✗ Market data failed: {e}")
            result["market"] = {"success": False, "error": str(e)}
        
        # Step 2: News
        logger.info(f"[2/5] Fetching news headlines...")
        try:
            news_result = self.news_agent.fetch(ticker)
            result["news"] = news_result
            if not news_result["success"]:
                logger.warning(f"  ⚠ News fetch failed: {news_result['error']}")
        except Exception as e:
            logger.error(f"  ✗ News fetch failed: {e}")
            result["news"] = {"success": False, "error": str(e)}
            result["success"] = False
            result["error"] = str(e)
            return result
        
        # Step 3: Sentiment
        logger.info(f"[3/5] Analyzing sentiment...")
        try:
            sentiment_result = self.sentiment_agent.analyze(news_result.get("headlines", []))
            result["sentiment"] = sentiment_result
            if not sentiment_result["success"]:
                logger.warning(f"  ⚠ Sentiment analysis failed: {sentiment_result['error']}")
        except Exception as e:
            logger.error(f"  ✗ Sentiment analysis failed: {e}")
            result["sentiment"] = {"success": False, "error": str(e)}
        
        # Step 4: RAG Knowledge
        logger.info(f"[4/5] Retrieving knowledge context...")
        try:
            knowledge_result = self.rag_agent.retrieve_for_ticker(ticker)
            result["knowledge"] = knowledge_result
            if not knowledge_result["success"]:
                logger.warning(f"  ⚠ Knowledge retrieval failed: {knowledge_result['error']}")
        except Exception as e:
            logger.error(f"  ✗ Knowledge retrieval failed: {e}")
            result["knowledge"] = {"success": False, "error": str(e)}
        
        # Step 5: LLM Recommendation (final synthesis)
        logger.info(f"[5/5] Generating LLM recommendation...")
        try:
            # Only call LLM if we have at least news + sentiment
            if news_result.get("success") and sentiment_result.get("success"):
                llm_result = self.llm_agent.recommend(
                    ticker,
                    result.get("market", {}),
                    result.get("sentiment", {}),
                    result.get("knowledge", {})
                )
                result["recommendation"] = llm_result
                if not llm_result["success"]:
                    logger.warning(f"  ⚠ LLM recommendation failed: {llm_result['error']}")
            else:
                logger.warning("  ⚠ Skipping LLM (need news + sentiment data)")
        except Exception as e:
            logger.error(f"  ✗ LLM recommendation failed: {e}")
            result["recommendation"] = {"success": False, "error": str(e)}
        
        logger.info(f"\n{'='*80}")
        logger.info(f"ANALYSIS COMPLETE")
        logger.info('='*80)
        
        return result
    
    def print_summary(self, result: Dict):
        """Pretty-print the analysis summary."""
        
        print(f"\n{'='*80}")
        print(f"STOCK ANALYSIS SUMMARY: {result['ticker']}")
        print('='*80)
        
        # Market summary
        if result["market"] and result["market"].get("success"):
            m = result["market"]
            p = m.get("price", {})
            i = m.get("indicators", {})
            print(f"\nMARKET DATA:")
            print(f"  Price: ₹{p.get('close', 'N/A')} ({p.get('change_pct', 'N/A')}%)")
            print(f"  RSI: {i.get('rsi_14', 'N/A')} | MACD: {i.get('macd', 'N/A')}")
            print(f"  SMA20: ₹{i.get('sma_20', 'N/A')} | SMA50: ₹{i.get('sma_50', 'N/A')}")
        
        # News summary
        if result["news"] and result["news"].get("success"):
            print(f"\nNEWS:")
            print(f"  Headlines fetched: {result['news'].get('count', 0)}")
        
        # Sentiment summary
        if result["sentiment"] and result["sentiment"].get("success"):
            agg = result["sentiment"].get("aggregate", {})
            print(f"\nSENTIMENT ANALYSIS:")
            print(f"  Overall: {agg.get('overall_label', 'N/A').upper()}")
            print(f"  Score: {agg.get('sentiment_score', 0):.2f}")
            print(f"  Breakdown: {agg.get('positive_count', 0)} pos | "
                  f"{agg.get('negative_count', 0)} neg | {agg.get('neutral_count', 0)} neu")
        
        # Knowledge summary
        if result["knowledge"] and result["knowledge"].get("success"):
            print(f"\nKNOWLEDGE CONTEXT:")
            print(f"  Chunks retrieved: {result['knowledge'].get('count', 0)}")
        
        # Recommendation summary (MAIN VERDICT)
        if result["recommendation"] and result["recommendation"].get("success"):
            rec = result["recommendation"]
            print(f"\n{'─'*80}")
            print(f"INVESTMENT RECOMMENDATION:")
            print(f"{'─'*80}")
            verdict = rec.get("verdict", "hold").upper()
            conf = rec.get("confidence", 0)
            
            # Color-code verdict
            if verdict == "BUY":
                symbol = "📈"
            elif verdict == "SELL":
                symbol = "📉"
            else:
                symbol = "➡️ "
            
            print(f"{symbol} {verdict} | Confidence: {conf:.0%}")
            print(f"\nReasoning:")
            print(f"  {rec.get('reasoning', 'N/A')}")
            if rec.get('risks'):
                print(f"\nRisks:")
                print(f"  {rec.get('risks', 'N/A')}")
            if rec.get('price_target'):
                print(f"\nPrice Target:")
                print(f"  {rec.get('price_target', 'N/A')}")
        
        print(f"\n{'='*80}\n")


# ============================================================================
# TESTING (Run the full pipeline)
# ============================================================================

if __name__ == "__main__":
    orchestrator = Orchestrator()
    
    # Analyze a ticker
    result = orchestrator.analyze("RELIANCE.NS")
    
    # Print summary
    orchestrator.print_summary(result)