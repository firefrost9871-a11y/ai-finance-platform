import pandas as pd
import numpy as np
from typing import Dict, List
from dataclasses import dataclass
from app.core.prediction.ai_predictor import predictor
import yfinance as yf

@dataclass
class BacktestResult:
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    num_trades: int
    benchmark_return: float

class BacktestingEngine:
    def __init__(self):
        self.results = {}
    
    def run_strategy_backtest(self, symbol: str, start_date: str, end_date: str) -> BacktestResult:
        """Full backtest with AI signals"""
        df = yf.download(symbol, start=start_date, end=end_date)
        
        # Generate AI signals
        signals = []
        for i in range(60, len(df)):
            window = df.iloc[i-60:i]
            signal = predictor.predict(symbol, window)
            signals.append(signal['recommendation'])
        
        df = df.iloc[60:].copy()
        df['signal'] = signals
        df['position'] = (df['signal'] == 'STRONG_BUY').astype(int)
        df['strategy_returns'] = df['Close'].pct_change() * df['position'].shift()
        
        # Calculate metrics
        total_return = (1 + df['strategy_returns']).prod() - 1
        benchmark_return = (df['Close'].iloc[-1] / df['Close'].iloc[0]) - 1
        
        returns = df['strategy_returns'].dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if returns.std() != 0 else 0
        
        rolling_max = (1 + df['strategy_returns']).expanding().max()
        drawdown = (1 + df['strategy_returns']) / rolling_max - 1
        max_drawdown = drawdown.min()
        
        trades = (df['position'].diff() != 0).sum()
        win_rate = (df['strategy_returns'] > 0).sum() / trades if trades > 0 else 0
        
        result = BacktestResult(
            total_return=total_return,
            sharpe_ratio=sharpe_ratio,
            max_drawdown=max_drawdown,
            win_rate=win_rate,
            num_trades=trades,
            benchmark_return=benchmark_return
        )
        
        self.results[symbol] = result
        return result
    
    def generate_report(self) -> Dict:
        """Comprehensive backtest report"""
        summary = {}
        for symbol, result in self.results.items():
            summary[symbol] = {
                'total_return': f"{result.total_return:.2%}",
                'vs_benchmark': f"{result.total_return - result.benchmark_return:.2%}",
                'sharpe': f"{result.sharpe_ratio:.2f}",
                'max_dd': f"{result.max_drawdown:.2%}",
                'win_rate': f"{result.win_rate:.1%}"
            }
        return summary

backtester = BacktestingEngine()