"""
====================================================================
🛡️ RISK MANAGER - إدارة المخاطر
====================================================================
"""

from datetime import datetime
from ..core.logger import logger

class RiskManager:
    """إدارة المخاطر المتقدمة"""
    
    def __init__(self):
        self.max_daily_loss = 100
        self.max_position_size = 0.5
        self.max_positions = 5
        self.daily_pnl = 0
        self.active_positions = []
        self.daily_trades = 0
        self.last_reset = datetime.now()
    
    def can_trade(self):
        if datetime.now().date() > self.last_reset.date():
            self.daily_pnl = 0
            self.daily_trades = 0
            self.last_reset = datetime.now()
        
        if self.daily_pnl <= -self.max_daily_loss:
            logger.warning("⚠️ تم الوصول إلى حد الخسارة اليومي")
            return False
        if len(self.active_positions) >= self.max_positions:
            logger.warning("⚠️ تم الوصول إلى الحد الأقصى للصفقات")
            return False
        return True
    
    def calculate_position_size(self, confidence, balance):
        base_size = self.max_position_size * (confidence / 100)
        return min(base_size, self.max_position_size)
    
    def update_pnl(self, pnl):
        self.daily_pnl += pnl
        self.daily_trades += 1

# إنشاء كائن واحد
risk_manager = RiskManager()