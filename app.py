#!/usr/bin/env python3
"""NOX — Discord proxy. Vercel-safe."""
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

# Vercel: 10s limit — اترك هامش 4s
TIMEOUT = 6
RETRIES = 1
MAX_BODY = 4 * 1024 * 1024
app.config["MAX_CONTENT_LENGTH"] = MAX_BODY


def _public_dir() -> Path:
    for c in [PUBLIC_DIR, BASE_DIR, Path("/var/task/public"),
              Path(os.getcwd()) / "public"]:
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


@app.route("/")
def index():
    d = _public_dir()
    if (d / "index.html").exists():
        return send_from_directory(d, "index.html")
    return jsonify({"ok": True, "tg": NOX_TG, "note": "index.html missing"})


@app.route("/health")
def health():
    d = _public_dir()
    return jsonify({
        "ok": True,
        "tg": NOX_TG,
        "version": "1.1",
        "index_exists": (d / "index.html").exists(),
    })


@app.route("/api/<path:path>", methods=ALLOWED)
def proxy(path):
    if request.method == "OPTIONS":
        return "", 204

    url = f"{DISCORD}/{path}"
    auth = request.headers.get("Authorization", "")
    ct = (request.content_type or "").lower()
    t0 = time.time()

    # multipart (رفع)
    if "multipart" in ct:
        files = {}
        data = {}
        for k, v in request.files.items():
            files[k] = (v.filename, v.stream, v.content_type)
        for k in request.form:
            data[k] = request.form[k]
        headers = {"Authorization": auth} if auth else {}
        try:
            r = requests.post(url, headers=headers, files=files,
                              data=data, timeout=TIMEOUT + 5)
        except requests.Timeout:
            return jsonify({"error": "timeout", "elapsed": round(time.time() - t0, 2)}), 504
        except requests.RequestException as e:
            return jsonify({"error": str(e)[:100]}), 502
    else:
        headers = {"Content-Type": "application/json"}
        if auth:
            headers["Authorization"] = auth
        # حوّل ImmutableMultiDict إلى dict عادي
        params = dict(request.args) if request.args else None
        body = request.get_data() if request.data else None

        r = None
        for attempt in range(RETRIES + 1):
            try:
                r = requests.request(
                    request.method, url, headers=headers,
                    data=body, params=params,
                    timeout=TIMEOUT, allow_redirects=False,
                )
                break
            except requests.Timeout:
                if attempt == RETRIES:
                    return jsonify({"error": "timeout", "elapsed": round(time.time() - t0, 2)}), 504
                time.sleep(0.2)
            except requests.RequestException as e:
                if attempt == RETRIES:
                    return jsonify({"error": str(e)[:100]}), 502
                time.sleep(0.2)
        if r is None:
            return jsonify({"error": "no response"}), 502

    # pass-through
    if r.status_code == 429:
        resp = Response(r.content, status=429,
                        content_type=r.headers.get("Content-Type", "application/json"))
        resp.headers["Retry-After"] = r.headers.get("Retry-After", "2")
        return resp

    return Response(
        r.content,
        status=r.status_code,
        content_type=r.headers.get("Content-Type", "application/json"),
    )


if __name__ == "__main__":
    print("NOX —", NOX_TG)
    print("http://127.0.0.1:5001")
    app.run(host="0.0.0.0", port=5001, debug=False, threaded=True)
