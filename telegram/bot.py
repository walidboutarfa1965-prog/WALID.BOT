"""
====================================================================
📱 TELEGRAM BOT - بوت تلغرام
====================================================================
"""

import requests
import time
from ..core.config import Config
from ..core.logger import logger
from .handlers import process_command

def send_telegram_message(message):
    try:
        url = f"https://api.telegram.org/bot{Config.TELEGRAM_TOKEN}/sendMessage"
        data = {"chat_id": Config.TELEGRAM_CHAT_ID, "text": message, "parse_mode": "HTML"}
        response = requests.post(url, data=data, timeout=10)
        return response.ok
    except Exception as e:
        logger.error(f"❌ خطأ في إرسال رسالة تلغرام: {e}")
        return False

def telegram_listener():
    offset = None
    
    while True:
        try:
            url = f"https://api.telegram.org/bot{Config.TELEGRAM_TOKEN}/getUpdates"
            params = {"timeout": 30, "offset": offset}
            response = requests.get(url, params=params, timeout=60)
            
            if response.ok:
                updates = response.json().get("result", [])
                for update in updates:
                    offset = update["update_id"] + 1
                    if "message" in update and "text" in update["message"]:
                        text = update["message"]["text"]
                        response_text = process_command(text)
                        send_telegram_message(response_text)
            
            time.sleep(1)
        except Exception as e:
            logger.error(f"❌ خطأ في مستمع تلغرام: {e}")
            time.sleep(5)