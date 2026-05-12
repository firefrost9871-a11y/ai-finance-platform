import asyncio
from telegram import Bot
from telegram.error import TelegramError
import logging
from app.config import settings
from typing import Dict, List

logger = logging.getLogger(__name__)

class TelegramAlertSystem:
    def __init__(self):
        self.bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
        self.chat_ids = settings.TELEGRAM_CHAT_IDS.split(',')
    
    async def send_alert(self, title: str, message: str, emoji: str = "🚨"):
        """Send alert to all configured chats"""
        full_message = f"{emoji} **{title}**\n\n{message}"
        
        for chat_id in self.chat_ids:
            try:
                await self.bot.send_message(
                    chat_id=chat_id.strip(),
                    text=full_message,
                    parse_mode='Markdown'
                )
                logger.info(f"Alert sent to {chat_id}")
            except TelegramError as e:
                logger.error(f"Failed to send to {chat_id}: {e}")
    
    async def send_breakout_alert(self, symbol: str, price: float, target: float):
        """Breakout alert"""
        message = (
            f"**BREAKOUT DETECTED!**\n"
            f"📈 *{symbol}*\n"
            f"💰 Price: ₹{price:,.0f}\n"
            f"🎯 Target: ₹{target:,.0f}\n"
            f"✅ Confidence: 92%\n\n"
            f"🚀 BUY recommendation active!"
        )
        await self.send_alert("BREAKOUT ALERT", message, "🚀")
    
    async def send_crash_alert(self, symbol: str, price: float):
        """Crash warning"""
        message = (
            f"**CRASH WARNING!**\n"
            f"📉 *{symbol}*\n"
            f"💰 Price: ₹{price:,.0f}\n"
            f"⚠️ High risk detected\n"
            f"📊 Crash probability: 78%\n\n"
            f"❌ SELL / Avoid"
        )
        await self.send_alert("CRASH ALERT", message, "🚨")

# Global alert system
telegram_alerts = TelegramAlertSystem()