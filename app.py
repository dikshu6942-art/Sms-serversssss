from flask import Flask, request, jsonify, render_template_string
from datetime import datetime
import os

app = Flask(__name__)

# Yahan apna Owner Key set karo
OWNER_KEY = "vanshx008"

# Data store karne ke liye memory
sms_logs = []
device_info = {"name": "Unknown", "battery": "0%", "last_seen": "Never"}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>ANURAG SYSTEM</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&display=swap');
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Share Tech Mono', monospace; }
        body { background: #050505; color: #00ffcc; min-height: 100vh; padding: 20px; }
        
        .header { text-align: center; margin-bottom: 30px; }
        .title { font-size: 28px; font-weight: bold; text-shadow: 0 0 15px #00ffcc; }
        
        .info-cards { display: flex; justify-content: center; gap: 20px; margin-bottom: 30px; }
        .card { background: #111; border: 1px solid #333; padding: 20px; border-radius: 10px; text-align: center; width: 200px; }
        .card h4 { color: #888; font-size: 12px; margin-bottom: 5px; }
        .card p { color: #00ffcc; font-size: 20px; font-weight: bold; }

        .sms-container { max-width: 800px; margin: 0 auto; background: #111; border: 1px solid #333; border-radius: 10px; padding: 20px; }
        .sms-header { display: flex; justify-content: space-between; margin-bottom: 15px; }
        .btn { background: #00ffcc; color: #000; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; font-weight: bold; }
        
        .sms-box { background: #000; border-left: 4px solid #00ffcc; padding: 15px; margin-bottom: 10px; position: relative; }
        .sms-time { font-size: 12px; color: #888; }
        .sms-sender { font-size: 16px; color: #fff; font-weight: bold; margin: 5px 0; }
        .sms-msg { font-size: 14px; color: #00ffcc; }
        
        .copy-btn { position: absolute; right: 10px; top: 10px; background: transparent; border: 1px solid #00ffcc; color: #00ffcc; padding: 5px 10px; border-radius: 3px; cursor: pointer; font-size: 12px; }
        .copy-btn:hover { background: #00ffcc; color: #000; }
    </style>
</head>
<body>

<div id="dashboard" style="display:none;">
    <div class="header">
        <div class="title">LIVE SYSTEM DASHBOARD</div>
    </div>

    <div class="info-cards">
        <div class="card">
            <h4>DEVICE</h4>
            <p id="dev-name">Loading...</p>
        </div>
        <div class="card">
            <h4>BATTERY</h4>
            <p id="dev-battery">0%</p>
        </div>
    </div>

    <div class="sms-container">
        <div class="sms-header">
            <h3>INCOMING MESSAGES</h3>
            <button class="btn" onclick="fetchData()">REFRESH</button>
        </div>
        <div id="sms-list">Waiting for data...</div>
    </div>
</div>

<script>
// Copy function
function copyText(text, btn) {
    navigator.clipboard.writeText(text);
    btn.innerText = "COPIED!";
    setTimeout(() => btn.innerText = "COPY", 2000);
}

// Data fetch function
function fetchData() {
    fetch('/api/get_data')
    .then(res => res.json())
    .then(data => {
        document.getElementById('dev-name').innerText = data.device.name;
        document.getElementById('dev-battery').innerText = data.device.battery;
        
        const list = document.getElementById('sms-list');
        list.innerHTML = '';
        data.sms.forEach(sms => {
            list.innerHTML += `
                <div class="sms-box">
                    <button class="copy-btn" onclick="copyText('${sms.message}', this)">COPY</button>
                    <div class="sms-time">${sms.time}</div>
                    <div class="sms-sender">From: ${sms.sender}</div>
                    <div class="sms-msg">${sms.message}</div>
                </div>
            `;
        });
    });
}

// Owner Check
if (window.location.pathname === '/owner') {
    let pass = prompt("Enter Owner Key:");
    if (pass === "vanshx008") {
        document.getElementById('dashboard').style.display = 'block';
        fetchData();
        setInterval(fetchData, 2000); // Har 2 second me refresh
    } else {
        alert("Access Denied!");
        window.location.href = "/";
    }
}
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return "<h1>404 Not Found</h1>"

@app.route('/owner')
def owner():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/send_sms', methods=['POST'])
def receive_sms():
    data = request.json
    global device_info
    if data:
        if data.get('device_name'):
            device_info["name"] = data['device_name']
        if data.get('battery'):
            device_info["battery"] = f"{data['battery']}%"
        
        if data.get('message'):
            sms_logs.append({
                "sender": data.get('sender', 'Unknown'),
                "message": data.get('message', ''),
                "time": datetime.now().strftime("%H:%M:%S")
            })
            if len(sms_logs) > 50: sms_logs.pop(0)
    return jsonify({"status": "ok"})

@app.route('/api/get_data')
def get_data():
    return jsonify({"sms": sms_logs[::-1], "device": device_info})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
