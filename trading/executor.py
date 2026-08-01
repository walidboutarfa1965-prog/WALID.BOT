"""
====================================================================
⚡ TRADE EXECUTOR - تنفيذ الصفقات (حقيقي مع Jupiter)
====================================================================
"""

import base58
import requests
import threading
import time
from datetime import datetime
from solana.rpc.api import Client
from solana.keypair import Keypair
from solana.publickey import PublicKey
from solana.transaction import Transaction

from ..core.config import Config
from ..core.logger import logger
from ..telegram.bot import send_telegram_message

class TradeExecutor:
    """تنفيذ الصفقات الحقيقي عبر Jupiter"""
    
    def __init__(self):
        self.solana_client = Client(Config.HELIUS_RPC)
        self.wallet_keypair = None
        self._load_wallet()
        self.active_trades = []
        self.trade_history = []
        self.simulation_mode = True  # ❗ True = محاكاة، False = حقيقي
    
    def _load_wallet(self):
        try:
            private_key_bytes = base58.b58decode(Config.PRIVATE_KEY)
            self.wallet_keypair = Keypair.from_secret_key(private_key_bytes)
            logger.info(f"✅ تم تحميل المحفظة: {self.wallet_keypair.public_key}")
            return True
        except Exception as e:
            logger.error(f"❌ خطأ في تحميل المحفظة: {e}")
            return False
    
    def get_balance(self):
        try:
            balance = self.solana_client.get_balance(self.wallet_keypair.public_key)
            return balance['result']['value'] / 1e9
        except:
            return 0
    
    def get_quote(self, input_mint, output_mint, amount):
        try:
            url = "https://quote-api.jup.ag/v6/quote"
            params = {
                "inputMint": input_mint,
                "outputMint": output_mint,
                "amount": amount,
                "slippageBps": 100
            }
            response = requests.get(url, params=params, timeout=10)
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            logger.error(f"❌ خطأ في جلب السعر: {e}")
            return None
    
    def execute_swap(self, input_mint, output_mint, amount):
        """تنفيذ صفقة حقيقي عبر Jupiter"""
        try:
            # وضع المحاكاة
            if self.simulation_mode:
                logger.info("🔄 [محاكاة] تنفيذ صفقة")
                return {
                    "success": True,
                    "simulated": True,
                    "message": "✅ محاكاة ناجحة (التداول الحقيقي معطل)"
                }
            
            # 1. جلب عرض السعر
            quote = self.get_quote(input_mint, output_mint, amount)
            if not quote:
                return {"success": False, "error": "فشل في جلب السعر"}
            
            # 2. إنشاء المعاملة
            swap_url = "https://quote-api.jup.ag/v6/swap"
            payload = {
                "quoteResponse": quote,
                "userPublicKey": str(self.wallet_keypair.public_key),
                "wrapAndUnwrapSol": True,
                "dynamicComputeUnitLimit": True
            }
            
            response = requests.post(swap_url, json=payload, timeout=10)
            if response.status_code != 200:
                return {"success": False, "error": "فشل في إنشاء المعاملة"}
            
            swap_data = response.json()
            
            # 3. توقيع المعاملة ✅
            tx_data = base58.b58decode(swap_data['swapTransaction'])
            tx = Transaction.deserialize(tx_data)
            tx.sign(self.wallet_keypair)
            
            # 4. إرسال المعاملة ✅
            result = self.solana_client.send_transaction(tx, self.wallet_keypair)
            
            if result['result']:
                trade_info = {
                    "success": True,
                    "txid": result['result'],
                    "input_mint": input_mint,
                    "output_mint": output_mint,
                    "amount": amount,
                    "timestamp": datetime.now().isoformat()
                }
                self.trade_history.append(trade_info)
                logger.info(f"✅ تم تنفيذ الصفقة: {result['result'][:16]}...")
                send_telegram_message(f"✅ <b>صفقة منفذة!</b>\n🔗 TX: {result['result'][:16]}...")
                return trade_info
            
            return {"success": False, "error": "فشل إرسال المعاملة"}
            
        except Exception as e:
            logger.error(f"❌ خطأ في التنفيذ: {e}")
            return {"success": False, "error": str(e)}
    
    def buy_token(self, token_address, sol_amount=0.5):
        sol_mint = "So11111111111111111111111111111111111111112"
        amount = int(sol_amount * 1e9)
        return self.execute_swap(sol_mint, token_address, amount)
    
    def sell_token(self, token_address, token_amount):
        sol_mint = "So11111111111111111111111111111111111111112"
        amount = int(token_amount * 1e6)
        return self.execute_swap(token_address, sol_mint, amount)
    
    def enable_real_trading(self):
        self.simulation_mode = False
        logger.warning("⚠️ تم تفعيل التداول الحقيقي!")
        send_telegram_message("⚠️ <b>تم تفعيل التداول الحقيقي!</b>")
    
    def disable_real_trading(self):
        self.simulation_mode = True
        logger.info("ℹ️ تم تعطيل التداول الحقيقي - وضع المحاكاة")
        send_telegram_message("ℹ️ تم تعطيل التداول الحقيقي - وضع المحاكاة")

# إنشاء كائن واحد
trade_executor = TradeExecutor()