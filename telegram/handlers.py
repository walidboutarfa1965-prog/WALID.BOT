"""
====================================================================
📱 TELEGRAM HANDLERS - جميع معالجات الأوامر (مدمجة)
====================================================================
"""

from datetime import datetime
from ..core.logger import logger
from ..core.error_analyzer import error_analyzer
from ..core.performance_reporter import performance_reporter
from ..trading.executor import trade_executor
from ..trading.risk import risk_manager
from ..ai.predictor import ai_predictor
from ..data.whale import whale_tracker
from ..data.coins import coin_detector
from ..data.rugcheck import rugcheck

# ============================================================
# 📋 معالجات الأوامر الأساسية
# ============================================================

def handle_start():
    return """🐋 <b>ميم كوين بوت v7.0 (نظام تشخيص متقدم)</b>

📋 <b>الأوامر:</b>
/status - حالة البوت
/predict - تنبؤ AI
/whale - نشاط الحيتان
/newcoins - العملات الجديدة
/check [address] - فحص رمز
/buy [address] [amount] - شراء رمز
/sell [address] - بيع رمز
/balance - رصيد المحفظة
/diagnose - 🔍 تشخيص الأعطال مع حلول مقترحة
/report - 📊 تقرير الأداء اليومي
/guide - 📖 دليل حل المشكلات
/help - المساعدة"""

def handle_status():
    balance = trade_executor.get_balance()
    risk_status = risk_manager.can_trade()
    
    return f"""🐋 <b>حالة البوت v7.0</b>
🟢 البوت: يعمل
🧠 AI: {'✅ مدرب' if ai_predictor.is_trained else '⏳ قيد التدريب'}
🐋 تتبع الحيتان: نشط
🚀 كشف العملات: نشط
🛡️ RugCheck: نشط
💰 رصيد SOL: {balance:.2f} SOL
📊 التداول: {'✅ مسموح' if risk_status else '⛔ ممنوع'}
🕐 {datetime.now().strftime('%H:%M:%S')}"""

def handle_predict():
    pred = ai_predictor.predict("SOL")
    if pred.get('is_fallback', False):
        fallback_msg = "⚠️ (تنبؤ احتياطي - بيانات غير متوفرة)"
    else:
        fallback_msg = ""
    
    return f"""🧠 <b>تنبؤ AI المتقدم</b>
📊 SOL
🎯 {pred['signal']}
💪 الثقة: {pred['confidence']:.0f}%
📝 التفاصيل: {pred.get('details', {})}
{fallback_msg}
🕐 {datetime.now().strftime('%H:%M:%S')}"""

def handle_whale():
    whales = whale_tracker.get_all()
    if whales:
        msg = "🐋 <b>نشاط الحيتان</b>\n\n"
        for source, data in whales.items():
            if data:
                msg += f"✅ {source}: بيانات متاحة\n"
            else:
                msg += f"❌ {source}: لا توجد بيانات\n"
        return msg
    return "❌ لا توجد بيانات عن الحيتان"

def handle_newcoins():
    filtered = coin_detector.filter_new_coins()
    if filtered:
        msg = "🚀 <b>العملات الجديدة المفلترة</b>\n\n"
        for coin in filtered[:5]:
            token = coin['token']
            msg += f"""📌 {token.get('symbol', 'N/A')}
💰 السيولة: ${token.get('liquidity', {}).get('usd', 0):.0f}
👥 الحائزون: {token.get('holders', 0)}
🕐 {coin['detected_at'][:19]}
─────────────────\n"""
        return msg
    return "❌ لا توجد عملات جديدة"

def handle_check(address):
    result = rugcheck.check_token(address)
    if result:
        risk_score = result.get('risk_score', 0)
        safety = result.get('safety_report', {})
        
        msg = f"""🛡️ <b>تقرير فحص الرمز</b>
📍 {address[:16]}...
🔴 درجة الخطر: {risk_score}%
📋 الحالة: {safety.get('status', 'UNKNOWN')}
📝 المشاكل:
{chr(10).join(['• ' + i for i in safety.get('issues', ['لا توجد مشاكل'])])}
🕐 {datetime.now().strftime('%H:%M:%S')}"""
        return msg
    return "❌ فشل في فحص الرمز"

def handle_buy(address, amount):
    # التحقق من المخاطر
    risk_check = rugcheck.check_token(address)
    if risk_check and risk_check.get('risk_score', 0) > 50:
        return "⚠️ درجة الخطر مرتفعة! تأكد من الرمز أولاً."
    
    if not risk_manager.can_trade():
        return "⚠️ تم الوصول إلى حدود المخاطر اليومية"
    
    result = trade_executor.buy_token(address, amount)
    
    if result['success']:
        return f"""✅ <b>تم الشراء بنجاح!</b>
📍 الرمز: {address[:12]}...
💵 المبلغ: {amount} SOL
🕐 {datetime.now().strftime('%H:%M:%S')}"""
    return f"❌ فشل الشراء: {result.get('error', 'خطأ غير معروف')}"

def handle_sell(address):
    result = trade_executor.sell_token(address, 1)
    if result['success']:
        return f"""✅ <b>تم البيع بنجاح!</b>
📍 الرمز: {address[:12]}...
🕐 {datetime.now().strftime('%H:%M:%S')}"""
    return f"❌ فشل البيع: {result.get('error', 'خطأ غير معروف')}"

def handle_balance():
    balance = trade_executor.get_balance()
    return f"""💰 <b>رصيد المحفظة</b>
💵 SOL: {balance:.4f} SOL
💲 القيمة التقريبية: ${balance * 200:.2f}
🔑 المحفظة: {Config.PHANTOM_WALLET[:12]}...
🕐 {datetime.now().strftime('%H:%M:%S')}"""

