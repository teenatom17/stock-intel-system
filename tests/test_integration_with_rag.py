"""
Integration Test: News → Sentiment → RAG Pipeline

Tests all three agents working together:
1. NewsAgent fetches headlines
2. SentimentAgent scores them
3. RAGAgent retrieves relevant knowledge context

Run: python3 tests/test_integration_with_rag.py
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import agents and config
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.news_agent import NewsAgent
from agents.sentiment_agent import SentimentAgent
from agents.rag_agent import RAGAgent


def main():
    print("\n" + "="*80)
    print("INTEGRATION TEST: News → Sentiment → RAG Pipeline")
    print("="*80)
    
    ticker = "RELIANCE.NS"
    
    # ===== STEP 1: News Agent =====
    print(f"\n[STEP 1] Fetching news for {ticker}...")
    print("-" * 80)
    
    news_agent = NewsAgent()
    news_result = news_agent.fetch(ticker)
    
    print(f"✓ News fetch success: {news_result['success']}")
    print(f"  Company: {news_result['company_name']}")
    print(f"  Headlines fetched: {news_result['count']}")
    
    if not news_result['success']:
        print(f"  ERROR: {news_result['error']}")
        return False
    
    if news_result['count'] == 0:
        print(f"  WARNING: No headlines found for {ticker}")
        print("  (This is OK for demo purposes)")
    else:
        print(f"\n  Sample headlines (first 2):")
        for i, h in enumerate(news_result['headlines'][:2], 1):
            print(f"    {i}. {h['title'][:60]}...")
    
    # ===== STEP 2: Sentiment Agent =====
    print(f"\n[STEP 2] Analyzing sentiment of {news_result['count']} headlines...")
    print("-" * 80)
    
    sentiment_agent = SentimentAgent(backend="finbert")
    sentiment_result = sentiment_agent.analyze(news_result['headlines'])
    
    print(f"✓ Sentiment analysis success: {sentiment_result['success']}")
    print(f"  Backend used: {sentiment_result['backend_used']}")
    
    if not sentiment_result['success']:
        print(f"  ERROR: {sentiment_result['error']}")
        return False
    
    # Show aggregate sentiment
    agg = sentiment_result['aggregate']
    print(f"\n  Aggregate Sentiment:")
    print(f"    Overall label: {agg['overall_label']}")
    print(f"    Sentiment score: {agg['sentiment_score']:.3f} (range: -1 to +1)")
    print(f"    Avg confidence: {agg['avg_confidence']:.3f}")
    print(f"    Breakdown: {agg['positive_count']} positive, "
          f"{agg['negative_count']} negative, {agg['neutral_count']} neutral")
    
    # ===== STEP 3: RAG Agent =====
    print(f"\n[STEP 3] Retrieving knowledge context...")
    print("-" * 80)
    
    rag_agent = RAGAgent()
    
    # Check if knowledge base is initialized
    if rag_agent.collection is None or rag_agent.collection.count() == 0:
        print("⚠ Knowledge base not initialized. Building now...")
        try:
            rag_agent.build_knowledge_base()
            print("✓ Knowledge base built successfully")
        except Exception as e:
            print(f"✗ Failed to build knowledge base: {e}")
            print("  (Run 'python setup_rag.py' to initialize)")
            # Don't fail — RAG is optional for this demo
    else:
        print(f"✓ Knowledge base loaded ({rag_agent.collection.count()} chunks)")
    
    # Retrieve context for the ticker
    print(f"\n  Retrieving context for {news_result['company_name']}...")
    rag_result = rag_agent.retrieve_for_ticker(ticker, context_type="general")
    
    if rag_result['success']:
        print(f"✓ Retrieved {rag_result['count']} knowledge chunks")
        print(f"\n  Top knowledge chunks:")
        for i, chunk in enumerate(rag_result['chunks'][:3], 1):
            title = chunk['metadata'].get('title', 'Unknown')
            relevance = chunk['relevance_score']
            print(f"    {i}. {title} (relevance: {relevance:.1%})")
    else:
        print(f"✗ Retrieval failed: {rag_result['error']}")
    
    # ===== SUMMARY =====
    print("\n" + "="*80)
    print("PIPELINE COMPLETE ✓")
    print("="*80)
    print(f"\nPipeline Summary:")
    print(f"  Ticker: {ticker}")
    print(f"  Company: {news_result['company_name']}")
    print(f"  Headlines analyzed: {news_result['count']}")
    print(f"  Sentiment verdict: {agg['overall_label'].upper()}")
    print(f"  Confidence: {agg['avg_confidence']:.1%}")
    
    if rag_result['success']:
        print(f"  Knowledge context retrieved: {rag_result['count']} chunks")
    
    print("\nNext steps (Days 9-10):")
    print("  → Feed all this context (market + news + sentiment + knowledge)")
    print("  → Into the LLM Recommendation Agent (via Groq API)")
    print("  → Get structured investment verdict")
    print("\n")
    
    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ INTEGRATION TEST FAILED")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)