#!/usr/bin/env python3
"""NOX — Discord server tool (web UI + local proxy)."""
import time
from pathlib import Path

import requests
from flask import Flask, request, Response, send_from_directory

NOX_TG = "https://t.me/Grh_shr7"

app = Flask(__name__)
DISCORD = "https://discord.com/api/v10"
ALLOWED = ["GET", "POST", "PATCH", "DELETE", "OPTIONS"]
BASE_DIR = Path(__file__).parent
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024


@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/<path:path>", methods=ALLOWED)
def proxy(path):
    if request.method == "OPTIONS":
        return "", 204

    url = f"{DISCORD}/{path}"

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
                              data=data, timeout=30)
        except requests.RequestException as e:
            return {"error": str(e)}, 502
    else:
        headers = {"Content-Type": "application/json"}
        auth = request.headers.get("Authorization", "")
        if auth:
            headers["Authorization"] = auth
        r = None
        for attempt in range(3):
            try:
                r = requests.request(request.method, url, headers=headers,
                                     data=request.get_data() or None,
                                     params=request.args, timeout=20)
                break
            except requests.RequestException as e:
                if attempt == 2:
                    return {"error": str(e)}, 502
                time.sleep(0.4)
        if r is None:
            return {"error": "no response"}, 502

    if r.status_code == 429:
        retry = r.headers.get("Retry-After", "2")
        resp = Response(r.content, status=429, content_type="application/json")
        resp.headers["Retry-After"] = retry
        return resp

    return Response(r.content, status=r.status_code,
                    content_type=r.headers.get("Content-Type", "application/json"))


if __name__ == "__main__":
    print("=" * 52)
    print("  NOX  —  https://t.me/Grh_shr7")
    print("=" * 52)
    print("  http://127.0.0.1:5001")
    app.run(host="0.0.0.0", port=5001, debug=False, threaded=True)
