"""
SentimentAgent: Score financial headlines for sentiment (bullish/bearish/neutral).

Days 5-6 implementation.
- Primary: FinBERT (finance-tuned, from HuggingFace Transformers)
- Fallback: VADER (lightweight, pure Python, no torch needed)
- Computes aggregate sentiment across all headlines
- Graceful error handling with auto-fallback
"""

import logging
from typing import Dict, List
import warnings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Suppress transformers warnings if not available
warnings.filterwarnings("ignore")


class SentimentAgent:
    """
    Scores financial headlines for sentiment (positive/negative/neutral).
    
    Returns a dict with keys:
    - backend_used: which backend was used ("finbert" or "vader")
    - success: bool indicating if sentiment analysis succeeded
    - headline_sentiments: list of dicts with per-headline scores
    - aggregate: dict with overall sentiment metrics
    - error: error message if success=False, else None
    """
    
    def __init__(self, backend: str = "finbert"):
        """
        Initialize SentimentAgent with a preferred backend.
        
        Args:
            backend: "finbert" (default, preferred) or "vader" (lightweight)
                    If finbert fails to load, automatically falls back to vader.
        """
        self.preferred_backend = backend
        self.backend = None  # Will be set when needed
        self.finbert_pipeline = None
        self.vader_analyzer = None
        self._init_sentiment_backend()
    
    def _init_sentiment_backend(self):
        """
        Initialize sentiment analysis backend.
        Priority: FinBERT → VADER fallback
        """
        
        # Try FinBERT first
        if self.preferred_backend == "finbert":
            try:
                logger.info("Loading FinBERT model...")
                from transformers import pipeline
                self.finbert_pipeline = pipeline(
                    "sentiment-analysis",
                    model="ProsusAI/finbert",
                    device=-1  # CPU by default; use device=0 for GPU
                )
                self.backend = "finbert"
                logger.info("✓ FinBERT loaded successfully")
                return
            except Exception as e:
                logger.warning(f"FinBERT initialization failed: {e}")
                logger.info("Falling back to VADER...")
        
        # Fallback to VADER
        try:
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
            
            self.vader_analyzer = SentimentIntensityAnalyzer()
            self.backend = "vader"
            logger.info("✓ VADER loaded successfully")
        except Exception as e:
            logger.error(f"Both FinBERT and VADER failed to load: {e}")
            self.backend = None
    
    def analyze(self, headlines: List[Dict]) -> Dict:
        """
        Score a list of headlines for sentiment.
        
        Args:
            headlines: List of headline dicts with 'title' key
                      (Typically output from NewsAgent)
        
        Returns:
            Dict with keys:
            - backend_used: str ("finbert" or "vader")
            - success: bool
            - headline_sentiments: list of dicts with title, label, score
            - aggregate: dict with counts, overall_label, sentiment_score, avg_confidence
            - error: str or None
        """
        
        if not self.backend:
            error_msg = "No sentiment analysis backend available (FinBERT and VADER both failed)"
            logger.error(error_msg)
            return {
                "backend_used": None,
                "success": False,
                "headline_sentiments": [],
                "aggregate": {
                    "overall_label": None,
                    "positive_count": 0,
                    "negative_count": 0,
                    "neutral_count": 0,
                    "avg_confidence": 0.0,
                    "sentiment_score": 0.0,
                },
                "error": error_msg,
            }
        
        try:
            # Handle empty headlines
            if not headlines:
                logger.warning("No headlines provided for sentiment scoring")
                return {
                    "backend_used": self.backend,
                    "success": True,
                    "headline_sentiments": [],
                    "aggregate": {
                        "overall_label": "neutral",
                        "positive_count": 0,
                        "negative_count": 0,
                        "neutral_count": 0,
                        "avg_confidence": 0.0,
                        "sentiment_score": 0.0,
                    },
                    "error": None,
                }
            
            # Score each headline
            headline_sentiments = []
            for headline in headlines:
                title = headline.get('title', '')
                score = self._score_single_headline(title)
                headline_sentiments.append({
                    "title": title,
                    "label": score['label'],
                    "score": score['confidence']
                })
            
            # Aggregate results
            positive_count = sum(1 for h in headline_sentiments if h['label'] == 'positive')
            negative_count = sum(1 for h in headline_sentiments if h['label'] == 'negative')
            neutral_count = sum(1 for h in headline_sentiments if h['label'] == 'neutral')
            
            avg_confidence = sum(h['score'] for h in headline_sentiments) / len(headline_sentiments)
            
            # Sentiment score: (positive - negative) / total
            total = len(headline_sentiments)
            sentiment_score = (positive_count - negative_count) / total if total > 0 else 0.0
            
            # Determine overall label via MAJORITY VOTE with tie-break: neutral > positive > negative
            counts = {
                'positive': positive_count,
                'negative': negative_count,
                'neutral': neutral_count
            }
            max_count = max(counts.values())
            # Find all labels with max count
            tied_labels = [label for label, count in counts.items() if count == max_count]
            
            # Tie-break order: neutral > positive > negative
            if 'neutral' in tied_labels:
                overall_label = 'neutral'
            elif 'positive' in tied_labels:
                overall_label = 'positive'
            else:
                overall_label = 'negative'
            
            logger.info(
                f"Sentiment Analysis Complete: "
                f"Positive={positive_count}, Negative={negative_count}, Neutral={neutral_count}, "
                f"Overall={overall_label}, Score={sentiment_score:.3f}"
            )
            
            return {
                "backend_used": self.backend,
                "success": True,
                "headline_sentiments": headline_sentiments,
                "aggregate": {
                    "overall_label": overall_label,
                    "positive_count": positive_count,
                    "negative_count": negative_count,
                    "neutral_count": neutral_count,
                    "avg_confidence": float(avg_confidence),
                    "sentiment_score": float(sentiment_score),
                },
                "error": None,
            }
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error scoring headlines: {error_msg}")
            return {
                "backend_used": self.backend,
                "success": False,
                "headline_sentiments": [],
                "aggregate": {
                    "overall_label": None,
                    "positive_count": 0,
                    "negative_count": 0,
                    "neutral_count": 0,
                    "avg_confidence": 0.0,
                    "sentiment_score": 0.0,
                },
                "error": error_msg,
            }
    
    def _score_single_headline(self, text: str) -> Dict:
        """
        Score a single headline using the active backend.
        
        Args:
            text: Headline text
        
        Returns:
            Dict with 'label' and 'confidence'
        """
        
        if self.backend == "finbert":
            return self._score_finbert(text)
        elif self.backend == "vader":
            return self._score_vader(text)
        else:
            return {"label": "neutral", "confidence": 0.0}
    
    def _score_finbert(self, text: str) -> Dict:
        """
        Score using FinBERT model.
        Labels: positive, negative, neutral
        """
        try:
            result = self.finbert_pipeline(text[:512])  # Truncate to 512 tokens
            
            if result:
                label = result[0]['label'].lower()
                score = result[0]['score']
                
                # Map FinBERT labels to our standard labels
                label_map = {
                    'positive': 'positive',
                    'negative': 'negative',
                    'neutral': 'neutral'
                }
                label = label_map.get(label, 'neutral')
                
                return {"label": label, "confidence": float(score)}
        except Exception as e:
            logger.debug(f"FinBERT scoring error: {e}")
        
        return {"label": "neutral", "confidence": 0.0}
    
    def _score_vader(self, text: str) -> Dict:
        """
        Score using VADER sentiment analyzer.
        Returns: positive, negative, or neutral based on compound score
        """
        try:
            scores = self.vader_analyzer.polarity_scores(text)
            compound = scores['compound']  # Range: -1 (negative) to 1 (positive)
            
            # Determine label from compound score
            if compound >= 0.05:
                label = 'positive'
                confidence = scores['pos']
            elif compound <= -0.05:
                label = 'negative'
                confidence = scores['neg']
            else:
                label = 'neutral'
                confidence = scores['neu']
            
            return {"label": label, "confidence": float(confidence)}
        except Exception as e:
            logger.debug(f"VADER scoring error: {e}")
        
        return {"label": "neutral", "confidence": 0.0}


