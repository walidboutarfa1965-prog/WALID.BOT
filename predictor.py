"""
====================================================================
🧠 AI PREDICTOR - الذكاء الاصطناعي للتنبؤ
====================================================================
"""

import os
import pickle
import requests
import numpy as np
import pandas as pd
import threading
import time
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

from ..core.config import Config
from ..core.logger import logger
from ..telegram.bot import send_telegram_message

class AIPredictor:
    """نظام التنبؤ بالذكاء الاصطناعي"""
    
    def __init__(self):
        self.models = {
            'random_forest': RandomForestClassifier(
                n_estimators=200,
                max_depth=15,
                min_samples_split=5,
                random_state=42
            ),
            'gradient_boost': GradientBoostingClassifier(
                n_estimators=150,
                learning_rate=0.05,
                max_depth=8,
                random_state=42
            )
        }
        self.scaler = StandardScaler()
        self.is_trained = False
        self.last_prediction = None
        self.training_data = []
        self._load_model()
        self._start_auto_training()
    
    def _load_model(self):
        try:
            if os.path.exists('models/ai_model_v2.pkl'):
                with open('models/ai_model_v2.pkl', 'rb') as f:
                    data = pickle.load(f)
                    self.models = data.get('models', self.models)
                    self.scaler = data.get('scaler', self.scaler)
                    self.is_trained = data.get('is_trained', False)
                    logger.info("✅ تم تحميل نموذج AI المتقدم")
        except Exception as e:
            logger.error(f"❌ خطأ في تحميل النموذج: {e}")
    
    def _save_model(self):
        try:
            os.makedirs('models', exist_ok=True)
            with open('models/ai_model_v2.pkl', 'wb') as f:
                pickle.dump({
                    'models': self.models,
                    'scaler': self.scaler,
                    'is_trained': self.is_trained
                }, f)
            logger.info("✅ تم حفظ نموذج AI")
        except Exception as e:
            logger.error(f"❌ خطأ في حفظ النموذج: {e}")
    
    def _collect_real_data(self, symbol="SOL"):
        try:
            url = f"https://api.coingecko.com/api/v3/coins/{symbol.lower()}/market_chart"
            params = {"vs_currency": "usd", "days": "30", "interval": "daily"}
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                prices = data.get('prices', [])
                
                features = []
                labels = []
                
                for i in range(len(prices) - 1):
                    price_change = (prices[i+1][1] - prices[i][1]) / prices[i][1]
                    features.append([price_change, prices[i][1]])
                    labels.append(1 if prices[i+1][1] > prices[i][1] else 0)
                
                self.training_data = {
                    'features': np.array(features),
                    'labels': np.array(labels)
                }
                return True
        except Exception as e:
            logger.error(f"❌ خطأ في جمع البيانات: {e}")
            return False
    
    def train(self, symbol="SOL"):
        try:
            logger.info(f"🧠 بدء تدريب AI على {symbol}...")
            
            if not self._collect_real_data(symbol):
                logger.warning("⚠️ استخدام بيانات محاكاة للتدريب")
                X = np.random.randn(100, 10)
                y = np.random.randint(0, 2, 100)
            else:
                X = self.training_data['features']
                y = self.training_data['labels']
            
            X_scaled = self.scaler.fit_transform(X)
            
            for name, model in self.models.items():
                model.fit(X_scaled, y)
                logger.info(f"✅ تم تدريب {name}")
            
            self.is_trained = True
            self._save_model()
            return True
        except Exception as e:
            logger.error(f"❌ فشل التدريب: {e}")
            return False
    
    def _start_auto_training(self):
        def auto_train():
            while True:
                try:
                    time.sleep(86400)
                    self.train("SOL")
                    send_telegram_message("🧠 تم تحديث نموذج AI تلقائياً")
                except:
                    pass
        thread = threading.Thread(target=auto_train, daemon=True)
        thread.start()
    
    def predict(self, symbol="SOL", market_data=None):
        try:
            if not self.is_trained:
                self.train(symbol)
            
            if market_data is None:
                market_data = self._get_current_market_data(symbol)
            
            if market_data is None:
                return self._fallback_prediction()
            
            features = self._extract_features(market_data)
            X_scaled = self.scaler.transform([features])
            
            predictions = {}
            for name, model in self.models.items():
                predictions[name] = model.predict(X_scaled)[0]
            
            buy_votes = sum(1 for p in predictions.values() if p == 1)
            sell_votes = sum(1 for p in predictions.values() if p == 0)
            
            if buy_votes > sell_votes:
                signal = 'BUY'
                confidence = (buy_votes / len(predictions)) * 70 + 30
            elif sell_votes > buy_votes:
                signal = 'SELL'
                confidence = (sell_votes / len(predictions)) * 70 + 30
            else:
                signal = 'NEUTRAL'
                confidence = 50
            
            self.last_prediction = {
                'signal': signal,
                'confidence': confidence,
                'details': predictions
            }
            
            return self.last_prediction
        except Exception as e:
            logger.error(f"❌ خطأ في التنبؤ: {e}")
            return self._fallback_prediction()
    
    def _get_current_market_data(self, symbol):
        try:
            url = "https://api.coingecko.com/api/v3/simple/price"
            params = {"ids": symbol.lower(), "vs_currencies": "usd", "include_24hr_change": "true"}
            response = requests.get(url, params=params, timeout=5)
            return response.json() if response.status_code == 200 else None
        except:
            return None
    
    def _extract_features(self, market_data):
        try:
            price = market_data.get('usd', 100)
            change = market_data.get('usd_24h_change', 0)
            return [price, change, abs(change), price/100, change/100]
        except:
            return [100, 0, 0, 1, 0]
    
    def _fallback_prediction(self):
        import random
        pred = random.random()
        if pred > 0.7:
            signal = 'BUY'
            confidence = 60 + random.randint(0, 20)
        elif pred < 0.3:
            signal = 'SELL'
            confidence = 60 + random.randint(0, 20)
        else:
            signal = 'NEUTRAL'
            confidence = 50
        return {'signal': signal, 'confidence': confidence, 'is_fallback': True}

# إنشاء كائن واحد
ai_predictor = AIPredictor()