"""
====================================================================
🏛️ BOT MANAGER PRO - لوحة تحكم متكاملة (نسخة حقيقية)
====================================================================
"""

from flask import Flask, render_template_string, jsonify, request
import requests
import threading
import time
from datetime import datetime
import json
import os

app = Flask(__name__)

# ============================================================
# 📊 إعدادات البوتات
# ============================================================

TRADING_BOT_URL = "http://localhost:5000"
MEME_BOT_URL = "http://localhost:5001"

# ============================================================
# 📋 سجل الأحداث والأخطاء
# ============================================================

class BotMonitor:
    def __init__(self):
        self.logs = []
        self.errors = []
        self.connections = {
            'mt5': {'status': False, 'last_check': None, 'error': None, 'balance': 0},
            'exness': {'status': False, 'last_check': None, 'error': None},
            'tradingview': {'status': False, 'last_check': None, 'error': None},
            'investing': {'status': False, 'last_check': None, 'error': None},
            'solana': {'status': False, 'last_check': None, 'error': None, 'balance': 0},
            'helius': {'status': False, 'last_check': None, 'error': None},
            'jupiter': {'status': False, 'last_check': None, 'error': None}
        }
        self.bots_status = {
            'trading': {'active': False, 'balance': 0, 'trades': 0},
            'meme': {'active': False, 'balance': 0, 'trades': 0}
        }
    
    def add_log(self, message, level='INFO'):
        self.logs.append({
            'time': datetime.now().isoformat(),
            'message': message,
            'level': level
        })
        if len(self.logs) > 200:
            self.logs = self.logs[-200:]
    
    def add_error(self, error, source):
        self.errors.append({
            'time': datetime.now().isoformat(),
            'error': error,
            'source': source
        })
        if len(self.errors) > 50:
            self.errors = self.errors[-50:]
    
    def update_connection(self, name, status, error=None, balance=None):
        self.connections[name]['status'] = status
        self.connections[name]['last_check'] = datetime.now().isoformat()
        if error:
            self.connections[name]['error'] = error
        if balance is not None:
            self.connections[name]['balance'] = balance

monitor = BotMonitor()

# ============================================================
# 🔍 التحقق من جميع الاتصالات (حقيقي)
# ============================================================