# ============================================================================
# TESTING (Independent test: python3 agents/sentiment_agent.py)
# ============================================================================

if __name__ == "__main__":
    agent = SentimentAgent(backend="finbert")
    
    # Test with sample headlines (simulating NewsAgent output)
    test_headlines = [
        {
            "title": "Reliance Industries reports record Q4 profits, beats analyst expectations",
            "source": "Reuters",
            "date": "2025-06-22",
            "url": "https://example.com/1"
        },
        {
            "title": "Reliance stock plunges on regulatory concerns amid market selloff",
            "source": "Bloomberg",
            "date": "2025-06-21",
            "url": "https://example.com/2"
        },
        {
            "title": "Reliance Industries launches new renewable energy initiative",
            "source": "Economic Times",
            "date": "2025-06-20",
            "url": "https://example.com/3"
        },
        {
            "title": "Oil prices impact Reliance margins, company maintains guidance",
            "source": "CNBC",
            "date": "2025-06-19",
            "url": "https://example.com/4"
        },
    ]
    
    print("\n" + "="*70)
    print("SENTIMENT AGENT TEST OUTPUT")
    print("="*70)
    print(f"Backend: {agent.backend}")
    print(f"Headlines to analyze: {len(test_headlines)}")
    print()
    
    result = agent.analyze(test_headlines)
    
    print("Per-Headline Sentiment:")
    print("-" * 70)
    for h in result['headline_sentiments']:
        print(f"  [{h['label'].upper():8}] {h['title'][:50]}... (confidence: {h['score']:.3f})")
    print()
    
    print("Aggregate Sentiment Results:")
    print("-" * 70)
    agg = result['aggregate']
    print(f"Success: {result['success']}")
    print(f"Overall Label: {agg['overall_label']}")
    print(f"Sentiment Score: {agg['sentiment_score']:.3f}")
    print(f"Average Confidence: {agg['avg_confidence']:.3f}")
    print()
    
    print("Breakdown:")
    print(f"  Positive: {agg['positive_count']}")
    print(f"  Negative: {agg['negative_count']}")
    print(f"  Neutral: {agg['neutral_count']}")
    print()
    
    if result['error']:
        print(f"Error: {result['error']}")
    
    print("="*70)