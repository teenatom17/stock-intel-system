"""
RAG Knowledge Agent
===================
Retrieves relevant financial knowledge from ChromaDB to ground the LLM's reasoning.

Days 7-8 implementation.
- Loads knowledge from vector database
- Performs semantic search for relevant context
- Returns top-k chunks ordered by relevance
- Prevents LLM hallucination by grounding in facts
"""

import logging
from typing import Dict, List
import chromadb

from config import EMBEDDING_MODEL, CHROMA_DIR

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGAgent:
    """
    Retrieves relevant financial knowledge from ChromaDB.
    
    The knowledge base includes:
    - Technical indicator definitions (RSI, MACD, SMA, etc.)
    - Market concepts (bull/bear markets, volatility, sectors, etc.)
    - India-specific context (RBI policy, FII flows, rupee impact, etc.)
    - Company-specific knowledge (business models, sensitivities, etc.)
    
    Returns a dict with retrieved context chunks and metadata.
    """
    
    def __init__(self, chroma_dir: str = CHROMA_DIR):
        """
        Initialize RAGAgent by loading ChromaDB.
        
        Args:
            chroma_dir: Path to ChromaDB persistence directory
        """
        self.chroma_dir = chroma_dir
        self.client = None
        self.collection = None
        self._init_chromadb()
    
    def _init_chromadb(self):
        """Initialize ChromaDB client and load/build the knowledge collection."""
        try:
            logger.info(f"Initializing ChromaDB from {self.chroma_dir}...")
            self.client = chromadb.PersistentClient(path=self.chroma_dir)
        
            # Try to get existing collection
            try:
                self.collection = self.client.get_collection(
                    name="finance_knowledge",
                    where={}
                )
                logger.info(f"✓ Loaded existing knowledge base with {self.collection.count()} chunks")
            except Exception as e:
                logger.warning(f"Collection not found: {e}")
                logger.info("Building knowledge base now (one-time, ~1 minute)...")
                # AUTO-BUILD on first use - no need for setup_rag.py
                self.build_knowledge_base()
    
        except Exception as e:
            logger.error(f"ChromaDB initialization failed: {e}")
            raise
 
 
    # Also add this property to check if initialized:
 
    @property
    def is_initialized(self) -> bool:
        """Check if knowledge base is ready to use."""
        return self.collection is not None and self.collection.count() > 0
    
    def build_knowledge_base(self):
        """
        Build the knowledge base: embed all chunks and store in ChromaDB.
        
        This is called once during setup. Subsequent queries use the existing DB.
        """
        try:
            logger.info("Building knowledge base...")
            from knowledge_base.finance_knowledge import get_all_knowledge
            
            # Get all knowledge chunks
            chunks = get_all_knowledge()
            logger.info(f"Loaded {len(chunks)} knowledge chunks")
            
            # Delete existing collection if it exists (rebuild)
            try:
                self.client.delete_collection(name="finance_knowledge")
                logger.info("Deleted existing collection (rebuild)")
            except:
                pass
            
            # Create new collection
            self.collection = self.client.create_collection(
                name="finance_knowledge",
                metadata={"hnsw:space": "cosine"}  # Cosine similarity for embeddings
            )
            
            # Embed and add chunks in batches
            batch_size = 10
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i+batch_size]
                
                # Prepare batch data
                ids = [f"chunk_{j}" for j in range(i, i+len(batch))]
                documents = [
                    f"{c.get('title', 'Unknown')}: {c['content']}"
                    for c in batch
                ]
                metadatas = [
                    {
                        "category": c.get("category", "unknown"),
                        "title": c.get("title", "Unknown"),
                        "ticker": c.get("ticker", "")
                    }
                    for c in batch
                ]
                
                # Add to collection
                self.collection.add(
                    ids=ids,
                    documents=documents,
                    metadatas=metadatas
                )
                logger.info(f"  Embedded batch {i//batch_size + 1}/{(len(chunks)-1)//batch_size + 1}")
            
            logger.info(f"✓ Knowledge base built with {len(chunks)} chunks")
        
        except Exception as e:
            logger.error(f"Failed to build knowledge base: {e}")
            raise
    
    def retrieve(self, query: str, top_k: int = 5, ticker: str = None) -> Dict:
        """
        Retrieve relevant knowledge chunks for a query.
        
        Args:
            query: Search query (e.g., "What does RSI measure?", "Tell me about Reliance")
            top_k: Number of top results to return (default 5)
            ticker: Optional ticker to bias results towards company-specific knowledge
        
        Returns:
            Dict with keys:
            - success: bool
            - query: original query
            - top_k: number requested
            - chunks: list of retrieved chunks with metadata
            - error: error message if success=False, else None
        """
        
        # Ensure collection is loaded
        if self.collection is None:
            return self._error_result(query, top_k, 
                                    "Knowledge base not initialized. Call build_knowledge_base() first.")
        
        try:
            # Build where filter if ticker provided (bias towards company knowledge)
            where_filter = None
            if ticker:
                where_filter = {
                    "$or": [
                        {"ticker": ticker},
                        {"category": {"$ne": "company_knowledge"}}  # Include non-company knowledge too
                    ]
                }
            
            # Query the collection
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k,
                where=where_filter
            )
            
            # Parse results
            chunks = []
            if results and results['documents'] and len(results['documents']) > 0:
                for i, doc in enumerate(results['documents'][0]):
                    chunks.append({
                        "text": doc,
                        "metadata": results['metadatas'][0][i] if results['metadatas'] else {},
                        "distance": results['distances'][0][i] if results['distances'] else 0.0,
                        "relevance_score": 1.0 - (results['distances'][0][i] if results['distances'] else 1.0)  # Convert distance to 0-1 relevance
                    })
            
            logger.info(f"Retrieved {len(chunks)} chunks for query: {query[:50]}...")
            
            return {
                "success": True,
                "query": query,
                "top_k": top_k,
                "ticker": ticker,
                "chunks": chunks,
                "count": len(chunks),
                "error": None
            }
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Retrieval failed: {error_msg}")
            return self._error_result(query, top_k, error_msg)
    
    def retrieve_for_ticker(self, ticker: str, context_type: str = "general") -> Dict:
        """
        Retrieve knowledge relevant to a specific ticker/company.
        
        Args:
            ticker: Stock ticker (e.g., 'RELIANCE.NS', 'INFY.NS')
            context_type: Type of context - 'company' (company-specific), 
                         'indicators' (technical), 'general' (mix of all)
        
        Returns:
            Dict with retrieved company-relevant chunks
        """
        
        if context_type == "company":
            query = f"Key information about {ticker} company business and operations"
        elif context_type == "indicators":
            query = "Technical indicators RSI MACD moving averages trend analysis"
        else:  # general mix
            query = f"Market analysis indicators and information for {ticker}"
        
        return self.retrieve(query, top_k=8, ticker=ticker)
    
    def _error_result(self, query: str, top_k: int, error_msg: str) -> Dict:
        """Helper to build standardized error response."""
        return {
            "success": False,
            "query": query,
            "top_k": top_k,
            "ticker": None,
            "chunks": [],
            "count": 0,
            "error": error_msg
        }


