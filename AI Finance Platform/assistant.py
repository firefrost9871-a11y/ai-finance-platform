from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, List
import openai
from app.core.prediction.ai_predictor import predictor
from app.core.data_engine.market_data import data_engine

router = APIRouter()

class QueryRequest(BaseModel):
    query: str

class AssistantResponse(BaseModel):
    response: str
    confidence: float
    recommendations: List[Dict] = []

@router.post("/analyze", response_model=AssistantResponse)
async def analyze_query(request: QueryRequest):
    """AI Financial Assistant - Natural language processing"""
    query = request.query.lower()
    
    # Intent detection and response generation
    response_parts = []
    
    # Stock-specific analysis
    if any(symbol in query for symbol in ['reliance', 'tcs', 'hdfcbank', 'nifty']):
        symbols = extract_symbols(query)
        if symbols:
            predictions = await get_predictions(symbols[:3])
            response_parts.append(format_predictions(predictions))
    
    # Market analysis
    if any(word in query for word in ['market', 'nifty', 'sensex', 'tomorrow']):
        response_parts.append("**Market Outlook**: Bullish momentum expected with Nifty targeting 24,500. Key supports at 24,200.")
    
    # Sector analysis
    if any(sector in query for sector in ['bank', 'it', 'pharma', 'defence']):
        response_parts.append("**Sector Rotation**: Banking and IT leading. Defence stocks showing breakout potential.")
    
    full_response = "\n\n".join(response_parts) or "Please ask me about specific stocks, sectors, or market predictions!"
    
    return AssistantResponse(
        response=full_response,
        confidence=0.85,
        recommendations=[{"symbol": "RELIANCE.NS", "action": "BUY", "confidence": 0.78}]
    )

def extract_symbols(query: str) -> List[str]:
    """Extract stock symbols from natural language"""
    symbol_map = {
        'reliance': 'RELIANCE.NS',
        'tcs': 'TCS.NS',
        'hdfcbank': 'HDFCBANK.NS',
        'infy': 'INFY.NS'
    }
    found = []
    for key, symbol in symbol_map.items():
        if key in query:
            found.append(symbol)
    return found