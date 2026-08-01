"""
====================================================================
📊 INTEGRATED STRATEGY - دمج استراتيجية PZ_Swing مع ICT و AI
====================================================================
"""

from .tradingview import tradingview_strategy
from .ict_smc import ict_smc_strategy
from ..ai.predictor import ai_predictor
from ..data.news_filter import news_filter
from ..mt5.connection import mt5_conn
from ..core.logger import logger

class IntegratedStrategy:
    """
    النظام المتكامل لدمج جميع الاستراتيجيات:
    - استراتيجية PZ_Swing (TradingView)
    - ICT + SMC + فيبوناتشي
    - الذكاء الاصطناعي (XGBoost + LSTM)
    - فلترة الأخبار
    """
    
    def __init__(self):
        self.signal = 'NEUTRAL'
        self.confidence = 0
        self.last_analysis = None
    
    def analyze(self, symbol):
        """
        التحليل المتكامل النهائي
        يجمع جميع الاستراتيجيات ويخرج إشارة موحدة
        """
        try:
            logger.info(f"🔍 بدء التحليل المتكامل لـ {symbol}")
            
            # 1. جلب البيانات من أطر زمنية متعددة
            df_h1 = mt5_conn.get_rates(symbol, mt5.TIMEFRAME_H1, 200)
            df_m15 = mt5_conn.get_rates(symbol, mt5.TIMEFRAME_M15, 50)
            
            if df_h1 is None:
                logger.warning("⚠️ لا توجد بيانات H1 للتحليل")
                return {'signal': 'NEUTRAL', 'confidence': 0}
            
            # 2. تحليل استراتيجية PZ_Swing (استراتيجيتك)
            logger.info("📊 تحليل استراتيجية PZ_Swing...")
            tv_analysis = tradingview_strategy.analyze(df_h1, df_m15)
            
            # 3. تحليل ICT + SMC + فيبوناتشي
            logger.info("📊 تحليل ICT + SMC...")
            ict_analysis = ict_smc_strategy.analyze(symbol)
            
            # 4. تحليل الذكاء الاصطناعي
            logger.info("🧠 تحليل الذكاء الاصطناعي...")
            ai_prediction = ai_predictor.predict(symbol)
            
            # 5. فلترة الأخبار
            news_ok = news_filter.can_trade()
            
            # 6. دمج جميع النتائج
            final_signal, final_confidence = self._merge_all(
                tv_analysis, ict_analysis, ai_prediction, news_ok
            )
            
            self.signal = final_signal
            self.confidence = final_confidence
            
            self.last_analysis = {
                'signal': final_signal,
                'confidence': final_confidence,
                'tradingview': tv_analysis,
                'ict_smc': ict_analysis,
                'ai': ai_prediction,
                'news_ok': news_ok,
                'timestamp': datetime.now().isoformat()
            }
            
            logger.info(f"✅ التحليل المتكامل: {final_signal} (ثقة: {final_confidence:.0f}%)")
            
            return self.last_analysis
            
        except Exception as e:
            logger.error(f"❌ خطأ في التحليل المتكامل: {e}")
            return {'signal': 'NEUTRAL', 'confidence': 0}
    
    def _merge_all(self, tv, ict, ai, news_ok):
        """
        دمج جميع التحليلات في إشارة واحدة
        """
        # إذا كانت الأخبار غير مواتية
        if not news_ok:
            logger.info("⛔ الأخبار غير مواتية - توقف التداول")
            return 'NEUTRAL', 0
        
        signals = []
        confidences = []
        
        # 1. إشارة TradingView (استراتيجيتك)
        if tv['signal'] != 'NEUTRAL':
            signals.append(tv['signal'])
            confidences.append(tv['confidence'])
            logger.info(f"📊 إشارة TradingView: {tv['signal']} (ثقة: {tv['confidence']:.0f}%)")
        
        # 2. إشارة ICT + SMC
        if ict['signal'] != 'NEUTRAL':
            signals.append(ict['signal'])
            confidences.append(ict['confidence'])
            logger.info(f"📊 إشارة ICT+SMC: {ict['signal']} (ثقة: {ict['confidence']:.0f}%)")
        
        # 3. إشارة AI (فقط إذا كانت الثقة عالية)
        if ai.get('signal') != 'NEUTRAL' and ai.get('confidence', 0) > 60:
            signals.append(ai['signal'])
            confidences.append(ai['confidence'])
            logger.info(f"🧠 إشارة AI: {ai['signal']} (ثقة: {ai['confidence']:.0f}%)")
        
        # إذا لم توجد إشارات
        if not signals:
            logger.info("ℹ️ لا توجد إشارات واضحة")
            return 'NEUTRAL', 0
        
        # حساب الإشارة النهائية
        buy_count = signals.count('BUY')
        sell_count = signals.count('SELL')
        total = len(signals)
        
        if buy_count > sell_count:
            # حساب الثقة النهائية
            avg_confidence = sum(confidences) / total
            # زيادة الثقة عند توافق الإشارات
            bonus = min(10, (buy_count / total) * 15)
            final_confidence = min(avg_confidence + bonus, 95)
            return 'BUY', final_confidence
            
        elif sell_count > buy_count:
            avg_confidence = sum(confidences) / total
            bonus = min(10, (sell_count / total) * 15)
            final_confidence = min(avg_confidence + bonus, 95)
            return 'SELL', final_confidence
        
        return 'NEUTRAL', 0
    
    def get_signal(self):
        """الحصول على آخر إشارة"""
        return {
            'signal': self.signal,
            'confidence': self.confidence,
            'analysis': self.last_analysis
        }
    
    def get_recommendation(self, symbol):
        """توصية التداول النهائية"""
        analysis = self.analyze(symbol)
        
        if analysis['signal'] == 'NEUTRAL':
            return "📊 لا توجد إشارات واضحة. انتظر."
        
        reasons = []
        if analysis.get('tradingview', {}).get('signal') == analysis['signal']:
            reasons.append("✅ استراتيجية PZ_Swing تؤكد")
        if analysis.get('ict_smc', {}).get('signal') == analysis['signal']:
            reasons.append("✅ ICT+SMC تؤكد")
        if analysis.get('ai', {}).get('signal') == analysis['signal']:
            reasons.append("✅ AI يؤكد")
        
        if not reasons:
            reasons.append("⚠️ إشارة ضعيفة - تأكد من المؤشرات")
        
        return f"🎯 {analysis['signal']} (ثقة: {analysis['confidence']:.0f}%)\n📌 الأسباب: {', '.join(reasons)}"

# إنشاء كائن الاستراتيجية المتكاملة
integrated_strategy = IntegratedStrategy()

# استيراد datetime للاستخدام في الكود
from datetime import datetime