"""
Integration Test: Chain all agents together (Days 1-6)

Tests the full pipeline:
MarketAgent → gets price + indicators
NewsAgent → gets headlines
SentimentAgent → scores headlines

Run: python3 integration_test.py
"""

import sys
import json
from datetime import datetime

# Import agents (assumes agents/ folder exists)
try:
    from agents.market_agent import MarketAgent
    from agents.news_agent import NewsAgent
    from agents.sentiment_agent import SentimentAgent
except ImportError:
    print("ERROR: Could not import agents. Make sure 'agents/' folder exists with agent files.")
    sys.exit(1)


def run_full_pipeline(ticker: str, company_name: str) -> dict:
    """
    Run the complete pipeline for a stock.
    
    Args:
        ticker: Stock ticker (e.g., 'RELIANCE.NS')
        company_name: Company name (e.g., 'Reliance Industries')
    
    Returns:
        Dict with results from all three agents
    """
    
    print("\n" + "="*80)
    print(f"INTEGRATION TEST: {company_name} ({ticker})")
    print("="*80)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    results = {
        "ticker": ticker,
        "company_name": company_name,
        "timestamp": datetime.now().isoformat(),
        "market": None,
        "news": None,
        "sentiment": None,
        "pipeline_success": False,
        "errors": []
    }
    
    # ========================================================================
    # STAGE 1: Market Agent
    # ========================================================================
    print("📊 STAGE 1: Market Agent (fetching price + indicators...)")
    print("-" * 80)
    
    try:
        market_agent = MarketAgent()
        market_result = market_agent.fetch_market_data(ticker, company_name)
        results["market"] = market_result
        
        if market_result["success"]:
            print(f"✓ Current Price: ₹{market_result['current_price']:.2f}")
            print(f"✓ RSI (14): {market_result['indicators']['rsi']:.2f}")
            print(f"✓ MACD: {market_result['indicators']['macd']:.4f}")
            print(f"✓ Signal: {market_result['indicators']['signal_line']:.4f}")
            print(f"✓ SMA (20): ₹{market_result['indicators']['sma_20']:.2f}")
            print(f"✓ OHLCV data: {len(market_result['data'])} days")
        else:
            error_msg = f"Market Agent failed: {market_result['error']}"
            print(f"✗ {error_msg}")
            results["errors"].append(error_msg)
            return results  # Early exit if market data fails
    
    except Exception as e:
        error_msg = f"Market Agent exception: {str(e)}"
        print(f"✗ {error_msg}")
        results["errors"].append(error_msg)
        return results
    
    print()
    
    # ========================================================================
    # STAGE 2: News Agent
    # ========================================================================
    print("📰 STAGE 2: News Agent (fetching headlines...)")
    print("-" * 80)
    
    try:
        news_agent = NewsAgent()
        news_result = news_agent.fetch_news(ticker, company_name)
        results["news"] = news_result
        
        if news_result["success"]:
            print(f"✓ Headlines fetched: {news_result['count']}")
            if news_result["headlines"]:
                print(f"✓ Date range: {news_result['headlines'][-1]['date'].split('T')[0]} to {news_result['headlines'][0]['date'].split('T')[0]}")
                print("\n  Sample headlines:")
                for i, headline in enumerate(news_result["headlines"][:3], 1):
                    print(f"    {i}. {headline['title'][:70]}...")
                    print(f"       Source: {headline['source']}")
            else:
                print("✓ No headlines found (but query succeeded)")
        else:
            error_msg = f"News Agent failed: {news_result['error']}"
            print(f"✗ {error_msg}")
            results["errors"].append(error_msg)
            return results  # Early exit if no news
    
    except Exception as e:
        error_msg = f"News Agent exception: {str(e)}"
        print(f"✗ {error_msg}")
        results["errors"].append(error_msg)
        return results
    
    print()
    
    # ========================================================================
    # STAGE 3: Sentiment Agent
    # ========================================================================
    print("😊 STAGE 3: Sentiment Agent (scoring headlines...)")
    print("-" * 80)
    
    try:
        sentiment_agent = SentimentAgent()
        sentiment_result = sentiment_agent.score_headlines(news_result["headlines"])
        results["sentiment"] = sentiment_result
        
        if sentiment_result["success"]:
            print(f"✓ Backend: {sentiment_result['backend']}")
            print(f"✓ Overall sentiment: {sentiment_result['overall_label'].upper()}")
            print(f"✓ Sentiment score: {sentiment_result['sentiment_score']:.3f} (range: -1 to +1)")
            print(f"✓ Avg confidence: {sentiment_result['avg_confidence']:.3f}")
            print()
            print("  Breakdown:")
            print(f"    Positive: {sentiment_result['positive_count']}")
            print(f"    Negative: {sentiment_result['negative_count']}")
            print(f"    Neutral: {sentiment_result['neutral_count']}")
        else:
            error_msg = f"Sentiment Agent failed: {sentiment_result['error']}"
            print(f"✗ {error_msg}")
            results["errors"].append(error_msg)
    
    except Exception as e:
        error_msg = f"Sentiment Agent exception: {str(e)}"
        print(f"✗ {error_msg}")
        results["errors"].append(error_msg)
    
    print()
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    print("="*80)
    print("PIPELINE SUMMARY")
    print("="*80)
    
    if results["market"] and results["market"]["success"] and \
       results["news"] and results["news"]["success"] and \
       results["sentiment"] and results["sentiment"]["success"]:
        
        results["pipeline_success"] = True
        print("✓ FULL PIPELINE SUCCESS")
        print()
        print(f"Market: ✓ Price={results['market']['current_price']:.2f}, RSI={results['market']['indicators']['rsi']:.2f}")
        print(f"News: ✓ {results['news']['count']} headlines")
        print(f"Sentiment: ✓ {results['sentiment']['overall_label']} (score={results['sentiment']['sentiment_score']:.3f})")
    else:
        print("✗ PIPELINE INCOMPLETE (See errors above)")
        if results["errors"]:
            print("\nErrors:")
            for error in results["errors"]:
                print(f"  - {error}")
    
    print("="*80)
    
    return results


def main():
    """Run integration test with different tickers."""
    
    # Test tickers
    test_cases = [
        ("RELIANCE.NS", "Reliance Industries"),
        # Uncomment to test more tickers:
        # ("INFY.NS", "Infosys"),
        # ("TCS.NS", "Tata Consultancy Services"),
    ]
    
    all_results = []
    
    for ticker, company_name in test_cases:
        result = run_full_pipeline(ticker, company_name)
        all_results.append(result)
        print("\n")
    
    # Save results to JSON
    output_file = "integration_test_results.json"
    try:
        with open(output_file, "w") as f:
            json.dump(all_results, f, indent=2, default=str)
        print(f"\n✓ Results saved to {output_file}")
    except Exception as e:
        print(f"Warning: Could not save results: {e}")


if __name__ == "__main__":
    main()