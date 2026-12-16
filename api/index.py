#!/usr/bin/env python3
"""NOX — Discord tool. Vercel-ready. Red theme + robust connect."""
import json
import time

import requests
from flask import Flask, request, Response, jsonify

NOX_TG = "https://t.me/Grh_shr7"

app = Flask(__name__)
DISCORD = "https://discord.com/api/v10"
ALLOWED = ["GET", "POST", "PATCH", "DELETE", "OPTIONS"]
TIMEOUT = 6
MAX_BODY = 4 * 1024 * 1024
app.config["MAX_CONTENT_LENGTH"] = MAX_BODY


@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    return resp


@app.route("/health")
def health():
    return jsonify({"ok": True, "tg": NOX_TG, "version": "7.0"})


# ==================== PWA ====================
@app.route("/manifest.json")
def manifest():
    data = {
        "name": "NOX — Discord Tool",
        "short_name": "NOX",
        "description": "NOX Discord Server Management Tool",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "orientation": "portrait-primary",
        "background_color": "#06060c",
        "theme_color": "#dc2626",
        "lang": "ar",
        "dir": "rtl",
        "categories": ["utilities", "productivity"],
        "icons": [
            {"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
        ],
    }
    return Response(json.dumps(data), content_type="application/manifest+json")


@app.route("/sw.js")
def sw():
    code = """
self.addEventListener('install', e => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  // pass-through, no caching
});
"""
    return Response(code, content_type="application/javascript", headers={
        "Service-Worker-Allowed": "/",
        "Cache-Control": "no-cache",
    })


@app.route("/icon.svg")
def icon_svg():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<defs>
<linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
<stop offset="0%" stop-color="#fca5a5"/>
<stop offset="50%" stop-color="#f87171"/>
<stop offset="100%" stop-color="#dc2626"/>
</linearGradient>
<radialGradient id="bg" cx="50%" cy="50%" r="70%">
<stop offset="0%" stop-color="#2e0a0a"/>
<stop offset="100%" stop-color="#06060c"/>
</radialGradient>
</defs>
<rect width="512" height="512" rx="112" fill="url(#bg)"/>
<rect x="16" y="16" width="480" height="480" rx="96" fill="none" stroke="url(#g)" stroke-width="4" opacity="0.3"/>
<text x="256" y="336" font-family="Arial,Helvetica,sans-serif" font-size="260" font-weight="900" fill="url(#g)" text-anchor="middle">N</text>
<circle cx="390" cy="150" r="14" fill="#ef4444"/>
</svg>"""
    return Response(svg, content_type="image/svg+xml",
                    headers={"Cache-Control": "public, max-age=86400"})


@app.route("/icon-512.png")
def icon_png():
    import base64
    png_b64 = (
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    )
    return Response(base64.b64decode(png_b64), content_type="image/png",
                    headers={"Cache-Control": "public, max-age=86400"})


# ==================== API proxy ====================
@app.route("/api/<path:path>", methods=ALLOWED)
def proxy(path):
    if request.method == "OPTIONS":
        return "", 204

    url = f"{DISCORD}/{path}"
    auth = request.headers.get("Authorization", "")
    ct = (request.content_type or "").lower()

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
            return jsonify({"error": "timeout"}), 504
        except requests.RequestException as e:
            return jsonify({"error": str(e)[:100]}), 502
    else:
        headers = {"Content-Type": "application/json"}
        if auth:
            headers["Authorization"] = auth
        params = dict(request.args) if request.args else None
        body = request.get_data() if request.data else None

        r = None
        for attempt in range(2):
            try:
                r = requests.request(
                    request.method, url, headers=headers,
                    data=body, params=params,
                    timeout=TIMEOUT, allow_redirects=False,
                )
                break
            except requests.Timeout:
                if attempt == 1:
                    return jsonify({"error": "timeout"}), 504
                time.sleep(0.15)
            except requests.RequestException as e:
                if attempt == 1:
                    return jsonify({"error": str(e)[:100]}), 502
                time.sleep(0.15)
        if r is None:
            return jsonify({"error": "no response"}), 502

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


HTML = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#06060c">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="NOX">
<meta name="mobile-web-app-capable" content="yes">
<meta name="application-name" content="NOX">
<link rel="manifest" href="/manifest.json">
<link rel="icon" type="image/svg+xml" href="/icon.svg">
<link rel="apple-touch-icon" href="/icon.svg">
<title>NOX</title>
<style>
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}
html{-webkit-text-size-adjust:100%;touch-action:manipulation;overflow-x:hidden}
body{
  background:#06060c;color:#d4d4d8;
  font:14px/1.5 -apple-system,'Segoe UI',Tahoma,sans-serif;
  min-height:100vh;
  padding:max(16px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right))
          max(16px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));
  background-image:
    radial-gradient(ellipse 80% 50% at 50% 0%, rgba(220,38,38,.16), transparent),
    radial-gradient(ellipse 60% 40% at 50% 100%, rgba(239,68,68,.08), transparent);
  background-attachment:fixed;
  overflow-x:hidden;touch-action:manipulation;-webkit-text-size-adjust:100%;
}
.w{max-width:680px;margin:0 auto;width:100%}

/* ===== Header ===== */
header{text-align:center;padding:12px 0 22px}
.logo-wrap{position:relative;display:inline-block;margin-bottom:8px}
.brand{
  font-size:40px;font-weight:900;letter-spacing:12px;
  background:linear-gradient(110deg,#ffffff 0%,#fecaca 30%,#f87171 50%,#ef4444 70%,#dc2626 100%);
  background-size:200% auto;
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  position:relative;padding:0 8px;
  animation:logoShine 4s linear infinite, logoPulse 2.5s ease-in-out infinite;
}
@keyframes logoShine{0%{background-position:0% center}100%{background-position:200% center}}
@keyframes logoPulse{0%,100%{filter:drop-shadow(0 0 20px rgba(220,38,38,.5))}50%{filter:drop-shadow(0 0 38px rgba(248,113,113,.85))}}
.logo-dot{
  display:inline-block;width:8px;height:8px;border-radius:50%;
  background:#ef4444;margin:0 4px;
  box-shadow:0 0 12px #ef4444, 0 0 24px rgba(239,68,68,.6);
  animation:dotBlink 1.8s ease-in-out infinite;vertical-align:middle;
}
@keyframes dotBlink{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.5;transform:scale(.85)}}
.logo-line{
  height:1px;width:120px;margin:6px auto 10px;
  background:linear-gradient(90deg,transparent,#dc2626,#ef4444,#dc2626,transparent);
  box-shadow:0 0 12px rgba(239,68,68,.6);
}
.tg{font-size:12px;color:#8b95a5}
.tg a{
  color:#f87171;text-decoration:none;direction:ltr;
  display:inline-flex;align-items:center;gap:6px;
  padding:5px 14px;border-radius:100px;
  background:rgba(220,38,38,.12);
  border:1px solid rgba(220,38,38,.35);
  transition:all .2s;font-weight:600;
}
.tg a:hover{background:rgba(220,38,38,.25);border-color:#ef4444;box-shadow:0 0 18px rgba(239,68,68,.4);transform:translateY(-1px)}

/* ===== Install ===== */
.install-btn{
  display:inline-flex;align-items:center;gap:6px;
  background:linear-gradient(135deg,#059669,#10b981);
  color:#fff;border:none;border-radius:100px;
  padding:6px 14px;font:inherit;font-size:11px;font-weight:700;
  cursor:pointer;min-height:32px;
  box-shadow:0 2px 12px rgba(16,185,129,.4);
  margin-top:10px;transition:all .15s;
}
.install-btn:hover{transform:translateY(-1px);box-shadow:0 4px 18px rgba(16,185,129,.55)}
.install-btn .ic{font-size:13px}

/* ===== Backrow ===== */
.backrow{
  display:flex;align-items:center;gap:10px;margin-bottom:14px;
  position:sticky;top:0;z-index:10;padding:8px 0;
  background:linear-gradient(180deg,#06060c 70%,transparent);
}
.backbtn{
  background:rgba(220,38,38,.15);color:#f87171;
  border:1px solid rgba(220,38,38,.35);
  padding:9px 16px;border-radius:10px;
  font:inherit;font-size:13px;font-weight:700;
  cursor:pointer;min-height:40px;
  display:inline-flex;align-items:center;gap:6px;
  transition:all .15s;box-shadow:none;
  touch-action:manipulation;
}
.backbtn:hover:not(:disabled){background:rgba(220,38,38,.3);border-color:#ef4444}
.backbtn:disabled{opacity:.5;cursor:not-allowed}
.backbtn.stop-mode{background:rgba(127,29,29,.3);color:#fca5a5;border-color:rgba(239,68,68,.5)}
.backbtn.stop-mode:hover:not(:disabled){background:rgba(127,29,29,.5);border-color:#ef4444}
.backbtn .arr{font-size:15px;font-weight:900}
.crumb{color:#6b7280;font-size:12px;flex:1;text-align:right}
.refresh-btn{
  background:#16161f;color:#d4d4d8;
  border:1px solid #2a2a3a;
  padding:9px 14px;border-radius:10px;
  font:inherit;font-size:12px;font-weight:600;
  cursor:pointer;min-height:40px;
  display:inline-flex;align-items:center;gap:6px;
  box-shadow:none;touch-action:manipulation;
}
.refresh-btn:hover{background:#1e1e28;border-color:#ef4444;color:#f87171}
.refresh-btn .ico{font-size:14px}

.scr{display:none;animation:fadeIn .18s ease}
.scr.on{display:block}
@keyframes fadeIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}

.card{
  background:#12090a;
  border:1px solid rgba(220,38,38,.2);
  border-radius:14px;padding:18px;margin-bottom:14px;
  box-shadow:0 6px 28px rgba(0,0,0,.5), inset 0 1px 0 rgba(255,255,255,.03);
}
.card .hd{
  color:#fff;font-size:15px;font-weight:700;
  margin-bottom:14px;padding-bottom:12px;
  border-bottom:1px solid rgba(220,38,38,.2);
  display:flex;justify-content:space-between;align-items:center;gap:8px;
}
.card .hd .ico{color:#ef4444;margin-left:6px;font-size:16px}

label{display:block;color:#9ca3af;font-size:12px;margin-bottom:6px;font-weight:500}
input,select{
  width:100%;padding:12px 14px;
  background:#1a0f10;color:#e4e4e7;
  border:1px solid #3a2020;border-radius:10px;
  font:inherit;font-size:14px;margin-bottom:12px;
  transition:border .15s,box-shadow .15s;
  touch-action:manipulation;
}
input:focus,select:focus{outline:none;border-color:#dc2626;box-shadow:0 0 0 3px rgba(220,38,38,.2)}
input::placeholder{color:#5a2a2a;font-style:italic}

button{
  padding:11px 20px;background:linear-gradient(135deg,#dc2626,#ef4444);
  color:#fff;border:none;border-radius:10px;
  font:inherit;font-size:14px;font-weight:700;
  cursor:pointer;min-height:46px;
  transition:transform .1s,box-shadow .15s,background .15s;
  box-shadow:0 4px 14px rgba(220,38,38,.35);
  touch-action:manipulation;
}
button:hover:not(:disabled){transform:translateY(-1px);box-shadow:0 8px 24px rgba(220,38,38,.5)}
button:active:not(:disabled){transform:translateY(0)}
button:disabled{background:#2a1515;color:#6a3a3a;cursor:not-allowed;box-shadow:none}
button.red{
  background:linear-gradient(135deg,#3f0a0a,#7f1d1d);
  border:1px solid #ef4444;
  box-shadow:0 4px 16px rgba(220,38,38,.5), 0 0 24px rgba(220,38,38,.3);
}
button.red:hover:not(:disabled){
  background:linear-gradient(135deg,#5f0f0f,#991b1b);
  box-shadow:0 8px 28px rgba(239,68,68,.7), 0 0 36px rgba(239,68,68,.4);
}
button.wide{width:100%}

/* ===== Spinner ===== */
.spin{
  display:inline-block;
  width:14px;height:14px;
  border:2px solid rgba(255,255,255,.3);
  border-top-color:#fff;
  border-radius:50%;
  animation:spin .7s linear infinite;
  vertical-align:middle;
  margin-left:6px;
}
@keyframes spin{to{transform:rotate(360deg)}}

/* ===== Connect btn ===== */
#connectBtn{min-width:110px;position:relative}

.r{display:flex;gap:8px;align-items:stretch;margin-bottom:10px}
.r input,.r select{margin:0;flex:1;min-width:0}
.r button{flex-shrink:0}

.item{
  background:#16161f;padding:14px 16px;border-radius:10px;
  margin-bottom:8px;cursor:pointer;border:1px solid transparent;
  display:flex;justify-content:space-between;align-items:center;gap:12px;
  transition:all .15s;min-height:56px;
  touch-action:manipulation;
}
.item:hover{border-color:rgba(220,38,38,.5);background:#1a1a26;transform:translateX(-2px)}
.item b{color:#fff;font-size:14px;font-weight:600;word-break:break-word;display:block}
.item small{color:#52525b;font-size:11px;font-family:monospace;direction:ltr;display:block;margin-top:2px}
.item .arrow{color:#52525b;font-size:18px;transition:all .15s;flex-shrink:0}
.item:hover .arrow{color:#ef4444}
.item b span{color:#ef4444}

.menu-btn{
  width:100%;background:#16161f;color:#e4e4e7;
  border:1px solid #262a3a;border-radius:12px;
  padding:16px 18px;margin-bottom:10px;
  font:inherit;font-size:15px;font-weight:600;
  cursor:pointer;text-align:right;
  display:flex;justify-content:space-between;align-items:center;gap:12px;
  box-shadow:none;min-height:62px;transition:all .15s;
  touch-action:manipulation;
}
.menu-btn:hover{background:#1a1a26;border-color:#dc2626;transform:translateX(-3px);box-shadow:0 4px 16px rgba(220,38,38,.2)}
.menu-btn .lbl{display:flex;align-items:center;gap:12px}
.menu-btn .ico{font-size:22px;width:28px;text-align:center}
.menu-btn .txt{display:flex;flex-direction:column;align-items:flex-start;gap:2px}
.menu-btn .txt small{color:#6b7280;font-size:11px;font-weight:400}
.menu-btn .arrow{color:#52525b;font-size:20px;transition:all .15s;flex-shrink:0}
.menu-btn:hover .arrow{color:#ef4444;transform:translateX(-4px)}
.menu-btn.danger{border-color:rgba(239,68,68,.35)}
.menu-btn.danger:hover{border-color:#ef4444;background:rgba(239,68,68,.08);box-shadow:0 4px 16px rgba(239,68,68,.25)}
.menu-btn.danger:hover .arrow{color:#ef4444}

.p{height:5px;background:#16161f;border-radius:3px;overflow:hidden;margin:14px 0}
.p i{display:block;height:100%;background:linear-gradient(90deg,#dc2626,#ef4444,#f87171);width:0;transition:width .15s;box-shadow:0 0 12px rgba(239,68,68,.6)}
.st{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:12px}
.st div{background:#16161f;padding:12px 8px;border-radius:10px;text-align:center;border:1px solid #262a3a}
.st b{display:block;font-size:20px;font-weight:800;line-height:1.2}
.st .a b{color:#4ade80;text-shadow:0 0 12px rgba(74,222,128,.4)}
.st .b b{color:#ef4444;text-shadow:0 0 12px rgba(239,68,68,.4)}
.st .c b{color:#f59e0b;text-shadow:0 0 12px rgba(245,158,11,.4)}
.st small{color:#6b7280;font-size:11px;margin-top:2px;display:block}
.time{text-align:center;font-size:11px;color:#6b7280;margin-top:8px;font-family:monospace;direction:ltr}

.lg{
  background:#000;border:1px solid #1a1a24;border-radius:10px;
  padding:12px;font:11px/1.55 'Courier New',monospace;
  max-height:240px;overflow-y:auto;
  direction:ltr;text-align:left;color:#71717a;
}
.lg div{margin-bottom:2px;word-break:break-all}
.lg .ok{color:#4ade80}
.lg .er{color:#ef4444}
.lg .in{color:#f59e0b}

.msg{font-size:12px;color:#71717a;margin-top:8px;text-align:center;min-height:18px}
.msg.ok{color:#4ade80}
.msg.er{color:#ef4444}

.h{display:none!important}

@media(max-width:700px){
  input,select{font-size:16px}
  #connectBtn{min-width:120px;font-size:15px;padding:12px 20px}
}

@media(min-width:700px){
  body{padding:36px 24px}
  .w{max-width:780px}
  .brand{font-size:52px;letter-spacing:16px}
  .card{padding:22px}
  .menu-btn{font-size:16px;padding:18px 22px;min-height:70px}
  .menu-btn .ico{font-size:26px}
}
@media(min-width:1024px){
  .w{max-width:820px}
}

::-webkit-scrollbar{width:8px;height:8px}
::-webkit-scrollbar-track{background:#06060c}
::-webkit-scrollbar-thumb{background:#3a1a1a;border-radius:4px}
::-webkit-scrollbar-thumb:hover{background:#5a2a2a}
</style>
</head>
<body>
<div class="w">

<header>
  <div class="logo-wrap">
    <div class="brand">NOX<span class="logo-dot"></span></div>
  </div>
  <div class="logo-line"></div>
  <div class="tg">
    <a href="https://t.me/Grh_shr7" target="_blank">✈ t.me/Grh_shr7</a>
  </div>
  <div>
    <button class="install-btn" id="installBtn" onclick="installApp()" style="display:none">
      <span class="ic">📲</span> تثبيت التطبيق
    </button>
  </div>
</header>

<div class="scr on" id="scr-token">
  <div class="card">
    <div class="hd"><span><span class="ico">🔑</span> التوكن</span></div>
    <label>Bot Token</label>
    <div class="r">
      <input type="password" id="tk" name="password" placeholder="الصق التوكن هنا" autocomplete="current-password" autocapitalize="off" spellcheck="false" inputmode="text">
      <button type="button" onclick="connect()" id="connectBtn">اتصال</button>
    </div>
    <div class="msg" id="tokenMsg"></div>
  </div>
</div>

<div class="scr" id="scr-servers">
  <div class="backrow">
    <button type="button" class="backbtn" onclick="go('token')"><span class="arr">→</span> رجوع</button>
    <div class="crumb">اختر سيرفر</div>
    <button type="button" class="refresh-btn" onclick="loadServers()"><span class="ico">↻</span> تحديث</button>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🖥️</span> السيرفرات</span></div>
    <div id="serversList"></div>
  </div>
</div>

<div class="scr" id="scr-menu">
  <div class="backrow">
    <button type="button" class="backbtn" onclick="go('servers')"><span class="arr">→</span> رجوع</button>
    <div class="crumb" id="crumb-menu">القائمة</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">⚡</span> <span id="menuServerName"></span></span></div>
    <button type="button" class="menu-btn danger" onclick="go('action-delete')">
      <span class="lbl"><span class="ico">🗑️</span><span class="txt"><span>حذف جميع الرومات والرتب</span><small>لا رجعة — تأكيد بـ 1234</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" onclick="go('action-create')">
      <span class="lbl"><span class="ico">➕</span><span class="txt"><span>إنشاء رومات</span><small>اسم + رسالة + عدد — ترتيب تلقائي</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" onclick="go('action-rename')">
      <span class="lbl"><span class="ico">✏️</span><span class="txt"><span>إعادة تسمية الرومات</span><small>كل الرومات بنمط واحد — ترتيب تلقائي</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" onclick="go('action-broadcast')">
      <span class="lbl"><span class="ico">📢</span><span class="txt"><span>إرسال نص لكل الرومات</span><small>N مرة لكل روم نصي</small></span></span>
      <span class="arrow">←</span>
    </button>
  </div>
</div>

<div class="scr" id="scr-action-delete">
  <div class="backrow">
    <button type="button" class="backbtn" onclick="go('menu')"><span class="arr">→</span> رجوع</button>
    <div class="crumb">حذف الكل</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🗑️</span> حذف جميع الرومات والرتب</span></div>
    <label>اكتب <b style="color:#ef4444">1234</b> للتأكيد</label>
    <div class="r">
      <input type="text" id="delCode" placeholder="1234" maxlength="4" inputmode="numeric" autocomplete="off">
      <button type="button" class="red" onclick="runDelete()" id="delBtn">حذف</button>
    </div>
    <div class="msg" id="delMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-create">
  <div class="backrow">
    <button type="button" class="backbtn" onclick="go('menu')"><span class="arr">→</span> رجوع</button>
    <div class="crumb">إنشاء رومات</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">➕</span> إنشاء رومات</span></div>
    <label>اسم القناة</label>
    <input type="text" id="creName" placeholder="اكتب الاسم" autocomplete="off">
    <label>الرسالة في كل روم</label>
    <input type="text" id="creMsg" placeholder="اكتب الرسالة" autocomplete="off">
    <label>العدد</label>
    <div class="r">
      <input type="number" id="creCount" placeholder="1-300" min="1" max="300">
      <select id="creType">
        <option value="0">نص</option>
        <option value="2">صوت</option>
      </select>
    </div>
    <button type="button" class="wide" onclick="runCreate()" id="creBtn">إنشاء</button>
    <div class="msg" id="creResultMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-rename">
  <div class="backrow">
    <button type="button" class="backbtn" onclick="go('menu')"><span class="arr">→</span> رجوع</button>
    <div class="crumb">إعادة تسمية</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">✏️</span> إعادة تسمية الرومات</span></div>
    <label>الاسم الجديد</label>
    <div class="r">
      <input type="text" id="renName" placeholder="اكتب الاسم" autocomplete="off">
      <button type="button" onclick="runRename()" id="renBtn">تسمية</button>
    </div>
    <div class="msg" id="renMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-broadcast">
  <div class="backrow">
    <button type="button" class="backbtn" onclick="go('menu')"><span class="arr">→</span> رجوع</button>
    <div class="crumb">إرسال نص</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">📢</span> إرسال نص لكل الرومات</span></div>
    <label>النص</label>
    <input type="text" id="broText" placeholder="اكتب النص" autocomplete="off">
    <label>عدد المرات لكل روم</label>
    <div class="r">
      <input type="number" id="broTimes" placeholder="1-10" min="1" max="10">
      <button type="button" onclick="runBroadcast()" id="broBtn">إرسال</button>
    </div>
    <div class="msg" id="broMsg"></div>
  </div>
</div>

<div class="scr" id="scr-progress">
  <div class="backrow">
    <button type="button" class="backbtn" id="progBackBtn" onclick="progressBackClick()">
      <span class="arr" id="progBackIcon">⏹</span>
      <span id="progBackLabel">إيقاف</span>
    </button>
    <div class="crumb" id="crumb-progress">جاري التنفيذ...</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">⚙️</span> <span id="progTitle">جاري التنفيذ</span></span></div>
    <div class="p"><i id="progBar"></i></div>
    <div class="st">
      <div class="a"><b id="statOk">0</b><small>نجح</small></div>
      <div class="b"><b id="statErr">0</b><small>فشل</small></div>
      <div class="c"><b id="statRem">0</b><small>متبقي</small></div>
    </div>
    <div class="time" id="progTime">0.0s</div>
    <div class="lg" id="logBox"></div>
  </div>
</div>

</div>

<script>
const API = "/api";
let TK = null;
let GUILDS = [];
let G = null;
let STOP = false;
let RUNNING = false;
let CONNECTING = false;
let startTime = 0;
let timerId = null;
const PARALLEL = 8;
const BATCH_DELAY = 120;
const MSG_DELAY = 150;
const REORDER_BATCH = 4;

// ===== PWA =====
let deferredPrompt = null;

window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault();
  deferredPrompt = e;
  document.getElementById('installBtn').style.display = 'inline-flex';
});

window.addEventListener('appinstalled', () => {
  document.getElementById('installBtn').style.display = 'none';
});

function installApp() {
  if (!deferredPrompt) {
    const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent);
    const isAndroid = /Android/.test(navigator.userAgent);
    let msg;
    if (isIOS) {
      msg = '📲 للتثبيت على iPhone:\n\n1. اضغط زر المشاركة (□↗) في Safari\n2. اختر "إضافة إلى الشاشة الرئيسية"\n3. اضغط "إضافة"';
    } else if (isAndroid) {
      msg = '📲 للتثبيت على Android:\n\n1. اضغط القائمة (⋮) في Chrome\n2. اختر "إضافة إلى الشاشة الرئيسية" أو "تثبيت التطبيق"';
    } else {
      msg = '📲 للتثبيت على الكمبيوتر:\n\nChrome/Edge: اضغط أيقونة ⊕ في شريط العنوان\nأو: القائمة (⋮) → "تثبيت NOX"';
    }
    alert(msg);
    return;
  }
  deferredPrompt.prompt();
  deferredPrompt.userChoice.then(({ outcome }) => {
    deferredPrompt = null;
    if (outcome === 'accepted') {
      document.getElementById('installBtn').style.display = 'none';
    }
  });
}

if (/iPad|iPhone|iPod/.test(navigator.userAgent)) {
  document.getElementById('installBtn').style.display = 'inline-flex';
}

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js', { scope: '/' }).catch(() => {});
  });
}

// ===== UI =====
function go(screen) {
  if (screen !== "progress") STOP = false;
  document.querySelectorAll(".scr").forEach(s => s.classList.remove("on"));
  const el = document.getElementById("scr-" + screen);
  if (el) el.classList.add("on");
  window.scrollTo(0, 0);
}

function log(msg, cls) {
  const box = document.getElementById("logBox");
  if (!box) return;
  const d = document.createElement("div");
  if (cls) d.className = cls;
  d.textContent = msg;
  box.appendChild(d);
  while (box.children.length > 500) box.removeChild(box.firstChild);
  box.scrollTop = box.scrollHeight;
}

function stats(ok, err, rem) {
  document.getElementById("statOk").textContent = ok;
  document.getElementById("statErr").textContent = err;
  document.getElementById("statRem").textContent = rem;
}

function prog(pct) {
  document.getElementById("progBar").style.width = pct + "%";
}

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

function progressBackClick() {
  if (RUNNING) {
    if (!STOP) {
      STOP = true;
      log("⏹ جاري الإيقاف...", "er");
      updateProgBack();
    }
  } else {
    go("menu");
  }
}

function updateProgBack() {
  const btn = document.getElementById("progBackBtn");
  const icon = document.getElementById("progBackIcon");
  const label = document.getElementById("progBackLabel");
  if (!btn || !icon || !label) return;
  if (RUNNING) {
    btn.classList.add("stop-mode");
    if (STOP) {
      icon.textContent = "⏳";
      label.textContent = "جاري الإيقاف...";
      btn.disabled = true;
    } else {
      icon.textContent = "⏹";
      label.textContent = "إيقاف";
      btn.disabled = false;
    }
  } else {
    btn.classList.remove("stop-mode");
    icon.textContent = "→";
    label.textContent = "رجوع";
    btn.disabled = false;
  }
}

function openProgress(title) {
  RUNNING = true;
  STOP = false;
  startTime = Date.now();
  document.getElementById("progTitle").textContent = title;
  document.getElementById("crumb-progress").textContent = title;
  document.getElementById("logBox").innerHTML = "";
  document.getElementById("progBar").style.width = "0%";
  document.getElementById("progTime").textContent = "0.0s";
  stats(0, 0, 0);
  if (timerId) clearInterval(timerId);
  timerId = setInterval(() => {
    const el = document.getElementById("progTime");
    if (el) el.textContent = ((Date.now() - startTime) / 1000).toFixed(1) + "s";
  }, 100);
  updateProgBack();
  go("progress");
}

function finishProgress() {
  RUNNING = false;
  STOP = false;
  if (timerId) { clearInterval(timerId); timerId = null; }
  updateProgBack();
}

function stopIfNeeded() {
  if (STOP) {
    log("⏹ أُوقف", "er");
    return true;
  }
  return false;
}

async function api(method, path, body = null, retries = 4) {
  const opts = {
    method,
    headers: { "Authorization": "Bot " + TK, "Content-Type": "application/json" }
  };
  if (body) opts.body = JSON.stringify(body);

  try {
    const r = await fetch(API + path, opts);
    if (r.status === 204) return {};
    if (r.status === 429) {
      const wait = parseFloat(r.headers.get("Retry-After") || "1");
      await sleep(wait * 1000 + 50);
      if (retries > 0) return api(method, path, body, retries - 1);
      throw new Error("rate limit");
    }
    if (!r.ok) {
      const err = await r.json().catch(() => ({ message: r.statusText }));
      if (r.status === 403 || r.status === 404) throw new Error(err.message || r.status);
      if (r.status >= 500 && retries > 0) {
        await sleep(300);
        return api(method, path, body, retries - 1);
      }
      throw new Error(err.message || r.status);
    }
    return r.json();
  } catch (e) {
    if (retries > 0 && e.message && !e.message.includes("limit")) {
      await sleep(250);
      return api(method, path, body, retries - 1);
    }
    throw e;
  }
}

// ===== CONNECT (robust) =====
async function connect() {
  if (CONNECTING) return;

  const el = document.getElementById("tk");
  const msg = document.getElementById("tokenMsg");
  const btn = document.getElementById("connectBtn");

  // Read token — try multiple ways for autofill
  let t = (el.value || "").trim();

  // If empty, force autofill commit via focus/blur
  if (!t) {
    el.focus();
    await sleep(30);
    el.blur();
    await sleep(200);
    t = (el.value || "").trim();
  }

  // Still empty — show error
  if (!t) {
    msg.textContent = "أدخل التوكن أولاً";
    msg.className = "msg er";
    el.focus();
    return;
  }

  CONNECTING = true;
  btn.disabled = true;
  btn.innerHTML = 'جاري<span class="spin"></span>';
  msg.textContent = "جاري الاتصال...";
  msg.className = "msg";

  try {
    TK = t;
    const me = await api("GET", "/users/@me");
    msg.textContent = "✓ متصل: " + me.username;
    msg.className = "msg ok";
    await loadServers();
    go("servers");
  } catch (e) {
    TK = null;
    const err = e && e.message ? e.message : String(e);
    msg.textContent = "✗ " + err;
    msg.className = "msg er";
  } finally {
    CONNECTING = false;
    btn.disabled = false;
    btn.textContent = "اتصال";
  }
}

async function loadServers() {
  const list = document.getElementById("serversList");
  list.innerHTML = '<div class="msg">تحميل...</div>';
  try {
    GUILDS = await api("GET", "/users/@me/guilds");
    if (!GUILDS.length) {
      list.innerHTML = '<div class="msg">لا سيرفرات</div>';
      return;
    }
    list.innerHTML = GUILDS.map((g, i) => `
      <div class="item" onclick="pickServer(${i})">
        <div>
          <b>${esc(g.name)}${g.owner ? ' <span style="font-size:11px">★</span>' : ''}</b>
          <small>${esc(g.id)}</small>
        </div>
        <span class="arrow">←</span>
      </div>
    `).join("");
  } catch (e) {
    list.innerHTML = `<div class="msg er">${esc(e.message)}</div>`;
  }
}

async function pickServer(i) {
  G = GUILDS[i];
  document.getElementById("menuServerName").textContent = G.name;
  go("menu");
}

async function fetchChannels() {
  return await api("GET", `/guilds/${G.id}/channels`);
}

// ===== REORDER =====
async function reorderByPrefix(prefix) {
  try {
    const chans = await api("GET", `/guilds/${G.id}/channels`);
    const escaped = prefix.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const pattern = new RegExp("^" + escaped + "-(\\d+)$");
    const ours = [];
    for (const c of chans) {
      const m = c.name.match(pattern);
      if (m) ours.push({ num: parseInt(m[1]), id: c.id, position: c.position || 0, type: c.type });
    }
    if (ours.length < 2) return;

    ours.sort((a, b) => a.num - b.num);

    let inOrder = true;
    for (let i = 1; i < ours.length; i++) {
      if (ours[i].position < ours[i-1].position) { inOrder = false; break; }
    }
    if (inOrder) {
      log(`✓ الترتيب صحيح (${ours.length} روم)`, "ok");
      return;
    }

    log(`إعادة ترتيب ${ours.length} روم...`, "in");
    const oursIds = new Set(ours.map(o => o.id));
    const others = chans.filter(c => !oursIds.has(c.id));
    const base = others.length > 0 ? Math.max(0, ...others.map(c => c.position || 0)) : -1;

    for (let i = 0; i < ours.length; i += REORDER_BATCH) {
      if (STOP) return;
      const batch = ours.slice(i, i + REORDER_BATCH);
      await Promise.all(batch.map((c, k) =>
        api("PATCH", `/channels/${c.id}`, { position: base + 1 + i + k }).catch(() => {})
      ));
      await sleep(80);
    }
    log(`✓ رُتّب ${ours.length} روم`, "ok");
  } catch (e) {
    log(`ترتيب: ${e.message}`, "er");
  }
}

// ===== DELETE ALL =====
async function runDelete() {
  const code = document.getElementById("delCode").value.trim();
  const msg = document.getElementById("delMsg");
  if (code !== "1234") { msg.textContent = "اكتب 1234 للتأكيد"; msg.className = "msg er"; return; }
  msg.textContent = "";
  openProgress("حذف الكل");

  try {
    log("جلب الرومات والرتب...", "in");
    const [chans, roles] = await Promise.all([
      api("GET", `/guilds/${G.id}/channels`).catch(() => []),
      api("GET", `/guilds/${G.id}/roles`).catch(() => [])
    ]);
    const delRoles = (roles || []).filter(r => r.name !== "@everyone" && !r.managed);
    const total = chans.length + delRoles.length;
    if (total === 0) { log("لا شيء للحذف", "er"); return; }
    log(`رومات: ${chans.length}  |  رتب: ${delRoles.length}`, "in");

    let ok = 0, fail = 0, done = 0;
    const items = [
      ...chans.map(c => ({ kind: "ch", id: c.id, name: c.name })),
      ...delRoles.map(r => ({ kind: "role", id: r.id, name: r.name }))
    ];

    for (let i = 0; i < items.length; i += PARALLEL) {
      if (stopIfNeeded()) return;
      const batch = items.slice(i, i + PARALLEL);
      const results = await Promise.all(batch.map(async (it) => {
        if (STOP) return { ok: false, it, err: "stopped" };
        try {
          if (it.kind === "ch") await api("DELETE", `/channels/${it.id}`);
          else await api("DELETE", `/guilds/${G.id}/roles/${it.id}`);
          return { ok: true, it };
        } catch (e) {
          return { ok: false, it, err: e.message };
        }
      }));
      for (const r of results) {
        if (r.err === "stopped") continue;
        done++;
        if (r.ok) { ok++; log(`[-] ${r.it.name}`, "ok"); }
        else { fail++; log(`[!] ${r.it.name}: ${r.err}`, "er"); }
      }
      stats(ok, fail, total - done);
      prog(Math.round(done / total * 100));
      await sleep(BATCH_DELAY);
    }
    log(`✓ اكتمل: ${ok} نجح، ${fail} فشل`, "ok");
  } catch (e) {
    log(`✗ ${e.message}`, "er");
  } finally {
    finishProgress();
  }
}

// ===== CREATE =====
async function runCreate() {
  const name = document.getElementById("creName").value.trim();
  const msgText = document.getElementById("creMsg").value.trim();
  const count = parseInt(document.getElementById("creCount").value);
  const type = parseInt(document.getElementById("creType").value);
  const msgBox = document.getElementById("creResultMsg");

  if (!name) { msgBox.textContent = "اسم القناة مطلوب"; msgBox.className = "msg er"; return; }
  if (!msgText) { msgBox.textContent = "الرسالة مطلوبة"; msgBox.className = "msg er"; return; }
  if (!count || count < 1 || count > 300) { msgBox.textContent = "العدد 1-300"; msgBox.className = "msg er"; return; }
  msgBox.textContent = "";

  openProgress("إنشاء رومات");
  log(`إنشاء ${count} روم — ${name}-N`, "in");

  try {
    let ok = 0, fail = 0, done = 0;

    for (let i = 0; i < count; i += PARALLEL) {
      if (stopIfNeeded()) return;
      const ids = [];
      for (let j = i; j < Math.min(i + PARALLEL, count); j++) ids.push(j + 1);

      const results = await Promise.all(ids.map(async (num) => {
        if (STOP) return { ok: false, num, err: "stopped" };
        const cname = `${name}-${num}`;
        try {
          const ch = await api("POST", `/guilds/${G.id}/channels`, { name: cname, type });
          return { ok: true, num, cname, ch };
        } catch (e) {
          return { ok: false, num, cname, err: e.message };
        }
      }));

      for (const r of results) {
        if (r.err === "stopped") continue;
        done++;
        if (r.ok) {
          ok++;
          log(`[+] ${r.cname}`, "ok");
          if (type === 0 && r.ch && r.ch.id) {
            api("POST", `/channels/${r.ch.id}/messages`, { content: msgText }).catch(() => {});
          }
        } else {
          fail++;
          log(`[!] ${r.cname}: ${r.err}`, "er");
        }
      }
      stats(ok, fail, count - done);
      prog(Math.round(done / count * 100));
      await sleep(BATCH_DELAY);
    }
    log(`✓ اكتمل: ${ok} نجح، ${fail} فشل`, "ok");

    if (ok > 0 && !STOP) {
      await sleep(400);
      await reorderByPrefix(name);
    }
  } catch (e) {
    log(`✗ ${e.message}`, "er");
  } finally {
    finishProgress();
  }
}

// ===== RENAME =====
async function runRename() {
  const name = document.getElementById("renName").value.trim();
  const msgBox = document.getElementById("renMsg");
  if (!name) { msgBox.textContent = "الاسم مطلوب"; msgBox.className = "msg er"; return; }
  msgBox.textContent = "";

  openProgress("إعادة تسمية");
  try {
    const chans = await fetchChannels();
    if (!chans.length) { log("لا رومات", "er"); return; }
    log(`تسمية ${chans.length} روم إلى ${name}-N`, "in");

    let ok = 0, fail = 0, done = 0;
    const total = chans.length;

    for (let i = 0; i < chans.length; i += PARALLEL) {
      if (stopIfNeeded()) return;
      const batch = chans.slice(i, i + PARALLEL);
      const results = await Promise.all(batch.map(async (c, k) => {
        if (STOP) return { ok: false, c, err: "stopped" };
        const idx = i + k + 1;
        const newName = `${name}-${idx}`;
        try {
          const payload = { name: newName };
          if (c.type === 0) payload.topic = "by nox";
          await api("PATCH", `/channels/${c.id}`, payload);
          return { ok: true, c, newName };
        } catch (e) {
          return { ok: false, c, newName, err: e.message };
        }
      }));
      for (const r of results) {
        if (r.err === "stopped") continue;
        done++;
        if (r.ok) { ok++; log(`[~] ${r.c.name} → ${r.newName}`, "ok"); }
        else { fail++; log(`[!] ${r.c.name}: ${r.err}`, "er"); }
      }
      stats(ok, fail, total - done);
      prog(Math.round(done / total * 100));
      await sleep(BATCH_DELAY);
    }
    log(`✓ اكتمل: ${ok} نجح، ${fail} فشل`, "ok");

    if (ok > 0 && !STOP) {
      await sleep(400);
      await reorderByPrefix(name);
    }
  } catch (e) {
    log(`✗ ${e.message}`, "er");
  } finally {
    finishProgress();
  }
}

// ===== BROADCAST =====
async function runBroadcast() {
  const text = document.getElementById("broText").value.trim();
  const times = parseInt(document.getElementById("broTimes").value);
  const msgBox = document.getElementById("broMsg");
  if (!text) { msgBox.textContent = "النص مطلوب"; msgBox.className = "msg er"; return; }
  if (!times || times < 1 || times > 10) { msgBox.textContent = "عدد 1-10"; msgBox.className = "msg er"; return; }
  msgBox.textContent = "";

  openProgress("إرسال نص");
  try {
    const chans = await fetchChannels();
    const textChans = chans.filter(c => c.type === 0);
    if (!textChans.length) { log("لا رومات نصية", "er"); return; }
    const total = textChans.length * times;
    log(`بث ${times}x إلى ${textChans.length} روم = ${total} رسالة`, "in");

    let ok = 0, fail = 0, done = 0;

    for (let i = 0; i < textChans.length; i += PARALLEL) {
      if (stopIfNeeded()) return;
      const batch = textChans.slice(i, i + PARALLEL);
      await Promise.all(batch.map(async (c) => {
        for (let n = 0; n < times; n++) {
          if (STOP) return;
          try {
            await api("POST", `/channels/${c.id}/messages`, { content: text });
            ok++; done++;
          } catch (e) {
            fail++; done++;
          }
          stats(ok, fail, total - done);
          prog(Math.round(done / total * 100));
          await sleep(MSG_DELAY);
        }
        log(`[✓] ${c.name}`, "ok");
      }));
      await sleep(BATCH_DELAY);
    }
    log(`✓ اكتمل: ${ok} إرسال، ${fail} فشل`, "ok");
  } catch (e) {
    log(`✗ ${e.message}`, "er");
  } finally {
    finishProgress();
  }
}

function esc(s) {
  if (s == null) return "";
  return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

// ===== Events =====
document.getElementById("tk").addEventListener("keypress", e => { if (e.key === "Enter") connect(); });
document.getElementById("tk").addEventListener("input", () => {
  const msg = document.getElementById("tokenMsg");
  if (msg && msg.className.includes("er")) {
    msg.textContent = "";
    msg.className = "msg";
  }
});
document.getElementById("delCode").addEventListener("keypress", e => { if (e.key === "Enter") runDelete(); });
document.getElementById("renName").addEventListener("keypress", e => { if (e.key === "Enter") runRename(); });
document.addEventListener("keydown", e => {
  if (e.key === "Escape") {
    const cur = document.querySelector(".scr.on");
    if (cur && cur.id !== "scr-token") {
      if (cur.id === "scr-progress") progressBackClick();
      else go("servers");
    }
  }
});
</script>
</body>
</html>"""


@app.route("/")
def index():
    return Response(HTML, content_type="text/html; charset=utf-8")


application = app
