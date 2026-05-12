import asyncio
import aiohttp
import pandas as pd
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
import yfinance as yf
import logging
from app.config import settings

logger = logging.getLogger(__name__)

@dataclass
class MultiSourceData:
    symbol: str
    price: float
    volume: int
    pe_ratio: Optional[float]
    market_cap: float
    sources: Dict[str, Dict]
    timestamp: datetime

class MultiAPIEngine:
    def __init__(self):
        self.session = None
        self.yf_cache = {}
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_finnhub_quote(self, symbol: str) -> Dict:
        """Finnhub real-time quote"""
        try:
            url = f"https://finnhub.io/api/v1/quote?symbol={symbol}&token={settings.FINNHUB_KEY}"
            async with self.session.get(url) as resp:
                return await resp.json()
        except:
            return {}
    
    async def get_alpha_vantage(self, symbol: str, function: str = "GLOBAL_QUOTE") -> Dict:
        """Alpha Vantage data"""
        try:
            params = {
                'function': function,
                'symbol': symbol,
                'apikey': settings.ALPHA_VANTAGE_KEY,
                'outputsize': 'compact'
            }
            url = "https://www.alphavantage.co/query"
            async with self.session.get(url, params=params) as resp:
                return await resp.json()
        except:
            return {}
    
    async def get_nse_data(self, symbol: str) -> Dict:
        """NSE India data via unofficial API"""
        try:
            url = f"https://www.nseindia.com/api/quote-equity?symbol={symbol}"
            headers = {
                'User-Agent': 'Mozilla/5.0',
                'Accept': 'application/json',
                'Referer': 'https://www.nseindia.com/'
            }
            async with self.session.get(url, headers=headers) as resp:
                return await resp.json()
        except:
            return {}
    
    async def get_comprehensive_data(self, symbol: str) -> MultiSourceData:
        """Combine ALL APIs for best data"""
        tasks = [
            self.get_finnhub_quote(symbol),
            self.get_alpha_vantage(symbol),
            self.get_nse_data(symbol),
            self.get_yf_data(symbol)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Aggregate best price from multiple sources
        prices = []
        for result in results:
            if isinstance(result, dict):
                if 'finnhub' in str(type(result)):
                    prices.append(result.get('c', 0))
                elif 'yfinance' in str(type(result)):
                    prices.append(result.get('price', 0))
                elif 'NSE' in str(result):
                    prices.append(result.get('lastPrice', 0))
        
        best_price = max(prices) if prices else 0
        
        return MultiSourceData(
            symbol=symbol,
            price=best_price,
            volume=0,  # Aggregate from sources
            pe_ratio=None,
            market_cap=0,
            sources={str(i): results[i] for i in range(len(results))},
            timestamp=datetime.now()
        )
    
    def get_yf_data(self, symbol: str) -> Dict:
        """Fallback to yfinance"""
        try:
            ticker = yf.Ticker(symbol)
            return ticker.info
        except:
            return {}

# Global multi-API engine
multi_engine = MultiAPIEngine()