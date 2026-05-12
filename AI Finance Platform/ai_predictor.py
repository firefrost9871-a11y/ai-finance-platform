import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from typing import Dict, Tuple, List
import joblib
from datetime import datetime, timedelta

class AIPredictor:
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.load_models()
    
    def load_models(self):
        """Load pre-trained models"""
        try:
            self.models['rf'] = joblib.load('ml_models/random_forest_stock.pkl')
            self.models['xgb'] = joblib.load('ml_models/xgboost_stock.pkl')
            logger.info("Models loaded successfully")
        except:
            logger.warning("No pre-trained models found. Please train first.")
    
    def prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """Prepare ML features from OHLCV data"""
        features = []
        
        # Price-based features
        df['returns'] = df['Close'].pct_change()
        df['volatility'] = df['returns'].rolling(20).std()
        df['high_low_ratio'] = df['High'] / df['Low']
        
        # Technical indicators
        import pandas_ta as ta
        df['rsi'] = ta.rsi(df['Close'], length=14)
        df['sma_20'] = ta.sma(df['Close'], length=20)
        df['sma_50'] = ta.sma(df['Close'], length=50)
        df['price_sma_ratio'] = df['Close'] / df['sma_20']
        
        # Volume features
        df['volume_sma'] = ta.sma(df['Volume'], length=20)
        df['volume_ratio'] = df['Volume'] / df['volume_sma']
        
        # Target: 1 if next day up, 0 if down
        df['target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
        
        feature_cols = ['rsi', 'price_sma_ratio', 'volume_ratio', 'volatility']
        X = df[feature_cols].dropna()
        
        return X.values
    
    def predict(self, symbol: str, df: pd.DataFrame) -> Dict:
        """Generate comprehensive AI predictions"""
        X = self.prepare_features(df)
        
        if len(X) == 0:
            return {"error": "Insufficient data"}
        
        predictions = {}
        
        # Ensemble predictions
        rf_pred = self.models['rf'].predict_proba(X[-1].reshape(1, -1))[0]
        xgb_pred = self.models['xgb'].predict_proba(X[-1].reshape(1, -1))[0]
        
        # Weighted ensemble
        up_prob = (rf_pred[1] * 0.4 + xgb_pred[1] * 0.6)
        
        predictions = {
            'symbol': symbol,
            'up_probability': float(up_prob),
            'down_probability': float(1 - up_prob),
            'recommendation': self.get_recommendation(up_prob),
            'confidence': float(max(up_prob, 1-up_prob)),
            'timestamp': datetime.now().isoformat()
        }
        
        return predictions
    
    def get_recommendation(self, up_prob: float) -> str:
        if up_prob > 0.65:
            return "STRONG_BUY"
        elif up_prob > 0.55:
            return "BUY"
        elif up_prob < 0.45:
            return "SELL"
        else:
            return "HOLD"

predictor = AIPredictor()