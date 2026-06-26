"""
NewsAgent: Fetch and process financial news headlines from Google News RSS.

Days 3-4 implementation.
- Fetches headlines from Google News RSS (no API key required)
- Filters to last 7 days
- Deduplicates headlines
- Caps at 15 results
- Graceful error handling
"""

from urllib.parse import quote_plus
from datetime import datetime, timedelta
from typing import Dict, List
import logging

import feedparser

from config import get_company_name, NEWS_LOOKBACK_DAYS, MAX_HEADLINES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NewsAgent:
    """
    Fetches and processes financial news for a given ticker.
    
    Returns a dict with keys:
    - ticker: stock ticker
    - company_name: human-readable company name
    - success: bool indicating if fetch succeeded
    - headlines: list of headline dicts (title, source, published, url)
    - count: number of headlines returned
    - error: error message if success=False, else None
    """
    
    def __init__(self, lookback_days: int = NEWS_LOOKBACK_DAYS, 
                 max_headlines: int = MAX_HEADLINES):
        """
        Initialize NewsAgent.
        
        Args:
            lookback_days: How many days back to look for news (default 7)
            max_headlines: Maximum headlines to return (default 15)
        """
        self.lookback_days = lookback_days
        self.max_headlines = max_headlines
    
    def fetch(self, ticker: str) -> Dict:
        """
        Fetch news headlines for a given ticker.
        
        Args:
            ticker: Stock ticker symbol (e.g., 'RELIANCE.NS', 'INFY.NS')
        
        Returns:
            Dict with keys: ticker, company_name, success, headlines, count, error
        """
        
        # Convert ticker to company name for news search
        company_name = get_company_name(ticker)
        
        try:
            # Build Google News RSS feed URL (India-focused)
            search_term = quote_plus(company_name)
            feed_url = (
                f"https://news.google.com/rss/search?"
                f"q={search_term}&hl=en-IN&gl=IN&ceid=IN:en"
            )
            
            logger.info(f"Fetching news for {company_name} ({ticker})...")
            
            # Fetch the RSS feed
            feed = feedparser.parse(feed_url)
            
            # Check if feed was successfully parsed
            if feed.bozo and feed.bozo_exception:
                logger.warning(f"Feed parsing warning: {feed.bozo_exception}")
            
            if not feed.entries:
                logger.warning(f"No entries found in feed for {company_name}")
                return self._result(ticker, company_name, success=True, 
                                  headlines=[], count=0, error=None)
            
            # Process entries
            headlines = []
            seen_titles = set()  # For deduplication
            cutoff_date = datetime.utcnow() - timedelta(days=self.lookback_days)
            
            for entry in feed.entries:
                # Parse published date
                pub_date = self._parse_date(entry, cutoff_date)
                
                # Filter by date (last N days)
                if pub_date < cutoff_date:
                    continue
                
                # Extract title and deduplicate
                title = entry.get('title', 'No title').strip()
                if title in seen_titles:
                    continue
                seen_titles.add(title)
                
                # Extract source
                source = self._extract_source(entry)
                
                # Extract URL
                url = entry.get('link', '#')
                
                # Build headline dict
                headline = {
                    "title": title,
                    "source": source,
                    "published": pub_date.isoformat(),
                    "url": url
                }
                
                headlines.append(headline)
                
                # Stop if we've reached max headlines
                if len(headlines) >= self.max_headlines:
                    break
            
            logger.info(f"Successfully fetched {len(headlines)} headlines for {company_name}")
            
            return self._result(ticker, company_name, success=True, 
                              headlines=headlines, count=len(headlines), error=None)
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error fetching news for {ticker}: {error_msg}")
            return self._result(ticker, company_name, success=False, 
                              headlines=[], count=0, error=error_msg)
    
    def _parse_date(self, entry: Dict, cutoff_date: datetime) -> datetime:
        """
        Extract and parse publish date from feed entry.
        Falls back to current time if parsing fails.
        """
        try:
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                return datetime(*entry.published_parsed[:6])
            elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                return datetime(*entry.updated_parsed[:6])
            else:
                return datetime.utcnow()
        except Exception as e:
            logger.debug(f"Could not parse date for entry: {e}")
            return datetime.utcnow()
    
    def _extract_source(self, entry: Dict) -> str:
        """
        Extract source/publisher name from feed entry.
        Tries multiple strategies to find a meaningful source name.
        """
        # Try source field first
        if 'source' in entry and isinstance(entry['source'], dict):
            source = entry['source'].get('title', '')
            if source and source != 'Google News':
                return source
        
        # Try parsing from title (Google News format: "Title - Source")
        title = entry.get('title', '')
        if ' - ' in title:
            parts = title.rsplit(' - ', 1)
            if len(parts) == 2:
                potential_source = parts[1].strip()
                if len(potential_source) < 50:  # Sanity check (source shouldn't be very long)
                    return potential_source
        
        # Fallback
        return "Google News"
    
    def _result(self, ticker: str, company_name: str, success: bool,
                headlines: List[Dict], count: int, error: str = None) -> Dict:
        """
        Helper to build standardized result dict.
        """
        return {
            "ticker": ticker,
            "company_name": company_name,
            "success": success,
            "headlines": headlines,
            "count": count,
            "error": error
        }


# ============================================================================
# TESTING (Independent test: python3 agents/news_agent.py)
# ============================================================================

if __name__ == "__main__":
    agent = NewsAgent()
    
    # Test with Reliance Industries
    result = agent.fetch("RELIANCE.NS")
    
    print("\n" + "="*70)
    print("NEWS AGENT TEST OUTPUT")
    print("="*70)
    print(f"Ticker: {result['ticker']}")
    print(f"Company: {result['company_name']}")
    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")
    print(f"Total Headlines: {result['count']}")
    print()
    
    if result['headlines']:
        print("Headlines:")
        print("-" * 70)
        for i, headline in enumerate(result['headlines'][:5], 1):  # Show first 5
            print(f"\n{i}. {headline['title'][:60]}...")
            print(f"   Source: {headline['source']}")
            print(f"   Date: {headline['published']}")
    else:
        print("No headlines found.")
    
    print("\n" + "="*70)