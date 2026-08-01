"""
====================================================================
🔌 MT5 CONNECTION - اتصال متقدم مع إعادة محاولة
====================================================================
"""

import time
import MetaTrader5 as mt5
import pandas as pd
import re
from ..core.config import Config
from ..core.logger import logger

class MT5Connection:
    def __init__(self):
        self.is_connected = False
        self.balance = 0.0
        self.equity = 0.0
        self._retry_count = 0
        self._max_retries = 5
    
    def connect(self):
        """الاتصال بـ MT5 مع إعادة محاولة تلقائية"""
        for attempt in range(self._max_retries):
            try:
                logger.info(f"🔍 محاولة الاتصال بـ MT5 ({attempt + 1}/{self._max_retries})...")
                
                if not mt5.initialize(Config.MT5_PATH):
                    if not mt5.initialize():
                        logger.error("❌ فشل تهيئة MT5")
                        time.sleep(3)
                        continue
                
                if not mt5.login(Config.MT5_LOGIN, password=Config.MT5_PASSWORD, server=Config.MT5_SERVER):
                    logger.error(f"❌ فشل تسجيل الدخول: {mt5.last_error()}")
                    time.sleep(3)
                    continue
                
                self.is_connected = True
                account = mt5.account_info()
                if account:
                    self.balance = account.balance
                    self.equity = account.equity
                
                logger.info(f"✅ تم الاتصال بـ MT5! الرصيد: {self.balance:.2f}")
                return True
                
            except Exception as e:
                logger.error(f"❌ خطأ في المحاولة {attempt + 1}: {e}")
                time.sleep(3)
        
        logger.error("❌ فشل الاتصال بـ MT5 بعد 5 محاولات")
        return False
    
    def disconnect(self):
        if self.is_connected:
            mt5.shutdown()
            self.is_connected = False
            logger.info("🔌 تم فصل MT5")
    
    def get_rates(self, symbol, timeframe=mt5.TIMEFRAME_H1, count=100):
        if not self.is_connected:
            return None
        try:
            symbol = self._normalize_symbol(symbol)
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
            if rates is None:
                return None
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            return df
        except Exception as e:
            logger.error(f"❌ خطأ في جلب الأسعار: {e}")
            return None
    
    def _normalize_symbol(self, symbol):
        if not symbol:
            return "EURUSDm"
        symbol = symbol.strip()
        symbol = re.sub(r'[._\s]', '', symbol)
        if symbol.upper().endswith('M'):
            symbol = symbol[:-1] + 'm'
        elif not symbol.endswith('m'):
            symbol = symbol + 'm'
        return symbol

mt5_conn = MT5Connection()