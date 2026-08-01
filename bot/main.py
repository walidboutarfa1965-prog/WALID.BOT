"""
====================================================================
🚀 MAIN - تشغيل البوت
====================================================================
"""

import threading
import sys
import os

# إضافة المسار إلى sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.config import Config
from core.logger import logger
from ai.predictor import ai_predictor
from trading.executor import trade_executor
from web.app import app
from telegram.bot import telegram_listener

# ============================================================
# 🚀 تشغيل البوت
# ============================================================

if __name__ == '__main__':
    try:
        print("=" * 70)
        print("🐋 MEME COIN BOT - الإصدار 7.0 (النظام المتكامل)")
        print("=" * 70)
        print("📌 المميزات:")
        print("  1. ✅ AI/ML متقدم")
        print("  2. ✅ تنفيذ فعلي للصفقات")
        print("  3. ✅ تتبع الحيتان (14 منصة)")
        print("  4. ✅ RugCheck متقدم")
        print("  5. ✅ إدارة مخاطر متقدمة")
        print("  6. ✅ Jito API للتسريع")
        print("=" * 70)
        
        # تدريب AI
        logger.info("🧠 بدء تدريب الذكاء الاصطناعي...")
        ai_predictor.train("SOL")
        
        # تشغيل مستمع تلغرام
        telegram_thread = threading.Thread(target=telegram_listener, daemon=True)
        telegram_thread.start()
        
        # إرسال إشعار التشغيل
        from telegram.bot import send_telegram_message
        balance = trade_executor.get_balance()
        send_telegram_message(
            f"""🐋 <b>تم تشغيل Meme Coin Bot v7.0</b>
🧠 AI/ML متقدم نشط
🐋 تتبع الحيتان نشط
⚡ Jito نشط
💰 رصيد المحفظة: {balance:.2f} SOL
🕐 {datetime.now().strftime('%H:%M:%S')}"""
        )
        
        print("🌐 الخادم: http://localhost:5001")
        print("📱 بوت تلغرام: @trading_walid_bot")
        print("=" * 70)
        
        app.run(host='0.0.0.0', port=Config.PORT, debug=False, threaded=True)
        
    except KeyboardInterrupt:
        print("\n🛑 تم إيقاف البوت")
        from telegram.bot import send_telegram_message
        send_telegram_message("🛑 تم إيقاف Meme Coin Bot")
    except Exception as e:
        print(f"❌ خطأ: {e}")
        import traceback
        traceback.print_exc()
        input("اضغط Enter للخروج...")