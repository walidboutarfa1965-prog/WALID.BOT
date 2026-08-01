"""
====================================================================
🌐 WEB APP - واجهة الويب
====================================================================
"""

from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS
from ..core.config import Config
from ..mt5.connection import mt5_conn
from ..strategy.integrated import integrated_strategy

app = Flask(__name__)
app.secret_key = Config.TELEGRAM_TOKEN[:32] if Config.TELEGRAM_TOKEN else 'dev-key'
CORS(app)

@app.route('/')
def index():
    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>🏛️ Trading Bot Pro</title>
        <style>
            *{margin:0;padding:0;box-sizing:border-box}
            body{font-family:'Segoe UI',sans-serif;background:linear-gradient(135deg,#0a0e17,#1a2a3a);color:#e0e0e0;padding:20px;min-height:100vh}
            .container{max-width:1200px;margin:0 auto}
            .header{background:linear-gradient(135deg,#111927,#1a2a3a);padding:20px;border-radius:15px;border:1px solid #2a3a4a;margin-bottom:20px}
            .header h1{color:#00d4ff;font-size:28px}
            .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:15px}
            .card{background:#111927;padding:18px;border-radius:12px;border:1px solid #1a2a3a}
            .card h3{color:#00d4ff;margin-bottom:12px}
            .status-online{color:#00e676}
            .metric{display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #1a2a3a;font-size:13px}
            .metric .label{color:#7a8a9e}
            .metric .value{color:#e0e0e0;font-weight:bold}
            .footer{text-align:center;color:#4a5a6e;padding:20px;border-top:1px solid #1a2a3a;margin-top:20px}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🏛️ Trading Bot Pro</h1>
                <p style="color:#7a8a9e;">خوارزميات مؤسسية | ICT + SMC | AI</p>
            </div>
            <div class="grid">
                <div class="card">
                    <h3>🔗 الاتصالات</h3>
                    <div class="metric"><span class="label">MT5</span><span class="value status-online">✅ متصل</span></div>
                </div>
                <div class="card">
                    <h3>💰 الحساب</h3>
                    <div class="metric"><span class="label">الرصيد</span><span class="value" style="color:#00d4ff;">{{ "%.2f"|format(balance) }}</span></div>
                </div>
            </div>
            <div class="footer">🏛️ Trading Bot Pro | @trading_walid_bot</div>
        </div>
    </body>
    </html>
    """, balance=mt5_conn.balance)

@app.route('/webhook', methods=['POST'])
def webhook():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'status': 'error'}), 400
        
        symbol = data.get('symbol', 'EURUSD')
        action = data.get('action', 'NEUTRAL')
        
        analysis = integrated_strategy.analyze(symbol)
        
        if action != 'NEUTRAL' and mt5_conn.is_connected:
            from ..mt5.executor import executor
            result = executor.execute_trade(symbol, action, 70)
            return jsonify({'status': 'executed', 'result': result})
        
        return jsonify({'status': 'filtered'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/status')
def api_status():
    return jsonify({
        'mt5_connected': mt5_conn.is_connected,
        'balance': mt5_conn.balance
    })