# ============================================================
# 🔍 معالجات التشخيص والتقارير (الجديدة)
# ============================================================

def handle_diagnose():
    """تشخيص الأعطال مع حلول مقترحة من AI"""
    try:
        error_history = error_analyzer.error_history[-10:]
        
        if not error_history:
            return "✅ **لا توجد أعطال مسجلة!**\n\nالبوت يعمل بشكل ممتاز. 🎉"
        
        # تحليل الأعطال
        error_types = {}
        for error in error_history:
            err_type = error.get('error_type', 'unknown')
            if err_type not in error_types:
                error_types[err_type] = []
            error_types[err_type].append(error)
        
        msg = "🔍 **نظام التشخيص الذكي:**\n\n"
        msg += f"📊 **إحصائيات الأعطال:**\n"
        msg += f"- عدد الأعطال الكلي: {len(error_history)}\n"
        msg += f"- أنواع الأعطال: {len(error_types)}\n\n"
        
        for err_type, errors in error_types.items():
            msg += f"**⚠️ {err_type.upper()}**\n"
            msg += f"📌 عدد المرات: {len(errors)}\n"
            
            solution = error_analyzer.get_solution(err_type)
            if solution:
                msg += f"💡 **الحل:** {solution}\n"
            else:
                msg += "💡 **الحل:** تحقق من السجلات وأعد تشغيل البوت.\n"
            
            last_error = errors[-1]
            msg += f"🕐 آخر ظهور: {last_error.get('timestamp', 'غير معروف')[:16]}\n"
            msg += f"📝 الرسالة: {last_error.get('message', '')[:100]}...\n\n"
        
        msg += "---\n💡 **توصيات عامة:**\n"
        
        all_types = list(error_types.keys())
        if 'connection' in all_types or 'solana' in all_types:
            msg += "- ⚠️ مشاكل اتصال → تأكد من الإنترنت والمفاتيح\n"
        if 'api_limit' in all_types:
            msg += "- ⚠️ حد API → استخدم مفاتيح بديلة أو قلل الطلبات\n"
        if 'wallet' in all_types:
            msg += "- 🔴 مشكلة محفظة → تحقق من المفتاح الخاص والرصيد\n"
        
        msg += "\n🔄 **لإعادة التعيين:** أعد تشغيل البوت."
        
        return msg
        
    except Exception as e:
        logger.error(f"❌ خطأ في التشخيص: {e}")
        return "❌ فشل في جلب بيانات التشخيص."

def handle_report():
    """تقرير الأداء اليومي"""
    try:
        error_report = error_analyzer.get_daily_report()
        balance = trade_executor.get_balance()
        
        msg = f"📊 **تقرير الأداء اليومي**\n"
        msg += f"📅 {datetime.now().strftime('%Y-%m-%d')}\n\n"
        
        msg += f"💰 **رصيد المحفظة:** {balance:.2f} SOL\n\n"
        
        msg += f"⚠️ **الأعطال:**\n"
        msg += f"- عدد الأعطال: {error_report.get('total_errors', 0)}\n"
        
        if error_report.get('total_errors', 0) > 0:
            msg += f"- أكثر خطأ: {error_report.get('most_common_error', 'لا يوجد')}\n"
            msg += f"- عدد مرات حدوثه: {error_report.get('most_common_count', 0)}\n"
        
        if error_report.get('most_common_error'):
            solution = error_analyzer.get_solution(error_report['most_common_error'])
            if solution:
                msg += f"\n💡 **حل مقترح:** {solution}\n"
        
        msg += f"\n📈 **ملخص الأداء:**\n"
        msg += f"{error_report.get('summary', '✅ لا توجد أعطال!')}\n"
        
        return msg
        
    except Exception as e:
        logger.error(f"❌ خطأ في التقرير: {e}")
        return "❌ فشل في جلب التقرير."

def handle_guide():
    """دليل حل المشكلات"""
    return error_analyzer.get_troubleshooting_guide()

# ============================================================
# 🎯 المعالج الرئيسي
# ============================================================

def process_command(text):
    """معالجة أوامر تلغرام"""
    text = text.lower().strip()
    
    # الأوامر الأساسية
    if text in ["/start", "/help"]:
        return handle_start()
    elif text == "/status":
        return handle_status()
    elif text == "/predict":
        return handle_predict()
    elif text == "/whale":
        return handle_whale()
    elif text == "/newcoins":
        return handle_newcoins()
    elif text == "/balance":
        return handle_balance()
    
    # الأوامر الجديدة (التشخيص)
    elif text == "/diagnose":
        return handle_diagnose()
    elif text == "/report":
        return handle_report()
    elif text == "/guide":
        return handle_guide()
    
    # الأوامر مع معاملات
    elif text.startswith("/check "):
        address = text.split()[1]
        return handle_check(address)
    
    elif text.startswith("/buy "):
        parts = text.split()
        if len(parts) >= 3:
            address = parts[1]
            try:
                amount = float(parts[2])
                return handle_buy(address, amount)
            except:
                return "❌ المبلغ غير صحيح. استخدم: /buy [address] [amount]"
        return "❌ استخدم: /buy [address] [amount]"
    
    elif text.startswith("/sell "):
        parts = text.split()
        if len(parts) >= 2:
            address = parts[1]
            return handle_sell(address)
        return "❌ استخدم: /sell [address]"
    
    else:
        return f"❓ أمر غير معروف\n\nللمساعدة أرسل /help"