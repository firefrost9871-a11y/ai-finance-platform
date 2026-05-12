import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Bidirectional, Attention
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import MinMaxScaler
import numpy as np
import joblib
from typing import Tuple, Dict
import pandas as pd

class AdvancedDLPredictor:
    def __init__(self):
        self.lstm_model = None
        self.transformer_model = None
        self.scaler = MinMaxScaler()
        self.sequence_length = 60
    
    def build_lstm_model(self, input_shape: Tuple[int, int]) -> Sequential:
        """Advanced LSTM with attention"""
        model = Sequential([
            Bidirectional(LSTM(128, return_sequences=True), input_shape=input_shape),
            Dropout(0.2),
            Bidirectional(LSTM(64, return_sequences=True)),
            Dropout(0.2),
            Bidirectional(LSTM(32)),
            Dropout(0.2),
            Dense(50, activation='relu'),
            Dense(1, activation='sigmoid')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        return model
    
    def build_transformer_model(self, seq_len: int, d_model: int = 64) -> tf.keras.Model:
        """Transformer-based forecaster"""
        inputs = tf.keras.Input(shape=(seq_len, 1))
        
        # Multi-head attention
        attention = tf.keras.layers.MultiHeadAttention(
            num_heads=8, key_dim=d_model
        )(inputs, inputs)
        
        # Feed forward
        ff = tf.keras.Sequential([
            tf.keras.layers.Dense(d_model*4, activation='relu'),
            tf.keras.layers.Dense(d_model)
        ])(attention)
        
        outputs = tf.keras.layers.Dense(1, activation='sigmoid')(ff[:, -1:, :])
        
        model = tf.keras.Model(inputs, outputs)
        model.compile(optimizer=Adam(0.001), loss='binary_crossentropy')
        return model
    
    def prepare_lstm_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare sequential data for LSTM"""
        data = df['Close'].values.reshape(-1, 1)
        scaled_data = self.scaler.fit_transform(data)
        
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data)):
            X.append(scaled_data[i-self.sequence_length:i, 0])
            y.append(scaled_data[i, 0])
        
        return np.array(X), np.array(y)
    
    def predict_next_days(self, symbol: str, df: pd.DataFrame, days: int = 5) -> Dict:
        """Multi-day LSTM predictions"""
        if self.lstm_model is None:
            return {"error": "Model not trained"}
        
        # Prepare recent data
        recent_data = df['Close'].tail(100).values.reshape(-1, 1)
        scaled_recent = self.scaler.transform(recent_data)
        
        predictions = []
        current_seq = scaled_recent[-self.sequence_length:].reshape(1, -1, 1)
        
        for _ in range(days):
            pred = self.lstm_model.predict(current_seq, verbose=0)[0][0]
            predictions.append(pred)
            current_seq = np.roll(current_seq, -1, axis=1)
            current_seq[0, -1, 0] = pred
        
        # Inverse transform
        pred_array = np.array(predictions).reshape(-1, 1)
        predictions = self.scaler.inverse_transform(pred_array)
        
        return {
            "symbol": symbol,
            "next_5_days": predictions.flatten().tolist(),
            "current_price": df['Close'].iloc[-1],
            "expected_return": ((predictions[-1] - df['Close'].iloc[-1]) / df['Close'].iloc[-1]) * 100
        }

# Global DL predictor
dl_predictor = AdvancedDLPredictor()
