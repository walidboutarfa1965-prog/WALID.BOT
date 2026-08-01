"""
====================================================================
📱 TELEGRAM HANDLERS - معالجة الأوامر
====================================================================
"""

from datetime import datetime
from ..core.logger import logger
from ..mt5.connection import mt5_conn
from ..mt5.executor import executor
from ..strategy.integrated import integrated_strategy

def handle_start():
    return """🏛️ <b>Trading Bot Pro - مؤسسي</b>

📋 <b>الأوامر:</b>
/status - حالة البوت
/analyze - تحليل متكامل
/balance - الرصيد
/positions - الصفقات
/close - إغلاق الكل
/help - المساعدة"""

def handle_status():
    return f"""📊 <b>حالة البوت</b>
🟢 البوت: يعمل
📈 MT5: {'✅ متصل' if mt5_conn.is_connected else '❌ غير متصل'}
💰 الرصيد: {mt5_conn.balance:.2f} USDT
📊 قيمة المحفظة: {mt5_conn.equity:.2f} USDT
🕐 {datetime.now().strftime('%H:%M:%S')}"""

def handle_analyze():
    analysis = integrated_strategy.analyze('EURUSDm')
    return f"""📊 <b>تحليل متكامل</b>
🎯 الإشارة: {analysis['signal']}
💪 الثقة: {analysis['confidence']:.0f}%
📊 TV: {analysis.get('tradingview', {}).get('signal', 'N/A')}
📊 ICT: {analysis.get('ict_smc', {}).get('signal', 'N/A')}
🧠 AI: {analysis.get('ai', {}).get('signal', 'N/A')}
📰 الأخبار: {'✅ OK' if analysis.get('news_ok', True) else '⛔ ممنوع'}"""

def process_command(text):
    text = text.lower().strip()
    
    if text in ["/start", "/help"]:
        return handle_start()
    elif text == "/status":
        return handle_status()
    elif text == "/analyze":
        return handle_analyze()
    elif text == "/balance":
        return f"💰 الرصيد: {mt5_conn.balance:.2f} USDT"
    elif text == "/close":
        result = executor.close_all_trades()
        return f"🔒 تم إغلاق {result.get('closed', 0)} صفقة"
    else:
        return "❓ أمر غير معروف"