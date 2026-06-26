"""
MarketAgent: Fetch market data and technical indicators.

Days 1-2 implementation.
- Fetches OHLCV data (Open, High, Low, Close, Volume) via yfinance
- Computes RSI (Relative Strength Index)
- Computes MACD (Moving Average Convergence Divergence)
- Computes SMA (Simple Moving Average)
- Graceful error handling
"""

import yfinance as yf
import pandas as pd
import logging
from typing import Dict
from datetime import datetime, timedelta

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MarketAgent:
    """
    Fetches market data and technical indicators for a given ticker.
    
    Returns a dict with keys:
    - ticker: stock ticker
    - company_name: human-readable company name
    - success: bool indicating if fetch succeeded
    - data: OHLCV data (last 20 trading days)
    - indicators: dict with RSI, MACD, SMA values
    - current_price: latest close price
    - error: error message if success=False, else None
    """
    
    def __init__(self):
        self.lookback_days = 20  # Fetch last 20 trading days
        self.rsi_period = 14  # Standard RSI period
        self.macd_fast = 12
        self.macd_slow = 26
        self.macd_signal = 9
        self.sma_period = 20
    
    def fetch(self, ticker: str) -> dict:

        """
        Fetch OHLCV data and calculate technical indicators.
        
        Args:
            ticker: Stock ticker symbol (e.g., 'RELIANCE.NS', 'AAPL')
            company_name: Human-readable company name (e.g., 'Reliance Industries')
        
        Returns:
            Dict with keys: ticker, company_name, success, data, indicators, current_price, error
        """
        
        try:
            logger.info(f"Fetching market data for {ticker}...")
            
            # Download data from yfinance
            # period='1mo' fetches ~20 trading days (1 month)
            df = yf.download(ticker, period='1mo', progress=False)
            
            if df.empty:
                error_msg = f"No data found for ticker {ticker}"
                logger.error(error_msg)
                return {
                    "ticker": ticker,
                    "success": False,
                    "data": None,
                    "indicators": {},
                    "current_price": None,
                    "error": error_msg
                }
            
            # Calculate technical indicators
            indicators = self._calculate_indicators(df)
            
            # Get current price (latest close)
            current_price = float(df['Close'].iloc[-1])
            
            # Prepare OHLCV data for return (keep last 20 rows, convert to dict)
            ohlcv_data = df.tail(20).to_dict(orient='index')
            
            # Convert datetime keys to strings for JSON serialization
            ohlcv_data_serializable = {}
            for date, values in ohlcv_data.items():
                date_str = str(date.date()) if hasattr(date, 'date') else str(date)
                ohlcv_data_serializable[date_str] = {
                    k: float(v) if pd.notna(v) else None
                    for k, v in values.items()
                }
            
            logger.info(f"Successfully fetched market data for {ticker}")
            
            return {
                "ticker": ticker,
                "success": True,
                "data": ohlcv_data_serializable,
                "indicators": indicators,
                "current_price": current_price,
                "error": None
            }
        
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Error fetching market data for {ticker}: {error_msg}")
            return {
                "ticker": ticker,
                "success": False,
                "data": None,
                "indicators": {},
                "current_price": None,
                "error": error_msg
            }
    
    def _calculate_indicators(self, df: pd.DataFrame) -> Dict:
        """
        Calculate RSI, MACD, and SMA from OHLCV data.
        
        Args:
            df: DataFrame with Close prices and other OHLCV data
        
        Returns:
            Dict with keys: rsi, macd, signal_line, histogram, sma_20
        """
        
        indicators = {}
        
        try:
            # RSI (Relative Strength Index)
            rsi = self._calculate_rsi(df['Close'], self.rsi_period)
            indicators['rsi'] = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else None
            
            # MACD (Moving Average Convergence Divergence)
            macd, signal_line, histogram = self._calculate_macd(
                df['Close'],
                self.macd_fast,
                self.macd_slow,
                self.macd_signal
            )
            indicators['macd'] = float(macd.iloc[-1]) if pd.notna(macd.iloc[-1]) else None
            indicators['signal_line'] = float(signal_line.iloc[-1]) if pd.notna(signal_line.iloc[-1]) else None
            indicators['histogram'] = float(histogram.iloc[-1]) if pd.notna(histogram.iloc[-1]) else None
            
            # SMA (Simple Moving Average)
            sma = df['Close'].rolling(window=self.sma_period).mean()
            indicators['sma_20'] = float(sma.iloc[-1]) if pd.notna(sma.iloc[-1]) else None
            
            logger.info(f"Indicators calculated: RSI={indicators['rsi']:.2f}, MACD={indicators['macd']:.4f}, SMA={indicators['sma_20']:.2f}")
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {e}")
            indicators = {
                'rsi': None,
                'macd': None,
                'signal_line': None,
                'histogram': None,
                'sma_20': None
            }
        
        return indicators
    
    @staticmethod
    def _calculate_rsi(close_prices: pd.Series, period: int = 14) -> pd.Series:
        """
        Calculate Relative Strength Index (RSI).
        
        RSI = 100 - (100 / (1 + RS))
        where RS = Average Gain / Average Loss
        """
        delta = close_prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    @staticmethod
    def _calculate_macd(
        close_prices: pd.Series,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ):
        """
        Calculate MACD (Moving Average Convergence Divergence).
        
        MACD = EMA(12) - EMA(26)
        Signal Line = EMA(9) of MACD
        Histogram = MACD - Signal Line
        """
        ema_fast = close_prices.ewm(span=fast_period, adjust=False).mean()
        ema_slow = close_prices.ewm(span=slow_period, adjust=False).mean()
        
        macd = ema_fast - ema_slow
        signal_line = macd.ewm(span=signal_period, adjust=False).mean()
        histogram = macd - signal_line
        
        return macd, signal_line, histogram


# ============================================================================
# TESTING (Independent test: python agents/market_agent.py)
# ============================================================================

if __name__ == "__main__":
    agent = MarketAgent()
    
    # Test with Reliance Industries
    result = agent.fetch_market_data("RELIANCE.NS", "Reliance Industries")
    
    print("\n" + "="*70)
    print("MARKET AGENT TEST OUTPUT")
    print("="*70)
    print(f"Ticker: {result['ticker']}")
    print(f"Success: {result['success']}")
    print(f"Error: {result['error']}")
    print(f"Current Price: ₹{result['current_price']:.2f}")
    print()
    
    print("Technical Indicators (Latest):")
    print("-" * 70)
    indicators = result['indicators']
    print(f"RSI (14): {indicators['rsi']:.2f}" if indicators['rsi'] else "RSI: N/A")
    print(f"MACD: {indicators['macd']:.4f}" if indicators['macd'] else "MACD: N/A")
    print(f"Signal Line: {indicators['signal_line']:.4f}" if indicators['signal_line'] else "Signal Line: N/A")
    print(f"Histogram: {indicators['histogram']:.4f}" if indicators['histogram'] else "Histogram: N/A")
    print(f"SMA (20): ₹{indicators['sma_20']:.2f}" if indicators['sma_20'] else "SMA: N/A")
    print()
    
    print("OHLCV Data (Last 5 days):")
    print("-" * 70)
    if result['data']:
        data_dict = result['data']
        for i, (date, values) in enumerate(list(data_dict.items())[-5:]):
            print(f"{date}: O={values['Open']:.2f}, H={values['High']:.2f}, L={values['Low']:.2f}, C={values['Close']:.2f}, V={values['Volume']:.0f}")
    
    print("\n" + "="*70)