# ============================================================================
# SETUP & TESTING (Run once to build the knowledge base)
# ============================================================================

if __name__ == "__main__":
    agent = RAGAgent()
    
    print("\n" + "="*70)
    print("RAG AGENT SETUP & TEST")
    print("="*70)
    
    # Step 1: Build the knowledge base
    if agent.collection is None or agent.collection.count() == 0:
        print("\n[Step 1] Building knowledge base...")
        agent.build_knowledge_base()
    else:
        print(f"\n[Step 1] Knowledge base already exists with {agent.collection.count()} chunks")
    
    # Step 2: Test retrieval
    print("\n[Step 2] Testing retrieval...\n")
    
    test_queries = [
        "What does RSI measure?",
        "How do interest rates affect banking stocks?",
        "Tell me about Reliance Industries",
    ]
    
    for query in test_queries:
        print(f"Query: {query}")
        result = agent.retrieve(query, top_k=3)
        
        if result['success']:
            print(f"✓ Retrieved {result['count']} chunks:")
            for i, chunk in enumerate(result['chunks'], 1):
                print(f"  {i}. {chunk['metadata'].get('title', 'Unknown')}")
                print(f"     Category: {chunk['metadata'].get('category', 'N/A')}")
                print(f"     Relevance: {chunk['relevance_score']:.1%}")
                print()
        else:
            print(f"✗ Error: {result['error']}\n")
    
    print("="*70)