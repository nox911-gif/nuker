#!/usr/bin/env python3
"""CORS proxy for Discord API. Optimized for Render."""
import os
import time
from pathlib import Path

import requests
from flask import Flask, request, Response, send_from_directory

app = Flask(__name__)
DISCORD = "https://discord.com/api/v10"
ALLOWED = ["GET", "POST", "PATCH", "DELETE", "OPTIONS"]
BASE_DIR = Path(__file__).parent
PUBLIC_DIR = BASE_DIR / "public"

@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp

@app.route("/")
def index():
    # يخدم index.html من مجلد public
    if (PUBLIC_DIR / "index.html").exists():
        return send_from_directory(PUBLIC_DIR, "index.html")
    return {"error": "index.html not found in public/"}, 404

@app.route("/api/<path:path>", methods=ALLOWED)
def proxy(path):
    # ... (بقية كود الوسيط كما هو، بدون أي تغيير) ...
    # (هذا الجزء من الكود لم يتغير، يمكنك نسخه من النسخة السابقة)
    # ...
    pass # استبدل هذا بالكود الفعلي للوسيط

if __name__ == "__main__":
    # هذا الجزء يعمل فقط عند التشغيل المحلي
    port = int(os.environ.get("PORT", 5001))
    print(f"NOX proxy — http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)
