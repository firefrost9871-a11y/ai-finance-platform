import requests
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
from typing import Dict, List, Tuple
import asyncio
from datetime import datetime, timedelta

class NewsSentimentAnalyzer:
    def __init__(self):
        # Load FinBERT for financial sentiment
        self.tokenizer = AutoTokenizer.from_pretrained("ProsusAI/finbert")
        self.model = AutoModelForSequenceClassification.from_pretrained("ProsusAI/finbert")
        self.sentiment_pipeline = pipeline(
            "sentiment-analysis",
            model="ProsusAI/finbert",
            tokenizer="ProsusAI/finbert"
        )
        self.vader = SentimentIntensityAnalyzer()
        
    def analyze_news(self, news_items: List[Dict]) -> List[Dict]:
        """Analyze sentiment for multiple news items"""
        results = []
        
        for item in news_items:
            sentiment = self.get_sentiment_score(item['title'] + " " + item['description'])
            impact_score = self.calculate_impact(item)
            
            result = {
                'title': item['title'],
                'source': item['source'],
                'sentiment': sentiment['label'],
                'sentiment_score': sentiment['score'],
                'impact_score': impact_score,
                'timestamp': item['publishedAt'],
                'symbols': self.extract_symbols(item['title'] + " " + item['description'])
            }
            results.append(result)
        
        return results
    
    def get_sentiment_score(self, text: str) -> Dict:
        """Get sentiment using FinBERT + VADER ensemble"""
        # FinBERT
        finbert_result = self.sentiment_pipeline(text[:512])[0]
        
        # VADER for additional signal
        vader_scores = self.vader.polarity_scores(text)
        
        # Ensemble
        final_score = (finbert_result['score'] * finbert_result['label_map'].get('positive', 0) + 
                      vader_scores['compound']) / 2
        
        label = 'POSITIVE' if final_score > 0.1 else 'NEGATIVE' if final_score < -0.1 else 'NEUTRAL'
        
        return {
            'label': label,
            'score': abs(final_score),
            'raw_finbert': finbert_result,
            'raw_vader': vader_scores
        }
    
    def extract_symbols(self, text: str) -> List[str]:
        """Extract stock symbols using regex patterns"""
        # Common Indian/US stock patterns
        pattern = r'\b[A-Z]{2,5}\b'
        symbols = re.findall(pattern, text)
        return [s for s in symbols if len(s) <= 5]  # Filter reasonable symbols
    
    def calculate_impact(self, news: Dict) -> float:
        """Calculate news impact score"""
        impact_keywords = {
            'positive': ['beats', 'surges', 'wins', 'contract', 'deal', 'partnership', 'expansion'],
            'negative': ['misses', 'cuts', 'lawsuit', 'fraud', 'bankruptcy', 'recall']
        }
        
        text = news['title'] + " " + news['description']
        score = 0
        
        for word in impact_keywords['positive']:
            score += text.lower().count(word) * 0.5
        for word in impact_keywords['negative']:
            score -= text.lower().count(word) * 0.5
        
        return min(abs(score), 1.0)

# Global analyzer
sentiment_analyzer = NewsSentimentAnalyzer()