#!/usr/bin/env python3
"""CORS proxy for Discord API. Works locally and on Vercel."""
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


# ===== Static file (local dev only; Vercel serves from public/) =====
@app.route("/")
def index():
    if (PUBLIC_DIR / "index.html").exists():
        return send_from_directory(PUBLIC_DIR, "index.html")
    return {"error": "index.html not found in public/"}, 404


# ===== Discord API proxy =====
@app.route("/api/<path:path>", methods=ALLOWED)
def proxy(path):
    if request.method == "OPTIONS":
        return "", 204

    url = f"{DISCORD}/{path}"
    r = None

    # Multipart (file upload)
    if request.content_type and "multipart" in request.content_type:
        files = {}
        data = {}
        for key, val in request.files.items():
            files[key] = (val.filename, val.stream, val.content_type)
        for key in request.form:
            data[key] = request.form[key]

        headers = {}
        auth = request.headers.get("Authorization", "")
        if auth:
            headers["Authorization"] = auth

        for attempt in range(3):
            try:
                r = requests.post(url, headers=headers, files=files,
                                  data=data, timeout=25)
                break
            except requests.RequestException as e:
                if attempt == 2:
                    return {"error": str(e)}, 502
                time.sleep(1)
    else:
        headers = {"Content-Type": "application/json"}
        auth = request.headers.get("Authorization", "")
        if auth:
            headers["Authorization"] = auth

        for attempt in range(3):
            try:
                r = requests.request(
                    request.method, url, headers=headers,
                    data=request.get_data() or None,
                    params=request.args, timeout=20,
                )
                break
            except requests.RequestException as e:
                if attempt == 2:
                    return {"error": str(e)}, 502
                time.sleep(0.5)

    if r is None:
        return {"error": "no response"}, 502

    # Pass rate-limit headers
    if r.status_code == 429:
        retry = r.headers.get("Retry-After", "2")
        resp = Response(r.content, status=429, content_type="application/json")
        resp.headers["Retry-After"] = retry
        return resp

    return Response(
        r.content,
        status=r.status_code,
        content_type=r.headers.get("Content-Type", "application/json"),
    )


# Local dev only — Vercel imports `app` directly
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    print(f"NOX proxy — http://127.0.0.1:{port}")
    app.run(host="0.0.0.0", port=port, debug=False, threaded=True)