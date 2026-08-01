"""
====================================================================
🔍 ERROR ANALYZER - تحليل الأعطال مع AI
====================================================================
"""

import re
import json
import os
from datetime import datetime, timedelta
from collections import defaultdict
from ..core.logger import logger
from ..core.config import Config

class ErrorAnalyzer:
    """تحليل الأعطال وتقديم حلول مقترحة باستخدام AI"""
    
    def __init__(self):
        self.error_patterns = {
            'connection': {
                'patterns': ['ConnectionError', 'Timeout', 'Failed to connect', 'Network is unreachable'],
                'solution': '🔧 **الحل:** تحقق من اتصال الإنترنت، تأكد من صحة المفاتيح، أعد تشغيل البوت.',
                'severity': 'HIGH'
            },
            'api_limit': {
                'patterns': ['Rate limit', 'Too many requests', '429'],
                'solution': '🔧 **الحل:** قلل عدد الطلبات، استخدم مفاتيح بديلة، انتظر 60 ثانية ثم حاول مرة أخرى.',
                'severity': 'MEDIUM'
            },
            'wallet': {
                'patterns': ['Invalid private key', 'Wallet not found', 'Insufficient balance'],
                'solution': '🔧 **الحل:** تأكد من صحة المفتاح الخاص، تحقق من رصيد المحفظة.',
                'severity': 'CRITICAL'
            },
            'jupiter': {
                'patterns': ['Jupiter API', 'JUP-', 'quote-api.jup.ag'],
                'solution': '🔧 **الحل:** تحقق من صحة مفتاح Jupiter، تأكد من الرمز المدخل، حاول مرة أخرى لاحقاً.',
                'severity': 'HIGH'
            },
            'solana': {
                'patterns': ['Solana RPC', 'Transaction failed', 'Blockhash not found'],
                'solution': '🔧 **الحل:** انتظر بضع ثوانٍ، استخدم RPC بديل، تأكد من أن الشبكة تعمل.',
                'severity': 'HIGH'
            },
            'ai_training': {
                'patterns': ['AI training failed', 'Model not found', 'Pickle error'],
                'solution': '🔧 **الحل:** أعد تدريب النموذج، تحقق من وجود ملف النموذج، حذف الملف التالف وإعادة التدريب.',
                'severity': 'MEDIUM'
            },
            'telegram': {
                'patterns': ['Telegram API', 'Bot token', 'chat_id'],
                'solution': '🔧 **الحل:** تأكد من صحة توكن البوت، تحقق من معرف الدردشة.',
                'severity': 'HIGH'
            },
            'websocket': {
                'patterns': ['WebSocket', 'Connection closed', 'Handshake failed'],
                'solution': '🔧 **الحل:** أعد تشغيل WebSocket، استخدم HTTPS بدلاً من WS، تحقق من المفتاح.',
                'severity': 'MEDIUM'
            }
        }
        self.error_history = []
        self.solutions_cache = {}
        self._load_history()
    
    def _load_history(self):
        try:
            if os.path.exists('logs/error_history.json'):
                with open('logs/error_history.json', 'r') as f:
                    data = json.load(f)
                    self.error_history = data.get('errors', [])
                    self.solutions_cache = data.get('solutions', {})
        except:
            pass
    
    def _save_history(self):
        try:
            os.makedirs('logs', exist_ok=True)
            with open('logs/error_history.json', 'w') as f:
                json.dump({
                    'errors': self.error_history[-1000:],
                    'solutions': self.solutions_cache
                }, f, indent=2)
        except:
            pass
    
    def analyze_error(self, error_message, context=""):
        """تحليل الخطأ وتقديم حل مقترح"""
        error_type = 'unknown'
        solution = '🔧 **حل عام:** تحقق من السجلات، أعد تشغيل البوت، تأكد من الإعدادات.'
        severity = 'LOW'
        
        # تحليل الخطأ
        for err_type, data in self.error_patterns.items():
            for pattern in data['patterns']:
                if pattern.lower() in error_message.lower():
                    error_type = err_type
                    solution = data['solution']
                    severity = data['severity']
                    break
            if error_type != 'unknown':
                break
        
        # تسجيل الخطأ
        error_entry = {
            'timestamp': datetime.now().isoformat(),
            'error_type': error_type,
            'message': error_message[:500],
            'context': context,
            'severity': severity,
            'solution': solution,
            'resolved': False
        }
        self.error_history.append(error_entry)
        self._save_history()
        
        # تخزين الحل في الكاش
        self.solutions_cache[error_type] = solution
        
        return error_entry
    
    def get_daily_report(self):
        """تقرير يومي للأعطال"""
        today = datetime.now().date()
        daily_errors = [
            e for e in self.error_history 
            if datetime.fromisoformat(e['timestamp']).date() == today
        ]
        
        if not daily_errors:
            return {
                'date': today.isoformat(),
                'total_errors': 0,
                'errors': [],
                'summary': '✅ لا توجد أعطال اليوم! البوت يعمل بشكل ممتاز.'
            }
        
        # تحليل الأعطال
        error_types = defaultdict(int)
        severities = defaultdict(int)
        
        for error in daily_errors:
            error_types[error['error_type']] += 1
            severities[error['severity']] += 1
        
        # تحديد المشكلة الأكثر تكراراً
        most_common = max(error_types.items(), key=lambda x: x[1]) if error_types else ('none', 0)
        
        # توليد التقرير
        report = {
            'date': today.isoformat(),
            'total_errors': len(daily_errors),
            'error_types': dict(error_types),
            'severities': dict(severities),
            'most_common_error': most_common[0],
            'most_common_count': most_common[1],
            'errors': daily_errors[-10:],  # آخر 10 أخطاء
            'summary': self._generate_summary(daily_errors)
        }
        
        return report
    
    def _generate_summary(self, errors):
        """توليد ملخص ذكي"""
        if not errors:
            return '✅ لا توجد أعطال!'
        
        # تحليل الأعطال
        error_types = defaultdict(int)
        for error in errors:
            error_types[error['error_type']] += 1
        
        most_common = max(error_types.items(), key=lambda x: x[1])
        
        summary_lines = [
            f"📊 **إحصائيات الأعطال:**",
            f"- عدد الأعطال: {len(errors)}",
            f"- أكثر خطأ: {most_common[0]} (حدث {most_common[1]} مرات)"
        ]
        
        # حلول مقترحة
        if most_common[0] in self.solutions_cache:
            summary_lines.append(f"\n💡 **حل مقترح:** {self.solutions_cache[most_common[0]]}")
        
        return '\n'.join(summary_lines)
    
    def get_solution(self, error_type):
        """الحصول على حل لخطأ معين"""
        return self.solutions_cache.get(error_type, "🔧 لا يوجد حل مخصص، تحقق من السجلات.")
    
    def get_troubleshooting_guide(self):
        """دليل حل المشكلات الشامل"""
        guide = "🔧 **دليل حل المشكلات:**\n\n"
        
        for err_type, data in self.error_patterns.items():
            guide += f"**{err_type.upper()}**\n"
            guide += f"📌 {data['solution']}\n"
            guide += f"⚠️ الخطورة: {data['severity']}\n\n"
        
        return guide
    
    def mark_resolved(self, error_id):
        """تحديد خطأ كـ 'تم الحل'"""
        for error in self.error_history:
            if error.get('id') == error_id:
                error['resolved'] = True
                self._save_history()
                return True
        return False

# إنشاء كائن واحد
error_analyzer = ErrorAnalyzer()