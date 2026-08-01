"""
====================================================================
📊 TRADINGVIEW STRATEGY - استراتيجية PZ_Swing_Trading المخصصة
====================================================================
"""

import talib
import pandas as pd
import numpy as np
from ..core.logger import logger

class TradingViewStrategy:
    """
    استراتيجية PZ_Swing_Trading المطورة
    - تعتمد على نقاط الانعكاس (Swing Points)
    - تستخدم قنوات كيلتنر (Keltner Channels)
    - تبحث عن شموع الانعكاس (Pin Bar, Engulfing)
    - تحدد مناطق العرض والطلب (Supply & Demand)
    """
    
    def __init__(self):
        self.signal = 'NEUTRAL'
        self.confidence = 0
        self.swing_points = []
    
    def analyze(self, df_h1, df_m15=None):
        """
        تحليل استراتيجية PZ_Swing_Trading
        """
        try:
            if df_h1 is None or len(df_h1) < 50:
                return {'signal': 'NEUTRAL', 'confidence': 0}
            
            # 1. حساب قنوات كيلتنر (Keltner Channels)
            keltner = self._calculate_keltner_channels(df_h1)
            
            # 2. حساب نقاط الانعكاس (Swing Points)
            swing_points = self._calculate_swing_points(df_h1)
            
            # 3. البحث عن شموع الانعكاس
            reversal_candle = self._detect_reversal_candle(df_h1)
            
            # 4. حساب مناطق العرض والطلب
            zones = self._calculate_supply_demand_zones(df_h1)
            
            # 5. شروط الدخول حسب استراتيجية PZ_Swing_Trading
            current_price = df_h1['close'].iloc[-1]
            atr = talib.ATR(df_h1['high'], df_h1['low'], df_h1['close'], timeperiod=14).iloc[-1] if len(df_h1) > 14 else 0.002
            
            # التحقق من مناطق العرض والطلب القريبة
            nearest_zone = self._find_nearest_zone(current_price, zones, atr)
            
            # شروط الشراء (BUY)
            buy_signal = self._check_buy_conditions(
                current_price, keltner, swing_points, reversal_candle, nearest_zone, atr
            )
            
            # شروط البيع (SELL)
            sell_signal = self._check_sell_conditions(
                current_price, keltner, swing_points, reversal_candle, nearest_zone, atr
            )
            
            # تحديد الإشارة النهائية
            if buy_signal:
                self.signal = 'BUY'
                self.confidence = 75
                reason = "إشارة شراء PZ_Swing + تداول فوق كيلتنر + شمعة انعكاس صاعدة"
            elif sell_signal:
                self.signal = 'SELL'
                self.confidence = 75
                reason = "إشارة بيع PZ_Swing + تداول تحت كيلتنر + شمعة انعكاس هابطة"
            else:
                self.signal = 'NEUTRAL'
                self.confidence = 0
                reason = "لا توجد إشارات واضحة"
            
            return {
                'signal': self.signal,
                'confidence': self.confidence,
                'reason': reason,
                'keltner': keltner,
                'swing_points': swing_points[-3:],
                'reversal_candle': reversal_candle,
                'zones': zones,
                'nearest_zone': nearest_zone
            }
            
        except Exception as e:
            logger.error(f"❌ خطأ في استراتيجية TradingView: {e}")
            return {'signal': 'NEUTRAL', 'confidence': 0}
    
    def _calculate_keltner_channels(self, df, period=20, multiplier=1.5):
        """
        حساب قنوات كيلتنر
        """
        try:
            # المتوسط المتحرك الأسي (EMA)
            ma = talib.EMA(df['close'], timeperiod=period)
            
            # متوسط المدى الحقيقي (ATR)
            atr = talib.ATR(df['high'], df['low'], df['close'], timeperiod=period)
            
            # القنوات العلوية والسفلية
            upper = ma + (atr * multiplier)
            lower = ma - (atr * multiplier)
            
            return {
                'ma': ma.iloc[-1] if not pd.isna(ma.iloc[-1]) else 0,
                'upper': upper.iloc[-1] if not pd.isna(upper.iloc[-1]) else 0,
                'lower': lower.iloc[-1] if not pd.isna(lower.iloc[-1]) else 0
            }
        except:
            return {'ma': 0, 'upper': 0, 'lower': 0}
    
    def _calculate_swing_points(self, df, lookback=5):
        """
        حساب نقاط الانعكاس (Swing Points)
        """
        try:
            high = df['high'].values
            low = df['low'].values
            swing_points = []
            
            for i in range(lookback, len(df) - lookback):
                # نقطة انعكاس علوية (Higher Swing)
                if high[i] > max(high[i-lookback:i]) and high[i] > max(high[i+1:i+lookback+1]):
                    swing_points.append({
                        'price': high[i],
                        'type': 'HIGH',
                        'index': i,
                        'time': df['time'].iloc[i]
                    })
                
                # نقطة انعكاس سفلية (Lower Swing)
                if low[i] < min(low[i-lookback:i]) and low[i] < min(low[i+1:i+lookback+1]):
                    swing_points.append({
                        'price': low[i],
                        'type': 'LOW',
                        'index': i,
                        'time': df['time'].iloc[i]
                    })
            
            self.swing_points = swing_points
            return swing_points
        except:
            return []
    
    def _detect_reversal_candle(self, df):
        """
        اكتشاف شموع الانعكاس (Pin Bar, Engulfing)
        """
        try:
            last_candle = df.iloc[-1]
            prev_candle = df.iloc[-2]
            
            open_ = last_candle['open']
            close = last_candle['close']
            high = last_candle['high']
            low = last_candle['low']
            
            # Pin Bar صاعد
            pin_bar_buy = (close > open_) and (high - close) > (close - low) * 3
            pin_bar_buy = pin_bar_buy and (high - close) > (close - open_) * 2
            
            # Pin Bar هابط
            pin_bar_sell = (open_ > close) and (close - low) > (high - close) * 3
            pin_bar_sell = pin_bar_sell and (close - low) > (open_ - close) * 2
            
            # Engulfing صاعد
            engulfing_buy = (close > open_) and (prev_candle['close'] < prev_candle['open'])
            engulfing_buy = engulfing_buy and (close > prev_candle['open']) and (open_ < prev_candle['close'])
            
            # Engulfing هابط
            engulfing_sell = (open_ > close) and (prev_candle['close'] > prev_candle['open'])
            engulfing_sell = engulfing_sell and (open_ > prev_candle['close']) and (close < prev_candle['open'])
            
            return {
                'pin_bar_buy': pin_bar_buy,
                'pin_bar_sell': pin_bar_sell,
                'engulfing_buy': engulfing_buy,
                'engulfing_sell': engulfing_sell,
                'any_buy': pin_bar_buy or engulfing_buy,
                'any_sell': pin_bar_sell or engulfing_sell
            }
        except:
            return {'any_buy': False, 'any_sell': False}
    
    def _calculate_supply_demand_zones(self, df, lookback=20):
        """
        حساب مناطق العرض والطلب
        """
        try:
            zones = []
            high = df['high'].values
            low = df['low'].values
            
            for i in range(lookback, len(df) - 1):
                # منطقة عرض (Supply)
                if high[i] > high[i-1] and high[i] > high[i+1]:
                    zones.append({
                        'price': high[i],
                        'type': 'SUPPLY',
                        'index': i
                    })
                
                # منطقة طلب (Demand)
                if low[i] < low[i-1] and low[i] < low[i+1]:
                    zones.append({
                        'price': low[i],
                        'type': 'DEMAND',
                        'index': i
                    })
            
            return zones[-10:]  # آخر 10 مناطق
        except:
            return []
    
    def _find_nearest_zone(self, current_price, zones, atr):
        """
        العثور على أقرب منطقة عرض أو طلب
        """
        try:
            if not zones:
                return None
            
            nearest = None
            min_distance = float('inf')
            
            for zone in zones:
                distance = abs(current_price - zone['price'])
                if distance < min_distance and distance < atr * 2:  # في حدود 2 ATR
                    min_distance = distance
                    nearest = zone
            
            return nearest
        except:
            return None
    
    def _check_buy_conditions(self, price, keltner, swing_points, reversal, nearest_zone, atr):
        """
        شروط الشراء
        """
        try:
            # 1. السعر فوق القناة العلوية لكيلتنر
            price_above_upper = price > keltner['upper']
            
            # 2. وجود نقطة انعكاس سفلية حديثة
            recent_swing = False
            if swing_points:
                last_swing = swing_points[-1] if swing_points else None
                if last_swing and last_swing['type'] == 'LOW':
                    # نقطة الانعكاس السفلية خلال آخر 10 شموع
                    if last_swing['index'] > len(swing_points) - 10:
                        recent_swing = True
            
            # 3. شمعة انعكاس صاعدة
            bullish_reversal = reversal.get('any_buy', False)
            
            # 4. السعر قريب من منطقة طلب
            near_demand = nearest_zone and nearest_zone['type'] == 'DEMAND'
            
            # 5. ATR مناسب للتقلب
            atr_ok = atr > 0.001
            
            # الشرط النهائي
            return price_above_upper and (recent_swing or bullish_reversal or near_demand) and atr_ok
        except:
            return False
    
    def _check_sell_conditions(self, price, keltner, swing_points, reversal, nearest_zone, atr):
        """
        شروط البيع
        """
        try:
            # 1. السعر تحت القناة السفلية لكيلتنر
            price_below_lower = price < keltner['lower']
            
            # 2. وجود نقطة انعكاس علوية حديثة
            recent_swing = False
            if swing_points:
                last_swing = swing_points[-1] if swing_points else None
                if last_swing and last_swing['type'] == 'HIGH':
                    if last_swing['index'] > len(swing_points) - 10:
                        recent_swing = True
            
            # 3. شمعة انعكاس هابطة
            bearish_reversal = reversal.get('any_sell', False)
            
            # 4. السعر قريب من منطقة عرض
            near_supply = nearest_zone and nearest_zone['type'] == 'SUPPLY'
            
            # 5. ATR مناسب للتقلب
            atr_ok = atr > 0.001
            
            # الشرط النهائي
            return price_below_lower and (recent_swing or bearish_reversal or near_supply) and atr_ok
        except:
            return False

# إنشاء كائن الاستراتيجية
tradingview_strategy = TradingViewStrategy()