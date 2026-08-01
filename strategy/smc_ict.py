"""
====================================================================
📊 ICT + SMC STRATEGY - فيبوناتشي تلقائي
====================================================================
"""

import talib
import pandas as pd
import numpy as np
from ..core.logger import logger
from ..mt5.connection import mt5_conn

class ICTSMCStrategy:
    def __init__(self):
        self.fib_levels = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0]
    
    def analyze(self, symbol):
        """تحليل ICT + SMC + فيبوناتشي"""
        try:
            df_h1 = mt5_conn.get_rates(symbol, mt5.TIMEFRAME_H1, 200)
            df_h4 = mt5_conn.get_rates(symbol, mt5.TIMEFRAME_H4, 100)
            df_d1 = mt5_conn.get_rates(symbol, mt5.TIMEFRAME_D1, 100)
            df_m15 = mt5_conn.get_rates(symbol, mt5.TIMEFRAME_M15, 50)
            
            if df_h1 is None:
                return {'signal': 'NEUTRAL', 'confidence': 0}
            
            # 1. فيبوناتشي
            fib_analysis = self._analyze_fibonacci(df_h1, df_h4, df_d1)
            
            # 2. ICT (FVG)
            fvg_analysis = self._analyze_fvg(df_h1)
            
            # 3. SMC
            smc_analysis = self._analyze_smc(df_h1)
            
            # 4. الدمج
            signal, confidence = self._merge_analyses(fib_analysis, fvg_analysis, smc_analysis)
            
            return {
                'signal': signal,
                'confidence': confidence,
                'fibonacci': fib_analysis,
                'fvg': fvg_analysis,
                'smc': smc_analysis
            }
            
        except Exception as e:
            logger.error(f"❌ خطأ في ICT+SMC: {e}")
            return {'signal': 'NEUTRAL', 'confidence': 0}
    
    def _analyze_fibonacci(self, df_h1, df_h4, df_d1):
        """تحليل فيبوناتشي على 3 أطر زمنية"""
        fib_result = {}
        timeframes = {'H1': df_h1, 'H4': df_h4, 'D1': df_d1}
        
        for name, df in timeframes.items():
            if df is None or len(df) < 30:
                continue
            
            high = df['high'].max()
            low = df['low'].min()
            current = df['close'].iloc[-1]
            diff = high - low
            
            fib_levels = {f"{p*100:.1f}%": low + diff * p for p in self.fib_levels}
            
            fib_result[name] = {
                'high': high,
                'low': low,
                'current': current,
                'levels': fib_levels,
                'zone': self._determine_zone(current, low, high)
            }
        
        return fib_result
    
    def _determine_zone(self, current, low, high):
        """تحديد منطقة فيبوناتشي"""
        range_ = high - low
        position = (current - low) / range_ if range_ > 0 else 0.5
        
        if position < 0.382:
            return 'BUY_ZONE'
        elif position < 0.618:
            return 'NEUTRAL_ZONE'
        else:
            return 'SELL_ZONE'
    
    def _analyze_fvg(self, df):
        """تحليل Fair Value Gaps"""
        fvg_up = []
        fvg_down = []
        
        for i in range(2, len(df) - 2):
            if df['low'].iloc[i] > df['high'].iloc[i-2]:
                fvg_up.append({'top': df['high'].iloc[i-2], 'bottom': df['low'].iloc[i]})
            if df['high'].iloc[i] < df['low'].iloc[i-2]:
                fvg_down.append({'top': df['high'].iloc[i], 'bottom': df['low'].iloc[i-2]})
        
        return {'fvg_up': fvg_up[-3:], 'fvg_down': fvg_down[-3:]}
    
    def _analyze_smc(self, df):
        """تحليل SMC"""
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        bos_up = close[-1] > max(close[-10:]) if len(close) > 10 else False
        bos_down = close[-1] < min(close[-10:]) if len(close) > 10 else False
        
        return {'bos_up': bos_up, 'bos_down': bos_down}
    
    def _merge_analyses(self, fib, fvg, smc):
        """دمج التحليلات"""
        signals = []
        
        # فيبوناتشي
        for tf, data in fib.items():
            if data['zone'] == 'BUY_ZONE':
                signals.append('BUY')
            elif data['zone'] == 'SELL_ZONE':
                signals.append('SELL')
        
        # FVG
        if len(fvg['fvg_up']) > len(fvg['fvg_down']):
            signals.append('BUY')
        elif len(fvg['fvg_down']) > len(fvg['fvg_up']):
            signals.append('SELL')
        
        # SMC
        if smc['bos_up']:
            signals.append('BUY')
        if smc['bos_down']:
            signals.append('SELL')
        
        if not signals:
            return 'NEUTRAL', 0
        
        buy_count = signals.count('BUY')
        sell_count = signals.count('SELL')
        
        if buy_count > sell_count:
            return 'BUY', min(60 + (buy_count / len(signals)) * 30, 95)
        elif sell_count > buy_count:
            return 'SELL', min(60 + (sell_count / len(signals)) * 30, 95)
        
        return 'NEUTRAL', 0

ict_smc_strategy = ICTSMCStrategy()