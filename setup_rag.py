#!/usr/bin/env python3
"""
RAG Knowledge Base Setup Script

Run this ONCE to build the ChromaDB knowledge base with embeddings.
After this runs, the knowledge base is persisted and can be queried instantly.

Usage:
    python setup_rag.py

This script:
1. Initializes ChromaDB
2. Loads finance knowledge chunks
3. Embeds chunks with sentence-transformers
4. Stores in ChromaDB for fast retrieval
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.rag_agent import RAGAgent

def main():
    print("\n" + "="*80)
    print("RAG KNOWLEDGE BASE SETUP")
    print("="*80)
    
    # Initialize RAG agent
    print("\n[1] Initializing RAG Agent...")
    agent = RAGAgent()
    
    # Check if knowledge base already exists
    if agent.collection and agent.collection.count() > 0:
        print(f"✓ Knowledge base already exists ({agent.collection.count()} chunks)")
        print("\nNo rebuild needed. To force rebuild, delete the 'knowledge_base/chroma_db' folder.")
        return True
    
    # Build knowledge base
    print("\n[2] Building knowledge base...")
    try:
        agent.build_knowledge_base()
        print("✓ Knowledge base built successfully")
    except Exception as e:
        print(f"✗ Failed to build knowledge base: {e}")
        return False
    
    # Verify with test queries
    print("\n[3] Verifying knowledge base with test queries...\n")
    
    test_queries = [
        ("What is RSI?", None),
        ("Tell me about Reliance", "RELIANCE.NS"),
        ("How do RBI rate changes affect stocks?", None),
    ]
    
    for query, ticker in test_queries:
        result = agent.retrieve(query, top_k=2, ticker=ticker)
        if result['success'] and result['count'] > 0:
            print(f"✓ '{query}' → {result['count']} results")
        else:
            print(f"✗ '{query}' → No results")
            return False
    
    print("\n" + "="*80)
    print("SETUP COMPLETE ✓")
    print("="*80)
    print("\nYou can now use the RAG agent in your pipeline:")
    print("  agent = RAGAgent()")
    print("  context = agent.retrieve('Your query', top_k=5)")
    print("\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)