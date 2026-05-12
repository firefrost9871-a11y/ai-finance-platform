import yfinance as yf
import pandas as pd
import asyncio
import aiohttp
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging
from app.database import SessionLocal
from app.models.stock import StockPrice, StockInfo

logger = logging.getLogger(__name__)

@dataclass
class MarketData:
    symbol: str
    price: float
    change: float
    change_pct: float
    volume: int
    market_cap: float
    pe_ratio: Optional[float]
    timestamp: datetime

class RealTimeDataEngine:
    def __init__(self):
        self.session = SessionLocal()
        self.cache = {}
    
    async def get_stock_data(self, symbols: List[str]) -> Dict[str, MarketData]:
        """Fetch real-time data for multiple symbols"""
        data = {}
        
        for symbol in symbols:
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                hist = ticker.history(period="1d", interval="1m")
                
                if not hist.empty:
                    latest = hist.iloc[-1]
                    market_data = MarketData(
                        symbol=symbol,
                        price=latest['Close'],
                        change=latest['Close'] - latest['Open'],
                        change_pct=((latest['Close'] - latest['Open']) / latest['Open']) * 100,
                        volume=int(latest['Volume']),
                        market_cap=info.get('marketCap', 0),
                        pe_ratio=info.get('trailingPE'),
                        timestamp=datetime.now()
                    )
                    data[symbol] = market_data
                    
                    # Save to DB
                    self.save_price_data(symbol, market_data)
                    
            except Exception as e:
                logger.error(f"Error fetching {symbol}: {e}")
        
        return data
    
    def save_price_data(self, symbol: str, data: MarketData):
        """Save price data to database"""
        price_record = StockPrice(
            symbol=symbol,
            price=data.price,
            volume=data.volume,
            timestamp=data.timestamp
        )
        self.session.add(price_record)
        self.session.commit()
    
    async def get_technical_indicators(self, symbol: str, period: str = "1y") -> Dict:
        """Get comprehensive technical indicators"""
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period)
        
        # Calculate indicators using pandas-ta
        import pandas_ta as ta
        
        df['SMA_20'] = ta.sma(df['Close'], length=20)
        df['SMA_50'] = ta.sma(df['Close'], length=50)
        df['RSI'] = ta.rsi(df['Close'], length=14)
        macd = ta.macd(df['Close'])
        df['MACD'] = macd['MACD_12_26_9']
        df['BB_upper'], df['BB_middle'], df['BB_lower'] = ta.bbands(df['Close']).iloc[:, 0:3].T.values
        
        latest = df.iloc[-1]
        return {
            'symbol': symbol,
            'price': latest['Close'],
            'sma_20': latest['SMA_20'],
            'sma_50': latest['SMA_50'],
            'rsi': latest['RSI'],
            'macd': latest['MACD'],
            'bb_position': (latest['Close'] - latest['BB_lower']) / (latest['BB_upper'] - latest['BB_lower'])
        }

# Global instance
data_engine = RealTimeDataEngine()