from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Optional
import yfinance as yf
from app.core.prediction.ai_predictor import predictor
from app.core.data_engine.market_data import data_engine
from app.core.sentiment.news_analyzer import sentiment_analyzer

router = APIRouter()

class PredictionRequest(BaseModel):
    symbols: List[str]
    period: str = "1y"

class PredictionResponse(BaseModel):
    symbol: str
    recommendation: str
    confidence: float
    up_probability: float
    reasoning: Dict
    risk_score: float

@router.post("/analyze", response_model=List[PredictionResponse])
async def get_predictions(request: PredictionRequest):
    """Get AI predictions for multiple stocks"""
    results = []
    
    for symbol in request.symbols:
        try:
            # Get historical data
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=request.period)
            
            if df.empty:
                continue
            
            # AI Prediction
            ai_pred = predictor.predict(symbol, df)
            
            # Technical analysis
            tech_indicators = await data_engine.get_technical_indicators(symbol)
            
            # Combine into response
            result = PredictionResponse(
                symbol=symbol,
                recommendation=ai_pred['recommendation'],
                confidence=ai_pred['confidence'],
                up_probability=ai_pred['up_probability'],
                reasoning={
                    'ai_model': ai_pred['recommendation'],
                    'rsi': tech_indicators.get('rsi', 50),
                    'trend': 'bullish' if tech_indicators.get('price', 0) > tech_indicators.get('sma_20', 0) else 'bearish'
                },
                risk_score=1 - ai_pred['confidence']
            )
            results.append(result)
            
        except Exception as e:
            continue
    
    # Sort by confidence
    results.sort(key=lambda x: x.confidence, reverse=True)
    return results

@router.get("/top-picks")
async def get_top_picks(limit: int = 10):
    """Get AI's top stock picks"""
    # NSE Nifty 50 symbols (example)
    nifty50 = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "HINDUNILVR.NS"]
    
    predictions = await get_predictions(PredictionRequest(symbols=nifty50))
    return {"top_picks": [p.dict() for p in predictions[:limit]]}