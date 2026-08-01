"""
====================================================================
🌐 FLASK APP - واجهة الويب
====================================================================
"""

from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS

from ..core.config import Config
from ..core.logger import logger
from ..ai.predictor import ai_predictor
from ..trading.executor import trade_executor
from ..trading.risk import risk_manager
from ..data.whale import whale_tracker
from ..data.coins import coin_detector
from ..data.rugcheck import rugcheck

app = Flask(__name__)
app.secret_key = Config.TELEGRAM_TOKEN[:32]
CORS(app)

# ============================================================
# 📊 Routes
# ============================================================

@app.route('/')
def index():
    balance = trade_executor.get_balance()
    pred = ai_predictor.predict("SOL")
    
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>🐋 Meme Coin Bot v7.0</title>
        <style>
            *{margin:0;padding:0;box-sizing:border-box}
            body{font-family:'Segoe UI',sans-serif;background:linear-gradient(135deg,#0a0e17,#1a2a3a);color:#e0e0e0;padding:20px;min-height:100vh}
            .container{max-width:1200px;margin:0 auto}
            .header{background:linear-gradient(135deg,#111927,#1a2a3a);padding:20px;border-radius:15px;border:1px solid #2a3a4a;margin-bottom:20px}
            .header h1{color:#00d4ff;font-size:28px}
            .header h1 span{color:#ffd700;font-size:14px}
            .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:15px}
            .card{background:#111927;padding:18px;border-radius:12px;border:1px solid #1a2a3a}
            .card h3{color:#00d4ff;margin-bottom:12px}
            .status-online{color:#00e676}
            .metric{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #1a2a3a;font-size:13px}
            .metric .label{color:#7a8a9e}
            .metric .value{color:#e0e0e0;font-weight:bold}
            .footer{text-align:center;color:#4a5a6e;padding:20px;border-top:1px solid #1a2a3a;margin-top:20px;font-size:13px}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🐋 Meme Coin Bot <span>v7.0</span></h1>
                <p style="color:#7a8a9e;font-size:14px;">🧠 AI/ML | 🐋 تتبع الحيتان | ⚡ تنفيذ فعلي</p>
                <p style="color:#4a5a6e;font-size:12px;margin-top:5px;">رصيد SOL: {{ "%.4f"|format(balance) }} SOL</p>
            </div>
            
            <div class="grid">
                <div class="card">
                    <h3>🧠 الذكاء الاصطناعي</h3>
                    <div class="metric"><span class="label">الإشارة</span><span class="value">{{ pred.signal }}</span></div>
                    <div class="metric"><span class="label">الثقة</span><span class="value">{{ "%.0f"|format(pred.confidence) }}%</span></div>
                </div>
                <div class="card">
                    <h3>🐋 تتبع الحيتان</h3>
                    <div class="metric"><span class="label">الحالة</span><span class="value status-online">✅ نشط</span></div>
                </div>
                <div class="card">
                    <h3>🛡️ الأمان</h3>
                    <div class="metric"><span class="label">RugCheck</span><span class="value status-online">✅ نشط</span></div>
                </div>
            </div>
            
            <div class="footer">
                🐋 Meme Coin Bot v7.0 | @trading_walid_bot
            </div>
        </div>
    </body>
    </html>
    """, balance=balance, pred=pred)

@app.route('/api/status')
def api_status():
    return jsonify({
        'status': 'online',
        'version': '7.0',
        'time': datetime.now().isoformat(),
        'features': {
            'ai': 'active',
            'whale': 'active',
            'rugcheck': 'active'
        }
    })

@app.route('/api/balance')
def api_balance():
    return jsonify({
        'balance': trade_executor.get_balance(),
        'address': Config.PHANTOM_WALLET
    })