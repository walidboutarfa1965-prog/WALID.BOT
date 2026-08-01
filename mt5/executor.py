"""
====================================================================
⚡ MT5 EXECUTOR - تنفيذ الصفقات مع نظام المتفرعات
====================================================================
"""

import MetaTrader5 as mt5
import talib
from datetime import datetime
from ..core.config import Config
from ..core.logger import logger
from ..telegram.bot import send_telegram_message
from .connection import mt5_conn

class MT5Executor:
    def __init__(self):
        self.connection = mt5_conn
        self.trades_history = []
        self.daily_trades = 0
        self.main_trades = []
        self.branch_trades = []
        self.last_trade_date = None
    
    def can_trade(self):
        """التحقق من إمكانية التداول"""
        today = datetime.now()
        
        # التحقق من اليوم
        if today.weekday() in Config.RESTRICTED_DAYS:
            return False, "⛔ يوم الجمعة - لا تداول"
        
        # إعادة تعيين العدادات اليومية
        if self.last_trade_date and self.last_trade_date.date() != today.date():
            self.daily_trades = 0
            self.main_trades = []
            self.branch_trades = []
        
        if self.daily_trades >= Config.MAX_TRADES_PER_DAY:
            return False, f"⛔ الحد اليومي: {self.daily_trades}/{Config.MAX_TRADES_PER_DAY}"
        
        return True, "✅ مسموح بالتداول"
    
    def execute_trade(self, symbol, action, confidence, is_main=True):
        """تنفيذ صفقة"""
        can_trade, msg = self.can_trade()
        if not can_trade:
            send_telegram_message(msg)
            return {'success': False, 'error': msg}
        
        if not self.connection.is_connected:
            return {'success': False, 'error': 'MT5 غير متصل'}
        
        try:
            symbol = self.connection._normalize_symbol(symbol)
            tick = mt5.symbol_info_tick(symbol)
            if not tick:
                return {'success': False, 'error': 'لا توجد بيانات'}
            
            entry = tick.ask if action == 'BUY' else tick.bid
            
            # حساب ATR
            df = self.connection.get_rates(symbol, mt5.TIMEFRAME_H1, 20)
            if df is not None and len(df) > 14:
                atr = talib.ATR(df['high'], df['low'], df['close'], timeperiod=14).iloc[-1] if len(df) > 14 else 0.002
            else:
                atr = 0.002
            
            if action == 'BUY':
                stop_loss = entry - (1.5 * atr)
                take_profit = entry + (2.5 * atr)
            else:
                stop_loss = entry + (1.5 * atr)
                take_profit = entry - (2.5 * atr)
            
            # حجم الصفقة
            volume = max(Config.MIN_VOLUME, min(Config.MAX_VOLUME, self.connection.balance * Config.RISK_PERCENTAGE / 100 / 1000))
            if not is_main:
                volume = volume * 0.5
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": float(volume),
                "type": mt5.ORDER_TYPE_BUY if action == 'BUY' else mt5.ORDER_TYPE_SELL,
                "price": entry,
                "sl": float(stop_loss),
                "tp": float(take_profit),
                "deviation": 20,
                "magic": 234000,
                "comment": f"Bot-{action}-{'MAIN' if is_main else 'BRANCH'}",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            
            if result.retcode == mt5.TRADE_RETCODE_DONE:
                trade_info = {
                    'symbol': symbol,
                    'action': action,
                    'entry': entry,
                    'volume': volume,
                    'timestamp': datetime.now().isoformat(),
                    'is_main': is_main,
                    'confidence': confidence
                }
                
                if is_main:
                    self.main_trades.append(trade_info)
                    send_telegram_message(f"📊 <b>صفقة رئيسية {action}</b>\n📊 {symbol}\n💰 {entry:.5f}")
                else:
                    self.branch_trades.append(trade_info)
                    send_telegram_message(f"📊 <b>متفرع {len(self.branch_trades)} {action}</b>\n📊 {symbol}\n💰 {entry:.5f}")
                
                self.trades_history.append(trade_info)
                self.daily_trades += 1
                self.last_trade_date = datetime.now()
                
                logger.info(f"✅ صفقة {'رئيسية' if is_main else 'متفرع'} {action} {symbol} بسعر {entry:.5f}")
                return {'success': True, 'entry': entry}
            else:
                return {'success': False, 'error': result.comment}
                
        except Exception as e:
            logger.error(f"❌ خطأ في تنفيذ الصفقة: {e}")
            return {'success': False, 'error': str(e)}

executor = MT5Executor()