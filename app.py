#!/usr/bin/env python3
"""NOX — Discord proxy. Vercel-ready."""
import os
import time
from pathlib import Path

import requests
from flask import Flask, request, Response, send_from_directory, jsonify

NOX_TG = "https://t.me/Grh_shr7"

app = Flask(__name__)
DISCORD = "https://discord.com/api/v10"
ALLOWED = ["GET", "POST", "PATCH", "DELETE", "OPTIONS"]
BASE_DIR = Path(__file__).parent
PUBLIC_DIR = BASE_DIR / "public"
app.config["MAX_CONTENT_LENGTH"] = 4 * 1024 * 1024

TIMEOUT = 10
RETRIES = 2
UA = "DiscordBot (nox, 1.0)"


def _public_dir() -> Path:
    """أين index.html — يدعم Vercel + المحلي."""
    candidates = [
        PUBLIC_DIR,
        BASE_DIR / "public",
        Path("/var/task/public"),
        Path(os.getcwd()) / "public",
        BASE_DIR,
    ]
    for c in candidates:
        try:
            if (c / "index.html").exists():
                return c
        except Exception:
            pass
    return PUBLIC_DIR


@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp


# ==================== الصفحة الرئيسية ====================
@app.route("/")
def index():
    d = _public_dir()
    if (d / "index.html").exists():
        return send_from_directory(d, "index.html")
    return jsonify({
        "ok": True,
        "name": "NOX",
        "tg": NOX_TG,
        "note": "index.html not found — put it in public/",
    })


# ==================== فحص الصحة ====================
@app.route("/health")
def health():
    d = _public_dir()
    return jsonify({
        "ok": True,
        "tg": NOX_TG,
        "version": "1.0",
        "public_dir": str(d),
        "index_exists": (d / "index.html").exists(),
    })


# ==================== الوسيط ====================
@app.route("/api/<path:path>", methods=ALLOWED)
def proxy(path):
    if request.method == "OPTIONS":
        return "", 204

    url = f"{DISCORD}/{path}"

    # multipart (رفع ملف)
    if request.content_type and "multipart" in request.content_type:
        files = {}
        data = {}
        for k, v in request.files.items():
            files[k] = (v.filename, v.stream, v.content_type)
        for k in request.form:
            data[k] = request.form[k]
        headers = {}
        auth = request.headers.get("Authorization", "")
        if auth:
            headers["Authorization"] = auth
        try:
            r = requests.post(url, headers=headers, files=files,
                              data=data, timeout=TIMEOUT + 10)
        except requests.RequestException as e:
            return jsonify({"error": str(e)}), 502
    else:
        headers = {"Content-Type": "application/json"}
        auth = request.headers.get("Authorization", "")
        if auth:
            headers["Authorization"] = auth
        r = None
        for attempt in range(RETRIES):
            try:
                r = requests.request(
                    request.method, url, headers=headers,
                    data=request.get_data() or None,
                    params=request.args, timeout=TIMEOUT,
                )
                break
            except requests.RequestException as e:
                if attempt == RETRIES - 1:
                    return jsonify({"error": str(e)}), 502
                time.sleep(0.3)
        if r is None:
            return jsonify({"error": "no response"}), 502

    # rate limit — مرّرها للعميل
    if r.status_code == 429:
        retry = r.headers.get("Retry-After", "2")
        resp = Response(r.content, status=429,
                        content_type=r.headers.get("Content-Type", "application/json"))
        resp.headers["Retry-After"] = retry
        return resp

    return Response(
        r.content,
        status=r.status_code,
        content_type=r.headers.get("Content-Type", "application/json"),
    )


# ==================== معالج 404 ====================
@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "error": "not found",
        "path": request.path,
        "note": "API under /api/*, dashboard at /",
    }), 404


# ==================== معالج 500 ====================
@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "server error", "detail": str(e)}), 500


# ==================== التشغيل المحلي ====================
if __name__ == "__main__":
    print("=" * 52)
    print("  NOX  —  " + NOX_TG)
    print("=" * 52)
    print("  http://127.0.0.1:5001")
    print("  public dir:", _public_dir())
    print("  index.html:", (_public_dir() / "index.html").exists())
    print("=" * 52)
    app.run(host="0.0.0.0", port=5001, debug=False, threaded=True)
