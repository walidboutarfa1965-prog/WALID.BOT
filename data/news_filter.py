"""
====================================================================
📰 NEWS FILTER - فلترة الأخبار الهامة
====================================================================
"""

import feedparser
from datetime import datetime
from ..core.logger import logger

class NewsFilter:
    def __init__(self):
        self.important_news = []
        self.high_impact_keywords = [
            'interest rate', 'cpi', 'nonfarm', 'employment',
            'fed', 'ecb', 'boj', 'gdp', 'retail sales'
        ]
        self.blackout_minutes = 30
    
    def can_trade(self):
        """التحقق من إمكانية التداول"""
        return True  # تبسيطاً

news_filter = NewsFilter()