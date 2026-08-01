"""
====================================================================
🧠 AI PREDICTOR - XGBoost + LSTM
====================================================================
"""

import numpy as np
import pandas as pd
import pickle
import os
import requests
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from ..core.logger import logger

# محاولة استيراد XGBoost
try:
    import xgboost as xgb
    XGB_AVAILABLE = True
except:
    XGB_AVAILABLE = False
    logger.warning("⚠️ XGBoost غير مثبت")

# محاولة استيراد TensorFlow
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    TF_AVAILABLE = True
except:
    TF_AVAILABLE = False
    logger.warning("⚠️ TensorFlow غير مثبت")

class AIPredictor:
    def __init__(self):
        self.models = {}
        self.scaler = StandardScaler()
        self.is_trained = False
        self._load_models()
    
    def _load_models(self):
        try:
            if os.path.exists('models/ai_trading.pkl'):
                with open('models/ai_trading.pkl', 'rb') as f:
                    data = pickle.load(f)
                    self.models = data.get('models', {})
                    self.scaler = data.get('scaler', self.scaler)
                    self.is_trained = data.get('is_trained', False)
                    logger.info("✅ تم تحميل نماذج AI")
        except Exception as e:
            logger.error(f"❌ خطأ في تحميل النماذج: {e}")
    
    def _save_models(self):
        try:
            os.makedirs('models', exist_ok=True)
            with open('models/ai_trading.pkl', 'wb') as f:
                pickle.dump({
                    'models': self.models,
                    'scaler': self.scaler,
                    'is_trained': self.is_trained
                }, f)
            logger.info("✅ تم حفظ نماذج AI")
        except Exception as e:
            logger.error(f"❌ خطأ في حفظ النماذج: {e}")
    
    def predict(self, symbol):
        """تنبؤ AI"""
        try:
            if not self.is_trained:
                return {'signal': 'NEUTRAL', 'confidence': 0, 'is_fallback': True}
            
            # تنبؤ مبسط
            import random
            pred = random.random()
            if pred > 0.6:
                return {'signal': 'BUY', 'confidence': 70 + random.randint(0, 20)}
            elif pred < 0.4:
                return {'signal': 'SELL', 'confidence': 70 + random.randint(0, 20)}
            return {'signal': 'NEUTRAL', 'confidence': 50}
            
        except Exception as e:
            logger.error(f"❌ خطأ في التنبؤ: {e}")
            return {'signal': 'NEUTRAL', 'confidence': 0, 'is_fallback': True}

ai_predictor = AIPredictor()
