"""
====================================================================
🔐 CONFIG - الإعدادات والمفاتيح (من .env)
====================================================================
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """جميع إعدادات البوت"""
    
    # ============================================================
    # 📱 تلغرام
    # ============================================================
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    
    # ============================================================
    # 📊 MT5 (Exness)
    # ============================================================
    MT5_LOGIN = int(os.getenv("MT5_LOGIN", 472126990))
    MT5_PASSWORD = os.getenv("MT5_PASSWORD", "Mama1965.")
    MT5_SERVER = os.getenv("MT5_SERVER", "Exness-MT5Trial16")
    MT5_PATH = os.getenv("MT5_PATH", r"C:\Program Files\MetaTrader 5\terminal64.exe")
    
    # ============================================================
    # 📈 إعدادات التداول
    # ============================================================
    MAX_TRADES_PER_DAY = int(os.getenv("MAX_TRADES_PER_DAY", 3))
    MAX_BRANCHES_PER_TRADE = int(os.getenv("MAX_BRANCHES_PER_TRADE", 2))
    RISK_PERCENTAGE = float(os.getenv("RISK_PERCENTAGE", 2.0))
    MAX_VOLUME = float(os.getenv("MAX_VOLUME", 0.1))
    MIN_VOLUME = float(os.getenv("MIN_VOLUME", 0.01))
    PORT = int(os.getenv("PORT", 5000))
    
    # ============================================================
    # 🔒 أيام التداول (الجمعة = 4)
    # ============================================================
    RESTRICTED_DAYS = [4]  # الجمعة
    
    # ============================================================
    # ✅ التحقق من صحة المفاتيح
    # ============================================================
    @classmethod
    def validate(cls):
        required = ['TELEGRAM_TOKEN', 'TELEGRAM_CHAT_ID', 'MT5_LOGIN', 'MT5_PASSWORD']
        missing = [key for key in required if not getattr(cls, key)]
        if missing:
            raise ValueError(f"❌ المفاتيح التالية مفقودة: {missing}")
        return True