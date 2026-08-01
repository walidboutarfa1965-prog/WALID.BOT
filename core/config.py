"""
====================================================================
🔐 CONFIGURATION - الإعدادات والمفاتيح
====================================================================
"""

import os
from dotenv import load_dotenv

# تحميل المتغيرات من .env
load_dotenv()

class Config:
    """جميع إعدادات البوت"""
    
    # ============================================================
    # 📱 تلغرام
    # ============================================================
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "8987416051:AAGJhTb_JcvWMt03gaDnTzO7C0EZcN7ze1A")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "8521362185")
    
    # ============================================================
    # 🔑 APIs الرئيسية
    # ============================================================
    NANSEN_API_KEY = os.getenv("NANSEN_API_KEY", "FQ6z5nZW2vZHPze9QUmfDNdG4SYxyHciZy3BnZmdrLPV")
    LOOKONCHAIN_USER_ID = os.getenv("LOOKONCHAIN_USER_ID", "6070")
    LOOKONCHAIN_API_KEY = os.getenv("LOOKONCHAIN_API_KEY", "LookA47XJB")
    BIRDEYE_API_KEY = os.getenv("BIRDEYE_API_KEY", "7eReNQVpirDaqBYtnJjz3R5aFNpJx9nLRKFRnc5GgMk9")
    DEXCHECK_API_KEY = os.getenv("DEXCHECK_API_KEY", "cfat_1uUCNy6tw5bypdhWyNRT7IH41FqGeCqWqWiuBDdH455b8d3f")
    COINMARKETCAP_API_KEY = os.getenv("COINMARKETCAP_API_KEY", "4a0639ab9bca4d0ba8f5bfad988541b5")
    DEBANK_API_KEY = os.getenv("DEBANK_API_KEY", "9f8e04d5b353266e0f17e9e8c2aa8048864d437e")
    ARKHAM_API_KEY = os.getenv("ARKHAM_API_KEY", "982a4b5c-bb4b-4d95-8515-36359616ad92")
    JUPITER_API_KEY = os.getenv("JUPITER_API_KEY", "960d03dc-d053-44c4-902f-54d41303f953")
    HELIUS_API_KEY = os.getenv("HELIUS_API_KEY", "kBP5maJIPYBa01DMw7qg8X0R7Y8B7R0h")
    RUGCHECK_API_KEY = os.getenv("RUGCHECK_API_KEY", "843053b5-4fe6-4825-a4aa-834ee26fb009")
    PUMPFUN_USERNAME = os.getenv("PUMPFUN_USERNAME", "wildmanta39973")
    QUICKNODE_API_KEY = os.getenv("QUICKNODE_API_KEY", "QN_1370cbc066ef42bc9756b3b2d293b0f6")
    COINSTATS_API_KEY = os.getenv("COINSTATS_API_KEY", "a5ef366949b8580d0b16ec1433ca17ed7f9766f84fc7")
    COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY", "CG-74o4mCfE7drG6FUtMJfbD2Pj")
    HELLOMOON_API_KEY = os.getenv("HELLOMOON_API_KEY", "d2eaf718-dce5-4489-8be0-faf447dd511c")
    SOLSCAN_API_KEY = os.getenv("SOLSCAN_API_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJjcmVhdGVkQXQiOjE3ODM1MzUwMDkwMzEsImVtYWlsIjoid2FsaWRib3V0YXJmYTE5NjVAZ21haWwuY29tIiwiYWN0aW9uIjoidG9rZW4tYXBpIiwiYXBpVmVyc2lvbiI6InYyIiwiaWF0IjoxNzgzNTM1MDA5fQ.2RLfJBEHJ8J31sOiPj6uU2XxuIcnA0vxioUYTd06rQ4")
    SHYFT_API_KEY = os.getenv("SHYFT_API_KEY", "Ne-3SvRjcwWjRzxq")
    SHYFT_RPC_URL = os.getenv("SHYFT_RPC_URL", "https://rpc.shyft.to?api_key=Ne-3SvRjcwWjRzxq")
    
    # ============================================================
    # 💰 المحفظة
    # ============================================================
    PHANTOM_WALLET = os.getenv("PHANTOM_WALLET", "9UK7FfLFvM9ofk2K3qTjKRmr1sCWsvPJuBsqYxvxJLhw")
    PRIVATE_KEY = os.getenv("PRIVATE_KEY", "2y3FSrhDQBNFoFwj2h69YPdiHtptaBoysyDfeFqKxn2J3CdbGnbLMwpXZfHVUr5jNcVki7DWhX6ad3PWbefgbndo")
    
    # ============================================================
    # ⚙️ إعدادات البوت
    # ============================================================
    MAX_RETRIES = int(os.getenv("MAX_RETRIES", 5))
    RETRY_DELAY = int(os.getenv("RETRY_DELAY", 2))
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", 30))
    MAX_POSITIONS = int(os.getenv("MAX_POSITIONS", 5))
    MAX_DAILY_LOSS = float(os.getenv("MAX_DAILY_LOSS", 100))
    MAX_POSITION_SIZE = float(os.getenv("MAX_POSITION_SIZE", 0.5))
    PORT = int(os.getenv("PORT", 5001))
    
    # ============================================================
    # 🌐 RPC URLs
    # ============================================================
    HELIUS_RPC = f"https://mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"
    QUICKNODE_RPC = f"https://cool-wispy-needle.solana-testnet.quiknode.pro/6f0e7b212075fb743d1e1f617d9337ce34e219ec/"
    SHYFT_RPC = SHYFT_RPC_URL