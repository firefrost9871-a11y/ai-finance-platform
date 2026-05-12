import asyncio
import aiohttp
from bs4 import BeautifulSoup
import re
from typing import List, Dict
from datetime import datetime
import pandas as pd
from app.database import SessionLocal
from app.models.tenders import Tender

class GovernmentTenderScraper:
    def __init__(self):
        self.session = None
        self.tender_beneficiaries = {
            'railway': ['RVNL.NS', 'IRCON.NS', 'IRCTC.NS'],
            'highway': ['HCC.NS', 'DBL.NS'],
            'defence': ['HAL.NS', 'BEL.NS', 'BEML.NS'],
            'semiconductor': ['TATAELXSI.NS']
        }
    
    async def scrape_cpp_portal(self) -> List[Dict]:
        """Scrape Central Public Procurement Portal"""
        tenders = []
        try:
            url = "https://eprocure.gov.in/eprocure/app?page=FrontEndTendersByOrganisation&service=page"
            async with self.session.get(url) as resp:
                soup = BeautifulSoup(await resp.text(), 'html.parser')
                
                for tender in soup.find_all('tr', limit=50):
                    title = tender.find('a')
                    if title:
                        text = title.text
                        tenders.append({
                            'title': text,
                            'url': title['href'],
                            'sector': self.classify_sector(text),
                            'beneficiaries': self.get_beneficiaries(text),
                            'scraped_at': datetime.now()
                        })
        except Exception as e:
            logger.error(f"CPP Portal scrape failed: {e}")
        
        return tenders
    
    async def scrape_nse_tenders(self) -> List[Dict]:
        """Scrape NSE tender announcements"""
        # Implementation for NSE corporate announcements
        pass
    
    def classify_sector(self, text: str) -> str:
        """AI sector classification"""
        text_lower = text.lower()
        if any(word in text_lower for word in ['railway', 'train', 'metro']):
            return 'railway'
        elif any(word in text_lower for word in ['highway', 'road', 'nhai']):
            return 'highway'
        elif any(word in text_lower for word in ['defence', 'drdo', 'hal']):
            return 'defence'
        return 'general'
    
    def get_beneficiaries(self, text: str) -> List[str]:
        """Identify listed companies that benefit"""
        beneficiaries = []
        for sector, symbols in self.tender_beneficiaries.items():
            if sector in text.lower():
                beneficiaries.extend(symbols)
        return list(set(beneficiaries))
    
    async def run_full_scan(self):
        """Complete government tender scan"""
        async with aiohttp.ClientSession() as session:
            self.session = session
            tenders = await self.scrape_cpp_portal()
            
            # Save to DB
            with SessionLocal() as db:
                for tender in tenders:
                    db_tender = Tender(**tender)
                    db.merge(db_tender)
                db.commit()
            
            logger.info(f"Scraped {len(tenders)} new tenders")
            return tenders

# Auto-run scraper (Celery task)
scraper = GovernmentTenderScraper()