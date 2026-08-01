"""
====================================================================
📋 LOGGER - نظام السجلات المتقدم
====================================================================
"""

import logging
import sys
import os
from datetime import datetime

class Logger:
    """نظام سجلات متقدم"""
    
    def __init__(self, name="meme_bot"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # التأكد من وجود مجلد logs
        os.makedirs('logs', exist_ok=True)
        
        # تنسيق السجلات
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # معالج للملف
        file_handler = logging.FileHandler(
            f'logs/{name}.log', 
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        
        # معالج للطرفية
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        
        # إضافة المعالجات
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def info(self, message):
        self.logger.info(message)
    
    def error(self, message):
        self.logger.error(message)
    
    def warning(self, message):
        self.logger.warning(message)
    
    def debug(self, message):
        self.logger.debug(message)

# إنشاء كائن واحد للاستخدام
logger = Logger()