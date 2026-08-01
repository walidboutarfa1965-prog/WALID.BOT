"""
====================================================================
🚀 MAIN - تشغيل البوت المتكامل
====================================================================
"""

import threading
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.config import Config
from core.logger import logger
from mt5.connection import mt5_conn
from web.app import app
from telegram.bot import send_telegram_message, telegram_listener

if __name__ == '__main__':
    try:
        print("=" * 70)
        print("🏛️ TRADING BOT PRO - النظام المؤسسي المتكامل")
        print("=" * 70)
        print("📌 الميزات المدمجة:")
        print("  1. ✅ 8 خوارزميات مؤسسية (TWAP, VWAP, SOR, إلخ)")
        print("  2. ✅ AI متقدم (XGBoost + LSTM)")
        print("  3. ✅ استراتيجية TradingView الخاصة بك")
        print("  4. ✅ ICT + SMC + فيبوناتشي تلقائي")
        print("  5. ✅ فلترة الأخبار الهامة")
        print("  6. ✅ نظام متفرعات (2 لكل صفقة)")
        print("  7. ✅ حد يومي 3 صفقات")
        print("  8. ✅ منع التداول يوم الجمعة")
        print("=" * 70)
        
        Config.validate()
        mt5_conn.connect()
        
        if mt5_conn.is_connected:
            logger.info(f"💰 الرصيد: {mt5_conn.balance:.2f}")
        
        telegram_thread = threading.Thread(target=telegram_listener, daemon=True)
        telegram_thread.start()
        
        send_telegram_message(
            "🏛️ <b>تم تشغيل Trading Bot Pro (المؤسسي)</b>\n"
            "📊 8 خوارزميات مؤسسية\n"
            "🧠 AI متقدم\n"
            "💰 تداول حقيقي"
        )
        
        print("🌐 الخادم: http://localhost:5000")
        print("📱 بوت تلغرام: @trading_walid_bot")
        print("=" * 70)
        
        app.run(host='0.0.0.0', port=Config.PORT, debug=False)
        
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف البوت")
        send_telegram_message("🛑 تم إيقاف البوت")
    except Exception as e:
        print(f"❌ خطأ: {e}")
        import traceback
        traceback.print_exc()