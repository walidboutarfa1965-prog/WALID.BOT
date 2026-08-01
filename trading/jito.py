"""
====================================================================
⚡ JITO INTEGRATION - تسريع المعاملات
====================================================================
"""

import requests
import json
import time
import threading
from ..core.logger import logger
from ..telegram.bot import send_telegram_message

class JitoClient:
    """عميل Jito لتسريع المعاملات"""
    
    def __init__(self):
        self.bundles_url = "https://mainnet.block-engine.jito.wtf/api/v1/bundles"
        self.transactions_url = "https://mainnet.block-engine.jito.wtf/api/v1/transactions"
        self.is_active = True
        self.last_bundle_id = None
        
        self.tip_accounts = [
            "DttWaMuVvT2ZR6iBJT6JFhRWokLw7goSkRk6FouN9xLx",
            "96gYZGLnJYVFmbjzopPSU6QiEV5fGqZNyN9nmNhvrZU5",
            "HFqU5x63VTqvQss8hp11i4wVV8bD44PvwucfZ2bU7gRe",
            "Cw8CFyM9FkoMi7K7Crf6HNQqf4uEMzpKw6QNghXLvLkY"
        ]
    
    def send_bundle(self, signed_transactions):
        try:
            payload = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "sendBundle",
                "params": [signed_transactions]
            }
            
            response = requests.post(self.bundles_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                bundle_id = result.get('result')
                if bundle_id:
                    self.last_bundle_id = bundle_id
                    logger.info(f"✅ حزمة Jito مرسلة: {bundle_id[:16]}...")
                    return bundle_id
                return None
            return None
        except Exception as e:
            logger.error(f"❌ Jito خطأ: {e}")
            return None
    
    def get_random_tip_account(self):
        import random
        return random.choice(self.tip_accounts)

# إنشاء كائن واحد
jito = JitoClient()