def check_all_connections():
    """التحقق من جميع الاتصالات في الخلفية"""
    while True:
        try:
            # ============================================================
            # 1. التحقق من MT5 و Exness (عبر بوت التداول)
            # ============================================================
            try:
                r = requests.get(f"{TRADING_BOT_URL}/api/status", timeout=5)
                if r.status_code == 200:
                    data = r.json()
                    
                    # MT5
                    mt5_status = data.get('mt5_connected', False)
                    monitor.update_connection('mt5', mt5_status, balance=data.get('balance', 0))
                    
                    # Exness
                    exness_status = data.get('exness_connected', False)
                    monitor.update_connection('exness', exness_status)
                    
                    if mt5_status:
                        monitor.add_log(f"✅ MT5 متصل | الرصيد: {data.get('balance', 0):.2f} USDT")
                    else:
                        monitor.add_log("⚠️ MT5 غير متصل", 'WARNING')
                    
                    if exness_status:
                        monitor.add_log("✅ Exness متصل")
                    else:
                        monitor.add_log("⚠️ Exness غير متصل", 'WARNING')
                    
                    # تحديث حالة بوت التداول
                    monitor.bots_status['trading']['active'] = mt5_status
                    monitor.bots_status['trading']['balance'] = data.get('balance', 0)
                    monitor.bots_status['trading']['trades'] = data.get('trades_count', 0)
                    
                else:
                    monitor.update_connection('mt5', False, f"HTTP {r.status_code}")
                    monitor.update_connection('exness', False, f"HTTP {r.status_code}")
                    monitor.add_error(f"MT5/Exness غير متصل: HTTP {r.status_code}", 'trading_bot')
                    
            except requests.exceptions.ConnectionError:
                monitor.update_connection('mt5', False, "لا يمكن الاتصال بالبوت")
                monitor.update_connection('exness', False, "لا يمكن الاتصال بالبوت")
                monitor.add_error("بوت التداول غير متصل", 'trading_bot')
            except Exception as e:
                monitor.update_connection('mt5', False, str(e))
                monitor.update_connection('exness', False, str(e))
                monitor.add_error(f"MT5/Exness: {str(e)}", 'trading_bot')

            # ============================================================
            # 2. التحقق من TradingView (عبر Webhook)
            # ============================================================
            try:
                r = requests.get(f"{TRADING_BOT_URL}/api/tradingview_status", timeout=3)
                if r.status_code == 200:
                    data = r.json()
                    tv_status = data.get('connected', False)
                    monitor.update_connection('tradingview', tv_status)
                    
                    if tv_status:
                        monitor.add_log("✅ TradingView متصل")
                    else:
                        monitor.add_log("⚠️ TradingView غير متصل (في انتظار إشارة)", 'WARNING')
                else:
                    monitor.update_connection('tradingview', False, f"HTTP {r.status_code}")
                    monitor.add_error(f"TradingView: HTTP {r.status_code}", 'tradingview')
            except:
                monitor.update_connection('tradingview', False, "غير متاح")
                monitor.add_log("⚠️ TradingView غير متاح", 'WARNING')

            # ============================================================
            # 3. التحقق من Investing.com (RSS)
            # ============================================================
            try:
                r = requests.get(f"{TRADING_BOT_URL}/api/investing_status", timeout=3)
                if r.status_code == 200:
                    data = r.json()
                    inv_status = data.get('connected', False)
                    monitor.update_connection('investing', inv_status)
                    
                    if inv_status:
                        monitor.add_log("✅ Investing.com متصل")
                    else:
                        monitor.add_log("⚠️ Investing.com غير متصل", 'WARNING')
                else:
                    monitor.update_connection('investing', False, f"HTTP {r.status_code}")
                    monitor.add_error(f"Investing.com: HTTP {r.status_code}", 'investing')
            except:
                monitor.update_connection('investing', False, "غير متاح")
                monitor.add_log("⚠️ Investing.com غير متاح", 'WARNING')

            # ============================================================
            # 4. التحقق من Solana و Helius و Jupiter (عبر بوت الميم)
            # ============================================================
            try:
                r = requests.get(f"{MEME_BOT_URL}/api/status", timeout=5)
                if r.status_code == 200:
                    data = r.json()
                    
                    # Solana
                    solana_status = data.get('active', False)
                    monitor.update_connection('solana', solana_status, balance=data.get('balance', 0))
                    
                    # Helius
                    helius_status = data.get('helius_connected', False)
                    monitor.update_connection('helius', helius_status)
                    
                    # Jupiter
                    jupiter_status = data.get('jupiter_connected', False)
                    monitor.update_connection('jupiter', jupiter_status)
                    
                    if solana_status:
                        monitor.add_log(f"✅ Solana متصل | الرصيد: {data.get('balance', 0):.4f} SOL")
                    else:
                        monitor.add_log("⚠️ Solana غير متصل", 'WARNING')
                    
                    if helius_status:
                        monitor.add_log("✅ Helius RPC متصل")
                    else:
                        monitor.add_log("⚠️ Helius RPC غير متصل", 'WARNING')
                    
                    if jupiter_status:
                        monitor.add_log("✅ Jupiter API متصل")
                    else:
                        monitor.add_log("⚠️ Jupiter API غير متصل", 'WARNING')
                    
                    # تحديث حالة بوت الميم
                    monitor.bots_status['meme']['active'] = solana_status
                    monitor.bots_status['meme']['balance'] = data.get('balance', 0)
                    monitor.bots_status['meme']['trades'] = data.get('trades_count', 0)
                    
                else:
                    monitor.update_connection('solana', False, f"HTTP {r.status_code}")
                    monitor.update_connection('helius', False, f"HTTP {r.status_code}")
                    monitor.update_connection('jupiter', False, f"HTTP {r.status_code}")
                    monitor.add_error(f"Solana غير متصل: HTTP {r.status_code}", 'meme_bot')
                    
            except requests.exceptions.ConnectionError:
                monitor.update_connection('solana', False, "لا يمكن الاتصال بالبوت")
                monitor.update_connection('helius', False, "لا يمكن الاتصال بالبوت")
                monitor.update_connection('jupiter', False, "لا يمكن الاتصال بالبوت")
                monitor.add_error("بوت الميم غير متصل", 'meme_bot')
            except Exception as e:
                monitor.update_connection('solana', False, str(e))
                monitor.update_connection('helius', False, str(e))
                monitor.update_connection('jupiter', False, str(e))
                monitor.add_error(f"Solana: {str(e)}", 'meme_bot')

        except Exception as e:
            monitor.add_error(f"خطأ في فحص الاتصالات: {e}", 'system')

        time.sleep(10)

