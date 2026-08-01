"""
====================================================================
📊 PERFORMANCE REPORTER - تقارير الأداء اليومية
====================================================================
"""

import os
import json
import threading
import time
from datetime import datetime, timedelta
from collections import defaultdict
from ..core.logger import logger
from ..core.error_analyzer import error_analyzer
from ..telegram.bot import send_telegram_message
from ..trading.executor import trade_executor
from ..trading.risk import risk_manager

class PerformanceReporter:
    """نظام تقارير الأداء اليومية"""
    
    def __init__(self):
        self.reports = []
        self.daily_stats = {
            'trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'total_pnl': 0.0,
            'best_trade': 0.0,
            'worst_trade': 0.0,
            'avg_confidence': 0.0,
            'ai_predictions': {'BUY': 0, 'SELL': 0, 'NEUTRAL': 0}
        }
        self._load_reports()
        self._start_auto_report()
    
    def _load_reports(self):
        try:
            if os.path.exists('logs/performance_reports.json'):
                with open('logs/performance_reports.json', 'r') as f:
                    self.reports = json.load(f)
        except:
            pass
    
    def _save_reports(self):
        try:
            os.makedirs('logs', exist_ok=True)
            with open('logs/performance_reports.json', 'w') as f:
                json.dump(self.reports[-30:], f, indent=2)
        except:
            pass
    
    def _start_auto_report(self):
        """إرسال تقرير تلقائي كل 24 ساعة"""
        def auto_report():
            while True:
                try:
                    # انتظر حتى منتصف الليل
                    now = datetime.now()
                    next_midnight = (now + timedelta(days=1)).replace(hour=0, minute=5, second=0)
                    sleep_time = (next_midnight - now).total_seconds()
                    time.sleep(sleep_time)
                    
                    # إرسال التقرير
                    self.send_daily_report()
                    
                except Exception as e:
                    logger.error(f"❌ خطأ في التقرير التلقائي: {e}")
                    time.sleep(3600)
        
        thread = threading.Thread(target=auto_report, daemon=True)
        thread.start()
    
    def send_daily_report(self):
        """إرسال تقرير يومي إلى تلغرام"""
        try:
            # جلب البيانات
            error_report = error_analyzer.get_daily_report()
            balance = trade_executor.get_balance()
            risk = risk_manager.get_report() if hasattr(risk_manager, 'get_report') else {}
            
            # بناء التقرير
            report = f"""📊 **تقرير الأداء اليومي**
📅 {datetime.now().strftime('%Y-%m-%d')}

💰 **رصيد المحفظة:** {balance:.2f} SOL

📈 **إحصائيات التداول:**
- عدد الصفقات: {self.daily_stats['trades']}
- الصفقات الرابحة: {self.daily_stats['winning_trades']}
- الصفقات الخاسرة: {self.daily_stats['losing_trades']}
- إجمالي الربح/الخسارة: {self.daily_stats['total_pnl']:.2f} SOL
- أفضل صفقة: {self.daily_stats['best_trade']:.2f} SOL
- أسوأ صفقة: {self.daily_stats['worst_trade']:.2f} SOL

🧠 **إحصائيات AI:**
- تنبؤات شراء: {self.daily_stats['ai_predictions']['BUY']}
- تنبؤات بيع: {self.daily_stats['ai_predictions']['SELL']}
- تنبؤات محايدة: {self.daily_stats['ai_predictions']['NEUTRAL']}
- متوسط الثقة: {self.daily_stats['avg_confidence']:.1f}%

⚠️ **الأعطال:**
- عدد الأعطال: {error_report.get('total_errors', 0)}
- أكثر خطأ: {error_report.get('most_common_error', 'لا يوجد')}

🛡️ **المخاطر:**
- الخسارة اليومية: ${risk.get('daily_loss', 0):.2f}
- حالة التداول: {'✅ مسموح' if risk.get('can_trade', True) else '⛔ ممنوع'}

💡 **توصيات:**
- {self._get_recommendation()}
"""
            
            # إرسال التقرير
            send_telegram_message(report)
            
            # حفظ التقرير
            self.reports.append({
                'date': datetime.now().isoformat(),
                'report': report
            })
            self._save_reports()
            
            # إعادة تعيين الإحصائيات اليومية
            self._reset_daily_stats()
            
            logger.info("✅ تم إرسال التقرير اليومي")
            
        except Exception as e:
            logger.error(f"❌ خطأ في إرسال التقرير اليومي: {e}")
    
    def _reset_daily_stats(self):
        self.daily_stats = {
            'trades': 0,
            'winning_trades': 0,
            'losing_trades': 0,
            'total_pnl': 0.0,
            'best_trade': 0.0,
            'worst_trade': 0.0,
            'avg_confidence': 0.0,
            'ai_predictions': {'BUY': 0, 'SELL': 0, 'NEUTRAL': 0}
        }
    
    def _get_recommendation(self):
        """توليد توصية بناءً على الأداء"""
        trades = self.daily_stats['trades']
        win_rate = (self.daily_stats['winning_trades'] / trades * 100) if trades > 0 else 0
        
        if trades == 0:
            return "📌 لا توجد صفقات اليوم. حاول تفعيل التداول التلقائي."
        elif win_rate > 70:
            return "🌟 أداء ممتاز! استمر على نفس الاستراتيجية."
        elif win_rate > 50:
            return "✅ أداء جيد. يمكنك تحسين النتائج بزيادة الثقة في الصفقات."
        elif win_rate > 30:
            return "⚠️ الأداء يحتاج تحسين. راجع استراتيجيتك أو قلل حجم الصفقات."
        else:
            return "🔴 أداء ضعيف. أوقف التداول وراجع الأخطاء."
    
    def update_stats(self, trade_data):
        """تحديث الإحصائيات بعد كل صفقة"""
        self.daily_stats['trades'] += 1
        pnl = trade_data.get('pnl', 0)
        self.daily_stats['total_pnl'] += pnl
        
        if pnl > 0:
            self.daily_stats['winning_trades'] += 1
            if pnl > self.daily_stats['best_trade']:
                self.daily_stats['best_trade'] = pnl
        else:
            self.daily_stats['losing_trades'] += 1
            if pnl < self.daily_stats['worst_trade']:
                self.daily_stats['worst_trade'] = pnl
        
        # تحديث متوسط الثقة
        confidence = trade_data.get('confidence', 0)
        total = self.daily_stats['trades']
        self.daily_stats['avg_confidence'] = (
            (self.daily_stats['avg_confidence'] * (total - 1) + confidence) / total
        )
        
        # تحديث تنبؤات AI
        signal = trade_data.get('signal', 'NEUTRAL')
        if signal in self.daily_stats['ai_predictions']:
            self.daily_stats['ai_predictions'][signal] += 1

# إنشاء كائن واحد
performance_reporter = PerformanceReporter()