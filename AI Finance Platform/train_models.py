import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import pandas_ta as ta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def train_models():
    """Train all AI prediction models"""
    
    # Download Nifty 50 data
    symbols = ["RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "HINDUNILVR.NS"]
    all_data = []
    
    for symbol in symbols:
        logger.info(f"Processing {symbol}")
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="2y")
        
        # Feature engineering
        df['returns'] = df['Close'].pct_change()
        df['rsi'] = ta.rsi(df['Close'], length=14)
        df['sma_20'] = ta.sma(df['Close'], length=20)
        df['sma_50'] = ta.sma(df['Close'], length=50)
        df['price_sma_ratio'] = df['Close'] / df['sma_20']
        df['volume_sma'] = ta.sma(df['Volume'], length=20)
        df['volume_ratio'] = df['Volume'] / df['volume_sma']
        df['volatility'] = df['returns'].rolling(20).std()
        df['target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
        
        all_data.append(df)
    
    # Combine and prepare
    combined_df = pd.concat(all_data)
    feature_cols = ['rsi', 'price_sma_ratio', 'volume_ratio', 'volatility']
    X = combined_df[feature_cols].dropna()
    y = combined_df['target'].dropna()
    
    # Align X and y
    min_len = min(len(X), len(y))
    X, y = X[:min_len], y[:min_len]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train Random Forest
    rf = RandomForestClassifier(n_estimators=200, random_state=42)
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    rf_accuracy = accuracy_score(y_test, rf_pred)
    
    # Train XGBoost
    xgb = XGBClassifier(n_estimators=200, random_state=42, eval_metric='logloss')
    xgb.fit(X_train, y_train)
    xgb_pred = xgb.predict(X_test)
    xgb_accuracy = accuracy_score(y_test, xgb_pred)
    
    logger.info(f"RF Accuracy: {rf_accuracy:.3f}")
    logger.info(f"XGB Accuracy: {xgb_accuracy:.3f}")
    
    # Save models
    joblib.dump(rf, 'ml_models/random_forest_stock.pkl')
    joblib.dump(xgb, 'ml_models/xgboost_stock.pkl')
    
    logger.info("✅ Models trained and saved successfully!")

if __name__ == "__main__":
    train_models()