# ============================================================
# 🎯 الإشارة المتكاملة
# ============================================================

def get_integrated_signal():
    signals = []
    confidences = []

    # إشارة بوت التداول
    try:
        r = requests.get(f"{TRADING_BOT_URL}/api/analyze/EURUSDm", timeout=3)
        if r.status_code == 200:
            data = r.json()
            if data.get('signal') != 'NEUTRAL':
                signals.append(data['signal'])
                confidences.append(data.get('confidence', 50))
    except:
        pass

    # إشارة بوت الميم
    try:
        r = requests.get(f"{MEME_BOT_URL}/api/predict?symbol=SOL", timeout=3)
        if r.status_code == 200:
            data = r.json()
            pred = data.get('prediction', {})
            if pred.get('signal') != 'NEUTRAL':
                signals.append(pred['signal'])
                confidences.append(pred.get('confidence', 50))
    except:
        pass

    if not signals:
        return {'signal': 'NEUTRAL', 'confidence': 0}

    buy_count = signals.count('BUY')
    sell_count = signals.count('SELL')

    if buy_count > sell_count:
        return {
            'signal': 'BUY',
            'confidence': min(sum(confidences) / len(confidences) + 10, 95)
        }
    elif sell_count > buy_count:
        return {
            'signal': 'SELL',
            'confidence': min(sum(confidences) / len(confidences) + 10, 95)
        }

    return {'signal': 'NEUTRAL', 'confidence': 0}

# ============================================================
# 🌐 Routes
# ============================================================

