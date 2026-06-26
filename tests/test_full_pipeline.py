"""
Final Integration Test: Complete End-to-End Pipeline

Tests all agents working together:
1. Market Agent (price + indicators)
2. News Agent (headlines)
3. Sentiment Agent (bullish/bearish)
4. RAG Agent (knowledge context)
5. LLM Agent (final recommendation)

Run: python3 tests/test_full_pipeline.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator import Orchestrator


def main():
    print("\n" + "="*80)
    print("FINAL INTEGRATION TEST: Complete End-to-End Pipeline")
    print("="*80)
    
    try:
        # Initialize orchestrator
        print("\n[SETUP] Initializing orchestrator...")
        orchestrator = Orchestrator()
        print("✓ All 5 agents loaded and ready")
        
        # Test ticker
        ticker = "RELIANCE.NS"
        
        # Run complete analysis
        print(f"\n[ANALYSIS] Running complete analysis for {ticker}...")
        print("(This may take 30-60 seconds on first run)\n")
        
        result = orchestrator.analyze(ticker)
        
        # Print summary
        if result["success"]:
            orchestrator.print_summary(result)
            
            # Verify all components worked
            print("[VERIFICATION]")
            checks = [
                ("Market Data", result["market"] and result["market"].get("success")),
                ("News Headlines", result["news"] and result["news"].get("success")),
                ("Sentiment Analysis", result["sentiment"] and result["sentiment"].get("success")),
                ("Knowledge Retrieval", result["knowledge"] and result["knowledge"].get("success")),
                ("LLM Recommendation", result["recommendation"] and result["recommendation"].get("success")),
            ]
            
            all_ok = True
            for check_name, check_result in checks:
                status = "✓" if check_result else "⚠"
                print(f"  {status} {check_name}")
                if not check_result:
                    all_ok = False
            
            print("\n" + "="*80)
            if all_ok:
                print("PIPELINE COMPLETE ✓ All components working!")
            else:
                print("PIPELINE COMPLETE (partial) Some components had issues")
            print("="*80 + "\n")
            
            return all_ok
        else:
            print(f"✗ Analysis failed: {result['error']}")
            return False
    
    except Exception as e:
        print(f"\n❌ TEST FAILED")
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)