@app.route('/')
def dashboard():
    signal = get_integrated_signal()
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🏛️ Bot Manager Pro</title>
        <style>
            *{margin:0;padding:0;box-sizing:border-box}
            body{font-family:'Segoe UI',sans-serif;background:linear-gradient(135deg,#0a0e17,#1a2a3a);color:#e0e0e0;padding:20px;min-height:100vh}
            .container{max-width:1400px;margin:0 auto}
            .header{background:linear-gradient(135deg,#111927,#1a2a3a);padding:20px;border-radius:15px;border:1px solid #2a3a4a;margin-bottom:20px;text-align:center}
            .header h1{color:#00d4ff;font-size:32px}
            .header h1 span{color:#ffd700;font-size:14px}
            .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:15px}
            .card{background:#111927;padding:18px;border-radius:12px;border:1px solid #1a2a3a}
            .card h3{color:#00d4ff;margin-bottom:10px;font-size:16px}
            .status{display:inline-block;padding:3px 12px;border-radius:12px;font-size:12px;font-weight:bold}
            .status-online{background:#00e676;color:#000}
            .status-offline{background:#ff5252;color:#fff}
            .status-waiting{background:#ffd700;color:#000}
            .metric{display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #1a2a3a;font-size:13px}
            .metric .label{color:#7a8a9e}
            .metric .value{color:#e0e0e0;font-weight:bold}
            .logs-container{max-height:150px;overflow-y:auto;font-size:12px;font-family:monospace;background:#0a0e17;padding:10px;border-radius:8px;margin-top:10px}
            .log-info{color:#7a8a9e}
            .log-success{color:#00e676}
            .log-error{color:#ff5252}
            .log-warning{color:#ffd700}
            .footer{text-align:center;color:#4a5a6e;padding:20px;border-top:1px solid #1a2a3a;margin-top:20px}
            .btn{padding:8px 16px;border:none;border-radius:6px;font-weight:600;cursor:pointer;margin:3px}
            .btn-refresh{background:#00d4ff;color:#000}
            .refresh-time{color:#4a5a6e;font-size:12px;margin-top:5px}
            .badge{display:inline-block;padding:2px 10px;border-radius:10px;font-size:11px;font-weight:bold}
            .badge-green{background:#00e676;color:#000}
            .badge-red{background:#ff5252;color:#fff}
            .badge-yellow{background:#ffd700;color:#000}
            .signal-box{font-size:24px;font-weight:bold;padding:12px;border-radius:8px;text-align:center;margin:10px 0}
            .signal-buy{background:rgba(0,230,118,0.2);color:#00e676;border:1px solid #00e676}
            .signal-sell{background:rgba(255,82,82,0.2);color:#ff5252;border:1px solid #ff5252}
            .signal-neutral{background:rgba(255,215,0,0.2);color:#ffd700;border:1px solid #ffd700}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🏛️ Bot Manager Pro <span>v3.0</span></h1>
                <p style="color:#7a8a9e;">مراقبة جميع الاتصالات والصفقات والأخطاء</p>
                <p class="refresh-time">🕐 {{ now.strftime('%Y-%m-%d %H:%M:%S') }}</p>
            </div>

            <div class="grid">
                <!-- بطاقة الاتصالات -->
                <div class="card">
                    <h3>🔗 حالة الاتصالات</h3>
                    <div class="metric">
                        <span class="label">📈 MT5 (Exness)</span>
                        <span>
                            <span class="status {{ 'status-online' if conn.mt5.status else 'status-offline' }}">
                                {{ 'متصل' if conn.mt5.status else 'غير متصل' }}
                            </span>
                            {% if conn.mt5.balance %} 💰 {{ "%.2f"|format(conn.mt5.balance) }} USDT{% endif %}
                        </span>
                    </div>
                    <div class="metric">
                        <span class="label">🏦 Exness</span>
                        <span>
                            <span class="status {{ 'status-online' if conn.exness.status else 'status-offline' }}">
                                {{ 'متصل' if conn.exness.status else 'غير متصل' }}
                            </span>
                        </span>
                    </div>
                    <div class="metric">
                        <span class="label">📊 TradingView</span>
                        <span>
                            <span class="status {{ 'status-online' if conn.tradingview.status else 'status-waiting' }}">
                                {{ 'متصل' if conn.tradingview.status else 'في انتظار' }}
                            </span>
                        </span>
                    </div>
                    <div class="metric">
                        <span class="label">📰 Investing.com</span>
                        <span>
                            <span class="status {{ 'status-online' if conn.investing.status else 'status-waiting' }}">
                                {{ 'متصل' if conn.investing.status else 'في انتظار' }}
                            </span>
                        </span>
                    </div>
                    <div class="metric">
                        <span class="label">🪙 Solana</span>
                        <span>
                            <span class="status {{ 'status-online' if conn.solana.status else 'status-offline' }}">
                                {{ 'متصل' if conn.solana.status else 'غير متصل' }}
                            </span>
                            {% if conn.solana.balance %} 💰 {{ "%.4f"|format(conn.solana.balance) }} SOL{% endif %}
                        </span>
                    </div>
                    <div class="metric">
                        <span class="label">⚡ Helius RPC</span>
                        <span>
                            <span class="status {{ 'status-online' if conn.helius.status else 'status-offline' }}">
                                {{ 'متصل' if conn.helius.status else 'غير متصل' }}
                            </span>
                        </span>
                    </div>
                    <div class="metric" style="border-bottom:none;">
                        <span class="label">🔄 Jupiter API</span>
                        <span>
                            <span class="status {{ 'status-online' if conn.jupiter.status else 'status-offline' }}">
                                {{ 'متصل' if conn.jupiter.status else 'غير متصل' }}
                            </span>
                        </span>
                    </div>
                </div>

                <!-- بطاقة البوتات والإشارة -->
                <div class="card">
                    <h3>🤖 حالة البوتات</h3>
                    <div class="metric">
                        <span class="label">🦊 بوت التداول</span>
                        <span>
                            <span class="badge {{ 'badge-green' if bots.trading.active else 'badge-red' }}">
                                {{ 'يعمل' if bots.trading.active else 'متوقف' }}
                            </span>
                            💰 {{ "%.2f"|format(bots.trading.balance) }} USDT
                        </span>
                    </div>
                    <div class="metric">
                        <span class="label">🐋 بوت الميم كوين</span>
                        <span>
                            <span class="badge {{ 'badge-green' if bots.meme.active else 'badge-red' }}">
                                {{ 'يعمل' if bots.meme.active else 'متوقف' }}
                            </span>
                            💰 {{ "%.4f"|format(bots.meme.balance) }} SOL
                        </span>
                    </div>
                    <div class="metric" style="border-bottom:none;margin-top:5px;">
                        <span class="label">📊 صفقات التداول</span>
                        <span>{{ bots.trading.trades }}</span>
                    </div>
                    <div class="metric" style="border-bottom:none;">
                        <span class="label">📊 صفقات الميم</span>
                        <span>{{ bots.meme.trades }}</span>
                    </div>

                    <h3 style="margin-top:15px;">🎯 الإشارة المتكاملة</h3>
                    <div class="signal-box signal-{{ signal.signal.lower() }}">
                        {{ '🟢 BUY' if signal.signal == 'BUY' else '🔴 SELL' if signal.signal == 'SELL' else '🟡 NEUTRAL' }}
                    </div>
                    <div style="text-align:center;font-size:18px;color:#ffd700;">
                        الثقة: {{ "%.0f"|format(signal.confidence) }}%
                    </div>
                </div>

                <!-- بطاقة الأخطاء -->
                <div class="card">
                    <h3>⚠️ آخر الأخطاء</h3>
                    <div style="max-height:150px;overflow-y:auto;font-size:12px;">
                        {% if errors %}
                            {% for err in errors[-5:] %}
                            <div style="padding:4px 0;border-bottom:1px solid #1a2a3a;color:#ff5252;">
                                🕐 {{ err.time[11:19] }} - {{ err.source }}: {{ err.error[:50] }}
                            </div>
                            {% endfor %}
                        {% else %}
                            <div style="color:#00e676;padding:10px;text-align:center;">✅ لا توجد أخطاء</div>
                        {% endif %}
                    </div>
                </div>
            </div>

            <!-- سجل الأحداث -->
            <div class="card" style="margin-top:15px;">
                <h3>📋 سجل الأحداث</h3>
                <div class="logs-container">
                    {% for log in logs[-20:] %}
                        <div class="log-{{ log.level.lower() }}">
                            🕐 {{ log.time[11:19] }} - {{ log.message }}
                        </div>
                    {% endfor %}
                </div>
            </div>

            <!-- أزرار التحكم -->
            <div style="margin-top:15px;text-align:center;">
                <button class="btn btn-refresh" onclick="location.reload()">🔄 تحديث</button>
            </div>

            <div class="footer">
                🏛️ Bot Manager Pro v3.0 | @trading_walid_bot | تحديث تلقائي كل 10 ثواني
            </div>
        </div>

        <script>
            setInterval(() => location.reload(), 10000);
        </script>
    </body>
    </html>
    """,
    now=datetime.now(),
    conn=monitor.connections,
    bots=monitor.bots_status,
    signal=get_integrated_signal(),
    logs=monitor.logs,
    errors=monitor.errors
)

@app.route('/api/status')
def api_status():
    return jsonify({
        'connections': monitor.connections,
        'bots': monitor.bots_status,
        'signal': get_integrated_signal(),
        'logs': monitor.logs[-30:],
        'errors': monitor.errors[-15:]
    })

# ============================================================
# 🚀 تشغيل البوت الرئيسي
# ============================================================

if __name__ == '__main__':
    print("=" * 70)
    print("🏛️ BOT MANAGER PRO - النظام المتكامل")
    print("=" * 70)
    print("📌 الاتصالات التي تتم مراقبتها:")
    print("  1. ✅ MT5 (Exness) - حساب التداول")
    print("  2. ✅ Exness - الوسيط")
    print("  3. ✅ TradingView - استقبال الإشارات")
    print("  4. ✅ Investing.com - الأخبار")
    print("  5. ✅ Solana - الشبكة")
    print("  6. ✅ Helius RPC - مزود البيانات")
    print("  7. ✅ Jupiter API - تنفيذ الصفقات")
    print("=" * 70)

    thread = threading.Thread(target=check_all_connections, daemon=True)
    thread.start()

    print("🌐 الخادم: http://localhost:5002")
    print("=" * 70)

    app.run(host='0.0.0.0', port=5002, debug=False)