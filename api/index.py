#!/usr/bin/env python3
"""NOX — Discord tool. Vercel-ready. v10."""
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
def headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return resp


@app.route("/health")
def health():
    return jsonify({"ok": True, "tg": NOX_TG, "version": "10.0"})


@app.route("/manifest.json")
def manifest():
    return Response(json.dumps({
        "name": "NOX — Discord Tool",
        "short_name": "NOX",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#06060c",
        "theme_color": "#dc2626",
        "lang": "ar",
        "dir": "rtl",
        "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }), content_type="application/manifest+json")


@app.route("/sw.js")
def sw():
    return Response(
        "self.addEventListener('install',e=>self.skipWaiting());"
        "self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));",
        content_type="application/javascript")


@app.route("/icon.svg")
def icon_svg():
    return Response(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        '<rect width="512" height="512" rx="112" fill="#06060c"/>'
        '<text x="256" y="336" font-family="Arial" font-size="260" '
        'font-weight="900" fill="#dc2626" text-anchor="middle">N</text>'
        '</svg>',
        content_type="image/svg+xml")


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


HTML = r"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#06060c">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="NOX">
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
  overflow-x:hidden;touch-action:manipulation;-webkit-text-size-adjust:100%;
}
.w{max-width:680px;margin:0 auto;width:100%}

header{text-align:center;padding:12px 0 22px}
.brand{
  font-size:40px;font-weight:900;letter-spacing:12px;
  background:linear-gradient(110deg,#ffffff 0%,#fecaca 30%,#f87171 50%,#ef4444 70%,#dc2626 100%);
  background-size:200% auto;
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  animation:logoShine 4s linear infinite;
  display:inline-block;padding:0 8px;
}
@keyframes logoShine{0%{background-position:0% center}100%{background-position:200% center}}
.logo-dot{
  display:inline-block;width:8px;height:8px;border-radius:50%;
  background:#ef4444;margin:0 4px;
  animation:dotBlink 1.8s ease-in-out infinite;vertical-align:middle;
}
@keyframes dotBlink{0%,100%{opacity:1}50%{opacity:.4}}
.logo-line{
  height:1px;width:120px;margin:6px auto 10px;
  background:linear-gradient(90deg,transparent,#dc2626,#ef4444,#dc2626,transparent);
}
.tg{font-size:12px;color:#8b95a5}
.tg a{
  color:#f87171;text-decoration:none;direction:ltr;
  display:inline-flex;align-items:center;gap:6px;
  padding:5px 14px;border-radius:100px;
  background:rgba(220,38,38,.12);
  border:1px solid rgba(220,38,38,.35);
  font-weight:600;
}

.install-btn{
  display:inline-flex;align-items:center;gap:6px;
  background:#059669;color:#fff;border:none;border-radius:100px;
  padding:6px 14px;font:inherit;font-size:11px;font-weight:700;
  cursor:pointer;min-height:32px;margin-top:10px;
}

.backrow{
  display:flex;align-items:center;gap:10px;margin-bottom:14px;
  position:sticky;top:0;z-index:10;padding:8px 0;
  background:#06060c;
}
.backbtn{
  background:rgba(220,38,38,.15);color:#f87171;
  border:1px solid rgba(220,38,38,.35);
  padding:9px 16px;border-radius:10px;
  font:inherit;font-size:13px;font-weight:700;
  cursor:pointer;min-height:40px;
  display:inline-flex;align-items:center;gap:6px;
  touch-action:manipulation;
}
.backbtn:disabled{opacity:.5;cursor:not-allowed}
.backbtn.stop-mode{background:rgba(127,29,29,.3);color:#fca5a5}
.backbtn .arr{font-size:15px;font-weight:900}
.crumb{color:#6b7280;font-size:12px;flex:1;text-align:right}
.refresh-btn{
  background:#16161f;color:#d4d4d8;
  border:1px solid #2a2a3a;
  padding:9px 14px;border-radius:10px;
  font:inherit;font-size:12px;font-weight:600;
  cursor:pointer;min-height:40px;
  display:inline-flex;align-items:center;gap:6px;
  touch-action:manipulation;
}
.refresh-btn .ico{font-size:14px}

.scr{display:none}
.scr.on{display:block;animation:fadeIn .18s ease}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}

.card{
  background:#12090a;
  border:1px solid rgba(220,38,38,.2);
  border-radius:14px;padding:18px;margin-bottom:14px;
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
  touch-action:manipulation;
}
input:focus,select:focus{outline:none;border-color:#dc2626}
input::placeholder{color:#5a2a2a;font-style:italic}

button{
  padding:11px 20px;background:#dc2626;
  color:#fff;border:none;border-radius:10px;
  font:inherit;font-size:14px;font-weight:700;
  cursor:pointer;min-height:46px;
  touch-action:manipulation;
  -webkit-tap-highlight-color:transparent;
  position:relative;z-index:1;
}
button:disabled{background:#2a1515;color:#6a3a3a;cursor:not-allowed}
button.red{background:#7f1d1d;border:1px solid #ef4444}
button.wide{width:100%}

.spin{
  display:inline-block;
  width:14px;height:14px;
  border:2px solid rgba(255,255,255,.3);
  border-top-color:#fff;
  border-radius:50%;
  animation:spin .7s linear infinite;
  vertical-align:middle;margin-left:6px;
}
@keyframes spin{to{transform:rotate(360deg)}}

#connectBtn{min-width:110px;position:relative;z-index:2}

.r{display:flex;gap:8px;align-items:stretch;margin-bottom:10px}
.r input,.r select{margin:0;flex:1;min-width:0}
.r button{flex-shrink:0}

.item{
  background:#16161f;padding:14px 16px;border-radius:10px;
  margin-bottom:8px;cursor:pointer;
  border:1px solid #262a3a;
  display:flex;justify-content:space-between;align-items:center;gap:12px;
  min-height:56px;touch-action:manipulation;
}
.item b{color:#fff;font-size:14px;font-weight:600;word-break:break-word;display:block}
.item small{color:#52525b;font-size:11px;font-family:monospace;direction:ltr;display:block;margin-top:2px}
.item .arrow{color:#52525b;font-size:18px;flex-shrink:0}
.item b span{color:#ef4444}

.menu-btn{
  width:100%;background:#16161f;color:#e4e4e7;
  border:1px solid #262a3a;border-radius:12px;
  padding:16px 18px;margin-bottom:10px;
  font:inherit;font-size:15px;font-weight:600;
  cursor:pointer;text-align:right;
  display:flex;justify-content:space-between;align-items:center;gap:12px;
  min-height:62px;touch-action:manipulation;
  box-shadow:none;
}
.menu-btn .lbl{display:flex;align-items:center;gap:12px}
.menu-btn .ico{font-size:22px;width:28px;text-align:center}
.menu-btn .txt{display:flex;flex-direction:column;align-items:flex-start;gap:2px}
.menu-btn .txt small{color:#6b7280;font-size:11px;font-weight:400}
.menu-btn .arrow{color:#52525b;font-size:20px;flex-shrink:0}
.menu-btn.danger{border-color:rgba(239,68,68,.35)}

.p{height:5px;background:#16161f;border-radius:3px;overflow:hidden;margin:14px 0}
.p i{display:block;height:100%;background:#dc2626;width:0}
.st{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:12px}
.st div{background:#16161f;padding:12px 8px;border-radius:10px;text-align:center;border:1px solid #262a3a}
.st b{display:block;font-size:20px;font-weight:800;line-height:1.2}
.st .a b{color:#4ade80}
.st .b b{color:#ef4444}
.st .c b{color:#f59e0b}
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
</style>
</head>
<body data-v="10">
<div class="w">

<header>
  <div class="brand">NOX<span class="logo-dot"></span></div>
  <div class="logo-line"></div>
  <div class="tg">
    <a href="https://t.me/Grh_shr7" target="_blank">✈ t.me/Grh_shr7</a>
  </div>
  <div>
    <button type="button" class="install-btn" id="installBtn" style="display:none">
      <span class="ic">📲</span> تثبيت التطبيق
    </button>
  </div>
</header>

<div class="scr on" id="scr-token">
  <div class="card">
    <div class="hd"><span><span class="ico">🔑</span> التوكن</span></div>
    <label for="tk">Bot Token</label>
    <div class="r">
      <input type="password" id="tk" name="password" placeholder="الصق التوكن هنا" autocomplete="current-password" autocapitalize="off" spellcheck="false" enterkeyhint="go">
      <button type="button" id="connectBtn">اتصال</button>
    </div>
    <div class="msg" id="tokenMsg"></div>
  </div>
</div>

<div class="scr" id="scr-servers">
  <div class="backrow">
    <button type="button" class="backbtn" id="backToToken"><span class="arr">→</span> رجوع</button>
    <div class="crumb">اختر سيرفر</div>
    <button type="button" class="refresh-btn" id="refreshServers"><span class="ico">↻</span> تحديث</button>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🖥️</span> السيرفرات</span></div>
    <div id="serversList"></div>
  </div>
</div>

<div class="scr" id="scr-menu">
  <div class="backrow">
    <button type="button" class="backbtn" id="backToServers"><span class="arr">→</span> رجوع</button>
    <div class="crumb" id="crumb-menu">القائمة</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">⚡</span> <span id="menuServerName"></span></span></div>
    <button type="button" class="menu-btn danger" id="btnDelete">
      <span class="lbl"><span class="ico">🗑️</span><span class="txt"><span>حذف جميع الرومات والرتب</span><small>لا رجعة — تأكيد بـ 1234</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" id="btnCreate">
      <span class="lbl"><span class="ico">➕</span><span class="txt"><span>إنشاء رومات</span><small>اسم + رسالة + عدد — ترتيب تلقائي</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" id="btnRename">
      <span class="lbl"><span class="ico">✏️</span><span class="txt"><span>إعادة تسمية الرومات</span><small>كل الرومات بنمط واحد — ترتيب تلقائي</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" id="btnBroadcast">
      <span class="lbl"><span class="ico">📢</span><span class="txt"><span>إرسال نص لكل الرومات</span><small>N مرة لكل روم نصي</small></span></span>
      <span class="arrow">←</span>
    </button>
  </div>
</div>

<div class="scr" id="scr-action-delete">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromDelete"><span class="arr">→</span> رجوع</button>
    <div class="crumb">حذف الكل</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🗑️</span> حذف جميع الرومات والرتب</span></div>
    <label>اكتب <b style="color:#ef4444">1234</b> للتأكيد</label>
    <div class="r">
      <input type="text" id="delCode" placeholder="1234" maxlength="4" inputmode="numeric" autocomplete="off">
      <button type="button" class="red" id="delBtn">حذف</button>
    </div>
    <div class="msg" id="delMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-create">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromCreate"><span class="arr">→</span> رجوع</button>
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
    <button type="button" class="wide" id="creBtn">إنشاء</button>
    <div class="msg" id="creResultMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-rename">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromRename"><span class="arr">→</span> رجوع</button>
    <div class="crumb">إعادة تسمية</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">✏️</span> إعادة تسمية الرومات</span></div>
    <label>الاسم الجديد</label>
    <div class="r">
      <input type="text" id="renName" placeholder="اكتب الاسم" autocomplete="off">
      <button type="button" id="renBtn">تسمية</button>
    </div>
    <div class="msg" id="renMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-broadcast">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromBroadcast"><span class="arr">→</span> رجوع</button>
    <div class="crumb">إرسال نص</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">📢</span> إرسال نص لكل الرومات</span></div>
    <label>النص</label>
    <input type="text" id="broText" placeholder="اكتب النص" autocomplete="off">
    <label>عدد المرات لكل روم</label>
    <div class="r">
      <input type="number" id="broTimes" placeholder="1-10" min="1" max="10">
      <button type="button" id="broBtn">إرسال</button>
    </div>
    <div class="msg" id="broMsg"></div>
  </div>
</div>

<div class="scr" id="scr-progress">
  <div class="backrow">
    <button type="button" class="backbtn" id="progBackBtn">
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
(function() {
  "use strict";

  console.log("[NOX v10] script start");

  var API = "/api";
  var TK = null;
  var GUILDS = [];
  var G = null;
  var STOP = false;
  var RUNNING = false;
  var CONNECTING = false;
  var startTime = 0;
  var timerId = null;
  var PARALLEL = 8;
  var BATCH_DELAY = 120;
  var MSG_DELAY = 150;
  var REORDER_BATCH = 4;

  // ===== PWA =====
  var deferredPrompt = null;

  window.addEventListener("beforeinstallprompt", function(e) {
    e.preventDefault();
    deferredPrompt = e;
    var btn = document.getElementById("installBtn");
    if (btn) btn.style.display = "inline-flex";
  });

  window.addEventListener("appinstalled", function() {
    var btn = document.getElementById("installBtn");
    if (btn) btn.style.display = "none";
  });

  function installApp() {
    if (!deferredPrompt) {
      var isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent);
      var isAndroid = /Android/.test(navigator.userAgent);
      var msg;
      if (isIOS) msg = "iPhone: زر المشاركة -> إضافة إلى الشاشة الرئيسية";
      else if (isAndroid) msg = "Android: القائمة -> تثبيت التطبيق";
      else msg = "الكمبيوتر: أيقونة + في شريط العنوان";
      alert(msg);
      return;
    }
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then(function(r) {
      deferredPrompt = null;
      if (r.outcome === "accepted") {
        var btn = document.getElementById("installBtn");
        if (btn) btn.style.display = "none";
      }
    });
  }

  if (/iPad|iPhone|iPod/.test(navigator.userAgent)) {
    var ib = document.getElementById("installBtn");
    if (ib) ib.style.display = "inline-flex";
  }

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function() {
      navigator.serviceWorker.register("/sw.js", { scope: "/" }).catch(function() {});
    });
  }

  // ===== UI helpers =====
  function go(screen) {
    if (screen !== "progress") STOP = false;
    document.querySelectorAll(".scr").forEach(function(s) { s.classList.remove("on"); });
    var el = document.getElementById("scr-" + screen);
    if (el) el.classList.add("on");
    window.scrollTo(0, 0);
  }

  function log(msg, cls) {
    var box = document.getElementById("logBox");
    if (!box) return;
    var d = document.createElement("div");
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

  function sleep(ms) {
    return new Promise(function(r) { setTimeout(r, ms); });
  }

  function progressBackClick() {
    if (RUNNING) {
      if (!STOP) {
        STOP = true;
        log("جاري الإيقاف...", "er");
        updateProgBack();
      }
    } else {
      go("menu");
    }
  }

  function updateProgBack() {
    var btn = document.getElementById("progBackBtn");
    var icon = document.getElementById("progBackIcon");
    var label = document.getElementById("progBackLabel");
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
    timerId = setInterval(function() {
      var el = document.getElementById("progTime");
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
    if (STOP) { log("أُوقف", "er"); return true; }
    return false;
  }

  async function api(method, path, body, retries) {
    if (retries === undefined) retries = 4;
    var opts = {
      method: method,
      headers: { "Authorization": "Bot " + TK, "Content-Type": "application/json" }
    };
    if (body) opts.body = JSON.stringify(body);

    try {
      var r = await fetch(API + path, opts);
      if (r.status === 204) return {};
      if (r.status === 429) {
        var wait = parseFloat(r.headers.get("Retry-After") || "1");
        await sleep(wait * 1000 + 50);
        if (retries > 0) return api(method, path, body, retries - 1);
        throw new Error("rate limit");
      }
      if (!r.ok) {
        var err = await r.json().catch(function() { return { message: r.statusText }; });
        if (r.status === 403 || r.status === 404) throw new Error(err.message || r.status);
        if (r.status >= 500 && retries > 0) {
          await sleep(300);
          return api(method, path, body, retries - 1);
        }
        throw new Error(err.message || r.status);
      }
      return r.json();
    } catch (e) {
      if (retries > 0 && e && e.message && e.message.indexOf("limit") === -1) {
        await sleep(250);
        return api(method, path, body, retries - 1);
      }
      throw e;
    }
  }

  // ===== CONNECT =====
  async function connect(event) {
    if (event && event.preventDefault) event.preventDefault();
    console.log("[NOX v10] connect() called");
    if (CONNECTING) return;

    var el = document.getElementById("tk");
    var msg = document.getElementById("tokenMsg");
    var btn = document.getElementById("connectBtn");

    try { el.blur(); } catch (_) {}

    btn.disabled = true;
    btn.innerHTML = 'جاري<span class="spin"></span>';
    msg.textContent = "جاري الاتصال...";
    msg.className = "msg";
    CONNECTING = true;

    var timeoutId = setTimeout(function() {
      if (CONNECTING) {
        CONNECTING = false;
        btn.disabled = false;
        btn.textContent = "اتصال";
        msg.textContent = "انتهت المهلة";
        msg.className = "msg er";
      }
    }, 15000);

    try {
      var t = (el.value || "").trim();
      if (!t) {
        el.focus();
        await sleep(40);
        el.blur();
        await sleep(200);
        t = (el.value || "").trim();
      }
      if (!t) {
        clearTimeout(timeoutId);
        CONNECTING = false;
        btn.disabled = false;
        btn.textContent = "اتصال";
        msg.textContent = "أدخل التوكن أولاً";
        msg.className = "msg er";
        el.focus();
        return;
      }

      console.log("[NOX v10] connecting token len=" + t.length);
      TK = t;
      var me = await api("GET", "/users/@me");
      console.log("[NOX v10] connected:", me.username);
      msg.textContent = "متصل: " + me.username;
      msg.className = "msg ok";
      await loadServers();
      go("servers");
    } catch (e) {
      console.error("[NOX v10] connect error:", e);
      TK = null;
      var err = e && e.message ? e.message : String(e);
      msg.textContent = "خطأ: " + err;
      msg.className = "msg er";
    } finally {
      clearTimeout(timeoutId);
      CONNECTING = false;
      btn.disabled = false;
      btn.textContent = "اتصال";
    }
  }

  async function loadServers() {
    var list = document.getElementById("serversList");
    list.innerHTML = '<div class="msg">تحميل...</div>';
    try {
      GUILDS = await api("GET", "/users/@me/guilds");
      if (!GUILDS.length) {
        list.innerHTML = '<div class="msg">لا سيرفرات</div>';
        return;
      }
      list.innerHTML = GUILDS.map(function(g, i) {
        return '<div class="item" data-i="' + i + '">' +
          '<div>' +
            '<b>' + esc(g.name) + (g.owner ? ' <span style="font-size:11px">★</span>' : '') + '</b>' +
            '<small>' + esc(g.id) + '</small>' +
          '</div>' +
          '<span class="arrow">←</span>' +
        '</div>';
      }).join("");
      list.querySelectorAll(".item").forEach(function(el) {
        el.addEventListener("click", function() {
          var i = parseInt(el.getAttribute("data-i"), 10);
          pickServer(i);
        });
      });
    } catch (e) {
      list.innerHTML = '<div class="msg er">' + esc(e.message) + '</div>';
    }
  }

  function pickServer(i) {
    G = GUILDS[i];
    document.getElementById("menuServerName").textContent = G.name;
    go("menu");
  }

  async function fetchChannels() {
    return await api("GET", "/guilds/" + G.id + "/channels");
  }

  // ===== REORDER (no regex escape) =====
  async function reorderByPrefix(prefix) {
    try {
      var chans = await api("GET", "/guilds/" + G.id + "/channels");
      var prefixDash = prefix + "-";
      var ours = [];
      for (var i = 0; i < chans.length; i++) {
        var c = chans[i];
        if (c.name.indexOf(prefixDash) === 0) {
          var rest = c.name.slice(prefixDash.length);
          var isNum = rest.length > 0;
          for (var j = 0; j < rest.length; j++) {
            var ch = rest.charCodeAt(j);
            if (ch < 48 || ch > 57) { isNum = false; break; }
          }
          if (isNum) {
            ours.push({ num: parseInt(rest, 10), id: c.id, position: c.position || 0 });
          }
        }
      }
      if (ours.length < 2) return;
      ours.sort(function(a, b) { return a.num - b.num; });
      var inOrder = true;
      for (var k = 1; k < ours.length; k++) {
        if (ours[k].position < ours[k - 1].position) { inOrder = false; break; }
      }
      if (inOrder) {
        log("الترتيب صحيح (" + ours.length + " روم)", "ok");
        return;
      }
      log("إعادة ترتيب " + ours.length + " روم...", "in");
      var oursIds = {};
      for (var m = 0; m < ours.length; m++) oursIds[ours[m].id] = true;
      var others = chans.filter(function(c) { return !oursIds[c.id]; });
      var base = -1;
      if (others.length > 0) {
        base = 0;
        for (var n = 0; n < others.length; n++) {
          if ((others[n].position || 0) > base) base = others[n].position || 0;
        }
      }
      for (var p = 0; p < ours.length; p += REORDER_BATCH) {
        if (STOP) return;
        var batch = ours.slice(p, p + REORDER_BATCH);
        await Promise.all(batch.map(function(c, idx) {
          return api("PATCH", "/channels/" + c.id, { position: base + 1 + p + idx }).catch(function() {});
        }));
        await sleep(80);
      }
      log("رُتّب " + ours.length + " روم", "ok");
    } catch (e) {
      log("ترتيب: " + e.message, "er");
    }
  }

  // ===== DELETE =====
  async function runDelete() {
    var code = document.getElementById("delCode").value.trim();
    var msg = document.getElementById("delMsg");
    if (code !== "1234") {
      msg.textContent = "اكتب 1234 للتأكيد";
      msg.className = "msg er";
      return;
    }
    msg.textContent = "";
    openProgress("حذف الكل");

    try {
      log("جلب الرومات والرتب...", "in");
      var r1 = await Promise.all([
        api("GET", "/guilds/" + G.id + "/channels").catch(function() { return []; }),
        api("GET", "/guilds/" + G.id + "/roles").catch(function() { return []; })
      ]);
      var chans = r1[0];
      var roles = r1[1];
      var delRoles = (roles || []).filter(function(r) {
        return r.name !== "@everyone" && !r.managed;
      });
      var total = chans.length + delRoles.length;
      if (total === 0) { log("لا شيء للحذف", "er"); return; }
      log("رومات: " + chans.length + " | رتب: " + delRoles.length, "in");

      var ok = 0, fail = 0, done = 0;
      var items = chans.map(function(c) { return { kind: "ch", id: c.id, name: c.name }; })
        .concat(delRoles.map(function(r) { return { kind: "role", id: r.id, name: r.name }; }));

      for (var i = 0; i < items.length; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var batch = items.slice(i, i + PARALLEL);
        var results = await Promise.all(batch.map(async function(it) {
          if (STOP) return { ok: false, it: it, err: "stopped" };
          try {
            if (it.kind === "ch") await api("DELETE", "/channels/" + it.id);
            else await api("DELETE", "/guilds/" + G.id + "/roles/" + it.id);
            return { ok: true, it: it };
          } catch (e) {
            return { ok: false, it: it, err: e.message };
          }
        }));
        for (var q = 0; q < results.length; q++) {
          var r = results[q];
          if (r.err === "stopped") continue;
          done++;
          if (r.ok) { ok++; log("[-] " + r.it.name, "ok"); }
          else { fail++; log("[!] " + r.it.name + ": " + r.err, "er"); }
        }
        stats(ok, fail, total - done);
        prog(Math.round(done / total * 100));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " نجح، " + fail + " فشل", "ok");
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  // ===== CREATE =====
  async function runCreate() {
    var name = document.getElementById("creName").value.trim();
    var msgText = document.getElementById("creMsg").value.trim();
    var count = parseInt(document.getElementById("creCount").value, 10);
    var type = parseInt(document.getElementById("creType").value, 10);
    var msgBox = document.getElementById("creResultMsg");

    if (!name) { msgBox.textContent = "اسم القناة مطلوب"; msgBox.className = "msg er"; return; }
    if (!msgText) { msgBox.textContent = "الرسالة مطلوبة"; msgBox.className = "msg er"; return; }
    if (!count || count < 1 || count > 300) { msgBox.textContent = "العدد 1-300"; msgBox.className = "msg er"; return; }
    msgBox.textContent = "";

    openProgress("إنشاء رومات");
    log("إنشاء " + count + " روم — " + name + "-N", "in");

    try {
      var ok = 0, fail = 0, done = 0;

      for (var i = 0; i < count; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var ids = [];
        for (var j = i; j < Math.min(i + PARALLEL, count); j++) ids.push(j + 1);
        var results = await Promise.all(ids.map(async function(num) {
          if (STOP) return { ok: false, num: num, err: "stopped" };
          var cname = name + "-" + num;
          try {
            var ch = await api("POST", "/guilds/" + G.id + "/channels", { name: cname, type: type });
            return { ok: true, num: num, cname: cname, ch: ch };
          } catch (e) {
            return { ok: false, num: num, cname: cname, err: e.message };
          }
        }));
        for (var q = 0; q < results.length; q++) {
          var r = results[q];
          if (r.err === "stopped") continue;
          done++;
          if (r.ok) {
            ok++;
            log("[+] " + r.cname, "ok");
            if (type === 0 && r.ch && r.ch.id) {
              api("POST", "/channels/" + r.ch.id + "/messages", { content: msgText }).catch(function() {});
            }
          } else {
            fail++;
            log("[!] " + r.cname + ": " + r.err, "er");
          }
        }
        stats(ok, fail, count - done);
        prog(Math.round(done / count * 100));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " نجح، " + fail + " فشل", "ok");

      if (ok > 0 && !STOP) {
        await sleep(400);
        await reorderByPrefix(name);
      }
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  // ===== RENAME =====
  async function runRename() {
    var name = document.getElementById("renName").value.trim();
    var msgBox = document.getElementById("renMsg");
    if (!name) { msgBox.textContent = "الاسم مطلوب"; msgBox.className = "msg er"; return; }
    msgBox.textContent = "";

    openProgress("إعادة تسمية");
    try {
      var chans = await fetchChannels();
      if (!chans.length) { log("لا رومات", "er"); return; }
      log("تسمية " + chans.length + " روم إلى " + name + "-N", "in");

      var ok = 0, fail = 0, done = 0;
      var total = chans.length;

      for (var i = 0; i < chans.length; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var batch = chans.slice(i, i + PARALLEL);
        var results = await Promise.all(batch.map(async function(c, k) {
          if (STOP) return { ok: false, c: c, err: "stopped" };
          var idx = i + k + 1;
          var newName = name + "-" + idx;
          try {
            var payload = { name: newName };
            if (c.type === 0) payload.topic = "by nox";
            await api("PATCH", "/channels/" + c.id, payload);
            return { ok: true, c: c, newName: newName };
          } catch (e) {
            return { ok: false, c: c, newName: newName, err: e.message };
          }
        }));
        for (var q = 0; q < results.length; q++) {
          var r = results[q];
          if (r.err === "stopped") continue;
          done++;
          if (r.ok) { ok++; log("[~] " + r.c.name + " -> " + r.newName, "ok"); }
          else { fail++; log("[!] " + r.c.name + ": " + r.err, "er"); }
        }
        stats(ok, fail, total - done);
        prog(Math.round(done / total * 100));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " نجح، " + fail + " فشل", "ok");

      if (ok > 0 && !STOP) {
        await sleep(400);
        await reorderByPrefix(name);
      }
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  // ===== BROADCAST =====
  async function runBroadcast() {
    var text = document.getElementById("broText").value.trim();
    var times = parseInt(document.getElementById("broTimes").value, 10);
    var msgBox = document.getElementById("broMsg");
    if (!text) { msgBox.textContent = "النص مطلوب"; msgBox.className = "msg er"; return; }
    if (!times || times < 1 || times > 10) { msgBox.textContent = "عدد 1-10"; msgBox.className = "msg er"; return; }
    msgBox.textContent = "";

    openProgress("إرسال نص");
    try {
      var chans = await fetchChannels();
      var textChans = chans.filter(function(c) { return c.type === 0; });
      if (!textChans.length) { log("لا رومات نصية", "er"); return; }
      var total = textChans.length * times;
      log("بث " + times + "x إلى " + textChans.length + " روم = " + total + " رسالة", "in");

      var ok = 0, fail = 0, done = 0;
      for (var i = 0; i < textChans.length; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var batch = textChans.slice(i, i + PARALLEL);
        await Promise.all(batch.map(async function(c) {
          for (var n = 0; n < times; n++) {
            if (STOP) return;
            try {
              await api("POST", "/channels/" + c.id + "/messages", { content: text });
              ok++; done++;
            } catch (e) { fail++; done++; }
            stats(ok, fail, total - done);
            prog(Math.round(done / total * 100));
            await sleep(MSG_DELAY);
          }
          log("[✓] " + c.name, "ok");
        }));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " إرسال، " + fail + " فشل", "ok");
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  function esc(s) {
    if (s == null) return "";
    return String(s).replace(/[&<>"']/g, function(c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // ===== ATTACH =====
  function attach() {
    console.log("[NOX v10] attaching handlers");

    function bind(id, fn) {
      var el = document.getElementById(id);
      if (el) { el.addEventListener("click", fn); }
      else { console.log("[NOX v10] MISSING #" + id); }
    }

    bind("connectBtn", connect);
    bind("backToToken", function() { go("token"); });
    bind("refreshServers", loadServers);
    bind("backToServers", function() { go("servers"); });
    bind("btnDelete", function() { go("action-delete"); });
    bind("btnCreate", function() { go("action-create"); });
    bind("btnRename", function() { go("action-rename"); });
    bind("btnBroadcast", function() { go("action-broadcast"); });
    bind("backFromDelete", function() { go("menu"); });
    bind("backFromCreate", function() { go("menu"); });
    bind("backFromRename", function() { go("menu"); });
    bind("backFromBroadcast", function() { go("menu"); });
    bind("delBtn", runDelete);
    bind("creBtn", runCreate);
    bind("renBtn", runRename);
    bind("broBtn", runBroadcast);
    bind("progBackBtn", progressBackClick);
    bind("installBtn", installApp);

    var tk = document.getElementById("tk");
    if (tk) {
      tk.addEventListener("keydown", function(e) {
        if (e.key === "Enter") { e.preventDefault(); connect(); }
      });
      tk.addEventListener("input", function() {
        var msg = document.getElementById("tokenMsg");
        if (msg && msg.className.indexOf("er") !== -1) {
          msg.textContent = "";
          msg.className = "msg";
        }
      });
    }
    var dc = document.getElementById("delCode");
    if (dc) dc.addEventListener("keydown", function(e) { if (e.key === "Enter") { e.preventDefault(); runDelete(); } });
    var rn = document.getElementById("renName");
    if (rn) rn.addEventListener("keydown", function(e) { if (e.key === "Enter") { e.preventDefault(); runRename(); } });

    document.addEventListener("keydown", function(e) {
      if (e.key === "Escape") {
        var cur = document.querySelector(".scr.on");
        if (cur && cur.id !== "scr-token") {
          if (cur.id === "scr-progress") progressBackClick();
          else go("servers");
        }
      }
    });

    console.log("[NOX v10] all handlers attached");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", attach);
  } else {
    attach();
  }

  console.log("[NOX v10] script end");
})();
</script>
</body>
</html>"""


@app.route("/")
def index():
    return Response(HTML, content_type="text/html; charset=utf-8")


application = app#!/usr/bin/env python3
"""NOX — Discord tool. Vercel-ready. v10."""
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
def headers(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
    resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return resp


@app.route("/health")
def health():
    return jsonify({"ok": True, "tg": NOX_TG, "version": "10.0"})


@app.route("/manifest.json")
def manifest():
    return Response(json.dumps({
        "name": "NOX — Discord Tool",
        "short_name": "NOX",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#06060c",
        "theme_color": "#dc2626",
        "lang": "ar",
        "dir": "rtl",
        "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml"}],
    }), content_type="application/manifest+json")


@app.route("/sw.js")
def sw():
    return Response(
        "self.addEventListener('install',e=>self.skipWaiting());"
        "self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));",
        content_type="application/javascript")


@app.route("/icon.svg")
def icon_svg():
    return Response(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        '<rect width="512" height="512" rx="112" fill="#06060c"/>'
        '<text x="256" y="336" font-family="Arial" font-size="260" '
        'font-weight="900" fill="#dc2626" text-anchor="middle">N</text>'
        '</svg>',
        content_type="image/svg+xml")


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


HTML = r"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="theme-color" content="#06060c">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="NOX">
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
  overflow-x:hidden;touch-action:manipulation;-webkit-text-size-adjust:100%;
}
.w{max-width:680px;margin:0 auto;width:100%}

header{text-align:center;padding:12px 0 22px}
.brand{
  font-size:40px;font-weight:900;letter-spacing:12px;
  background:linear-gradient(110deg,#ffffff 0%,#fecaca 30%,#f87171 50%,#ef4444 70%,#dc2626 100%);
  background-size:200% auto;
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  animation:logoShine 4s linear infinite;
  display:inline-block;padding:0 8px;
}
@keyframes logoShine{0%{background-position:0% center}100%{background-position:200% center}}
.logo-dot{
  display:inline-block;width:8px;height:8px;border-radius:50%;
  background:#ef4444;margin:0 4px;
  animation:dotBlink 1.8s ease-in-out infinite;vertical-align:middle;
}
@keyframes dotBlink{0%,100%{opacity:1}50%{opacity:.4}}
.logo-line{
  height:1px;width:120px;margin:6px auto 10px;
  background:linear-gradient(90deg,transparent,#dc2626,#ef4444,#dc2626,transparent);
}
.tg{font-size:12px;color:#8b95a5}
.tg a{
  color:#f87171;text-decoration:none;direction:ltr;
  display:inline-flex;align-items:center;gap:6px;
  padding:5px 14px;border-radius:100px;
  background:rgba(220,38,38,.12);
  border:1px solid rgba(220,38,38,.35);
  font-weight:600;
}

.install-btn{
  display:inline-flex;align-items:center;gap:6px;
  background:#059669;color:#fff;border:none;border-radius:100px;
  padding:6px 14px;font:inherit;font-size:11px;font-weight:700;
  cursor:pointer;min-height:32px;margin-top:10px;
}

.backrow{
  display:flex;align-items:center;gap:10px;margin-bottom:14px;
  position:sticky;top:0;z-index:10;padding:8px 0;
  background:#06060c;
}
.backbtn{
  background:rgba(220,38,38,.15);color:#f87171;
  border:1px solid rgba(220,38,38,.35);
  padding:9px 16px;border-radius:10px;
  font:inherit;font-size:13px;font-weight:700;
  cursor:pointer;min-height:40px;
  display:inline-flex;align-items:center;gap:6px;
  touch-action:manipulation;
}
.backbtn:disabled{opacity:.5;cursor:not-allowed}
.backbtn.stop-mode{background:rgba(127,29,29,.3);color:#fca5a5}
.backbtn .arr{font-size:15px;font-weight:900}
.crumb{color:#6b7280;font-size:12px;flex:1;text-align:right}
.refresh-btn{
  background:#16161f;color:#d4d4d8;
  border:1px solid #2a2a3a;
  padding:9px 14px;border-radius:10px;
  font:inherit;font-size:12px;font-weight:600;
  cursor:pointer;min-height:40px;
  display:inline-flex;align-items:center;gap:6px;
  touch-action:manipulation;
}
.refresh-btn .ico{font-size:14px}

.scr{display:none}
.scr.on{display:block;animation:fadeIn .18s ease}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}

.card{
  background:#12090a;
  border:1px solid rgba(220,38,38,.2);
  border-radius:14px;padding:18px;margin-bottom:14px;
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
  touch-action:manipulation;
}
input:focus,select:focus{outline:none;border-color:#dc2626}
input::placeholder{color:#5a2a2a;font-style:italic}

button{
  padding:11px 20px;background:#dc2626;
  color:#fff;border:none;border-radius:10px;
  font:inherit;font-size:14px;font-weight:700;
  cursor:pointer;min-height:46px;
  touch-action:manipulation;
  -webkit-tap-highlight-color:transparent;
  position:relative;z-index:1;
}
button:disabled{background:#2a1515;color:#6a3a3a;cursor:not-allowed}
button.red{background:#7f1d1d;border:1px solid #ef4444}
button.wide{width:100%}

.spin{
  display:inline-block;
  width:14px;height:14px;
  border:2px solid rgba(255,255,255,.3);
  border-top-color:#fff;
  border-radius:50%;
  animation:spin .7s linear infinite;
  vertical-align:middle;margin-left:6px;
}
@keyframes spin{to{transform:rotate(360deg)}}

#connectBtn{min-width:110px;position:relative;z-index:2}

.r{display:flex;gap:8px;align-items:stretch;margin-bottom:10px}
.r input,.r select{margin:0;flex:1;min-width:0}
.r button{flex-shrink:0}

.item{
  background:#16161f;padding:14px 16px;border-radius:10px;
  margin-bottom:8px;cursor:pointer;
  border:1px solid #262a3a;
  display:flex;justify-content:space-between;align-items:center;gap:12px;
  min-height:56px;touch-action:manipulation;
}
.item b{color:#fff;font-size:14px;font-weight:600;word-break:break-word;display:block}
.item small{color:#52525b;font-size:11px;font-family:monospace;direction:ltr;display:block;margin-top:2px}
.item .arrow{color:#52525b;font-size:18px;flex-shrink:0}
.item b span{color:#ef4444}

.menu-btn{
  width:100%;background:#16161f;color:#e4e4e7;
  border:1px solid #262a3a;border-radius:12px;
  padding:16px 18px;margin-bottom:10px;
  font:inherit;font-size:15px;font-weight:600;
  cursor:pointer;text-align:right;
  display:flex;justify-content:space-between;align-items:center;gap:12px;
  min-height:62px;touch-action:manipulation;
  box-shadow:none;
}
.menu-btn .lbl{display:flex;align-items:center;gap:12px}
.menu-btn .ico{font-size:22px;width:28px;text-align:center}
.menu-btn .txt{display:flex;flex-direction:column;align-items:flex-start;gap:2px}
.menu-btn .txt small{color:#6b7280;font-size:11px;font-weight:400}
.menu-btn .arrow{color:#52525b;font-size:20px;flex-shrink:0}
.menu-btn.danger{border-color:rgba(239,68,68,.35)}

.p{height:5px;background:#16161f;border-radius:3px;overflow:hidden;margin:14px 0}
.p i{display:block;height:100%;background:#dc2626;width:0}
.st{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:12px}
.st div{background:#16161f;padding:12px 8px;border-radius:10px;text-align:center;border:1px solid #262a3a}
.st b{display:block;font-size:20px;font-weight:800;line-height:1.2}
.st .a b{color:#4ade80}
.st .b b{color:#ef4444}
.st .c b{color:#f59e0b}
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
</style>
</head>
<body data-v="10">
<div class="w">

<header>
  <div class="brand">NOX<span class="logo-dot"></span></div>
  <div class="logo-line"></div>
  <div class="tg">
    <a href="https://t.me/Grh_shr7" target="_blank">✈ t.me/Grh_shr7</a>
  </div>
  <div>
    <button type="button" class="install-btn" id="installBtn" style="display:none">
      <span class="ic">📲</span> تثبيت التطبيق
    </button>
  </div>
</header>

<div class="scr on" id="scr-token">
  <div class="card">
    <div class="hd"><span><span class="ico">🔑</span> التوكن</span></div>
    <label for="tk">Bot Token</label>
    <div class="r">
      <input type="password" id="tk" name="password" placeholder="الصق التوكن هنا" autocomplete="current-password" autocapitalize="off" spellcheck="false" enterkeyhint="go">
      <button type="button" id="connectBtn">اتصال</button>
    </div>
    <div class="msg" id="tokenMsg"></div>
  </div>
</div>

<div class="scr" id="scr-servers">
  <div class="backrow">
    <button type="button" class="backbtn" id="backToToken"><span class="arr">→</span> رجوع</button>
    <div class="crumb">اختر سيرفر</div>
    <button type="button" class="refresh-btn" id="refreshServers"><span class="ico">↻</span> تحديث</button>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🖥️</span> السيرفرات</span></div>
    <div id="serversList"></div>
  </div>
</div>

<div class="scr" id="scr-menu">
  <div class="backrow">
    <button type="button" class="backbtn" id="backToServers"><span class="arr">→</span> رجوع</button>
    <div class="crumb" id="crumb-menu">القائمة</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">⚡</span> <span id="menuServerName"></span></span></div>
    <button type="button" class="menu-btn danger" id="btnDelete">
      <span class="lbl"><span class="ico">🗑️</span><span class="txt"><span>حذف جميع الرومات والرتب</span><small>لا رجعة — تأكيد بـ 1234</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" id="btnCreate">
      <span class="lbl"><span class="ico">➕</span><span class="txt"><span>إنشاء رومات</span><small>اسم + رسالة + عدد — ترتيب تلقائي</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" id="btnRename">
      <span class="lbl"><span class="ico">✏️</span><span class="txt"><span>إعادة تسمية الرومات</span><small>كل الرومات بنمط واحد — ترتيب تلقائي</small></span></span>
      <span class="arrow">←</span>
    </button>
    <button type="button" class="menu-btn" id="btnBroadcast">
      <span class="lbl"><span class="ico">📢</span><span class="txt"><span>إرسال نص لكل الرومات</span><small>N مرة لكل روم نصي</small></span></span>
      <span class="arrow">←</span>
    </button>
  </div>
</div>

<div class="scr" id="scr-action-delete">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromDelete"><span class="arr">→</span> رجوع</button>
    <div class="crumb">حذف الكل</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🗑️</span> حذف جميع الرومات والرتب</span></div>
    <label>اكتب <b style="color:#ef4444">1234</b> للتأكيد</label>
    <div class="r">
      <input type="text" id="delCode" placeholder="1234" maxlength="4" inputmode="numeric" autocomplete="off">
      <button type="button" class="red" id="delBtn">حذف</button>
    </div>
    <div class="msg" id="delMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-create">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromCreate"><span class="arr">→</span> رجوع</button>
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
    <button type="button" class="wide" id="creBtn">إنشاء</button>
    <div class="msg" id="creResultMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-rename">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromRename"><span class="arr">→</span> رجوع</button>
    <div class="crumb">إعادة تسمية</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">✏️</span> إعادة تسمية الرومات</span></div>
    <label>الاسم الجديد</label>
    <div class="r">
      <input type="text" id="renName" placeholder="اكتب الاسم" autocomplete="off">
      <button type="button" id="renBtn">تسمية</button>
    </div>
    <div class="msg" id="renMsg"></div>
  </div>
</div>

<div class="scr" id="scr-action-broadcast">
  <div class="backrow">
    <button type="button" class="backbtn" id="backFromBroadcast"><span class="arr">→</span> رجوع</button>
    <div class="crumb">إرسال نص</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">📢</span> إرسال نص لكل الرومات</span></div>
    <label>النص</label>
    <input type="text" id="broText" placeholder="اكتب النص" autocomplete="off">
    <label>عدد المرات لكل روم</label>
    <div class="r">
      <input type="number" id="broTimes" placeholder="1-10" min="1" max="10">
      <button type="button" id="broBtn">إرسال</button>
    </div>
    <div class="msg" id="broMsg"></div>
  </div>
</div>

<div class="scr" id="scr-progress">
  <div class="backrow">
    <button type="button" class="backbtn" id="progBackBtn">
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
(function() {
  "use strict";

  console.log("[NOX v10] script start");

  var API = "/api";
  var TK = null;
  var GUILDS = [];
  var G = null;
  var STOP = false;
  var RUNNING = false;
  var CONNECTING = false;
  var startTime = 0;
  var timerId = null;
  var PARALLEL = 8;
  var BATCH_DELAY = 120;
  var MSG_DELAY = 150;
  var REORDER_BATCH = 4;

  // ===== PWA =====
  var deferredPrompt = null;

  window.addEventListener("beforeinstallprompt", function(e) {
    e.preventDefault();
    deferredPrompt = e;
    var btn = document.getElementById("installBtn");
    if (btn) btn.style.display = "inline-flex";
  });

  window.addEventListener("appinstalled", function() {
    var btn = document.getElementById("installBtn");
    if (btn) btn.style.display = "none";
  });

  function installApp() {
    if (!deferredPrompt) {
      var isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent);
      var isAndroid = /Android/.test(navigator.userAgent);
      var msg;
      if (isIOS) msg = "iPhone: زر المشاركة -> إضافة إلى الشاشة الرئيسية";
      else if (isAndroid) msg = "Android: القائمة -> تثبيت التطبيق";
      else msg = "الكمبيوتر: أيقونة + في شريط العنوان";
      alert(msg);
      return;
    }
    deferredPrompt.prompt();
    deferredPrompt.userChoice.then(function(r) {
      deferredPrompt = null;
      if (r.outcome === "accepted") {
        var btn = document.getElementById("installBtn");
        if (btn) btn.style.display = "none";
      }
    });
  }

  if (/iPad|iPhone|iPod/.test(navigator.userAgent)) {
    var ib = document.getElementById("installBtn");
    if (ib) ib.style.display = "inline-flex";
  }

  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function() {
      navigator.serviceWorker.register("/sw.js", { scope: "/" }).catch(function() {});
    });
  }

  // ===== UI helpers =====
  function go(screen) {
    if (screen !== "progress") STOP = false;
    document.querySelectorAll(".scr").forEach(function(s) { s.classList.remove("on"); });
    var el = document.getElementById("scr-" + screen);
    if (el) el.classList.add("on");
    window.scrollTo(0, 0);
  }

  function log(msg, cls) {
    var box = document.getElementById("logBox");
    if (!box) return;
    var d = document.createElement("div");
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

  function sleep(ms) {
    return new Promise(function(r) { setTimeout(r, ms); });
  }

  function progressBackClick() {
    if (RUNNING) {
      if (!STOP) {
        STOP = true;
        log("جاري الإيقاف...", "er");
        updateProgBack();
      }
    } else {
      go("menu");
    }
  }

  function updateProgBack() {
    var btn = document.getElementById("progBackBtn");
    var icon = document.getElementById("progBackIcon");
    var label = document.getElementById("progBackLabel");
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
    timerId = setInterval(function() {
      var el = document.getElementById("progTime");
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
    if (STOP) { log("أُوقف", "er"); return true; }
    return false;
  }

  async function api(method, path, body, retries) {
    if (retries === undefined) retries = 4;
    var opts = {
      method: method,
      headers: { "Authorization": "Bot " + TK, "Content-Type": "application/json" }
    };
    if (body) opts.body = JSON.stringify(body);

    try {
      var r = await fetch(API + path, opts);
      if (r.status === 204) return {};
      if (r.status === 429) {
        var wait = parseFloat(r.headers.get("Retry-After") || "1");
        await sleep(wait * 1000 + 50);
        if (retries > 0) return api(method, path, body, retries - 1);
        throw new Error("rate limit");
      }
      if (!r.ok) {
        var err = await r.json().catch(function() { return { message: r.statusText }; });
        if (r.status === 403 || r.status === 404) throw new Error(err.message || r.status);
        if (r.status >= 500 && retries > 0) {
          await sleep(300);
          return api(method, path, body, retries - 1);
        }
        throw new Error(err.message || r.status);
      }
      return r.json();
    } catch (e) {
      if (retries > 0 && e && e.message && e.message.indexOf("limit") === -1) {
        await sleep(250);
        return api(method, path, body, retries - 1);
      }
      throw e;
    }
  }

  // ===== CONNECT =====
  async function connect(event) {
    if (event && event.preventDefault) event.preventDefault();
    console.log("[NOX v10] connect() called");
    if (CONNECTING) return;

    var el = document.getElementById("tk");
    var msg = document.getElementById("tokenMsg");
    var btn = document.getElementById("connectBtn");

    try { el.blur(); } catch (_) {}

    btn.disabled = true;
    btn.innerHTML = 'جاري<span class="spin"></span>';
    msg.textContent = "جاري الاتصال...";
    msg.className = "msg";
    CONNECTING = true;

    var timeoutId = setTimeout(function() {
      if (CONNECTING) {
        CONNECTING = false;
        btn.disabled = false;
        btn.textContent = "اتصال";
        msg.textContent = "انتهت المهلة";
        msg.className = "msg er";
      }
    }, 15000);

    try {
      var t = (el.value || "").trim();
      if (!t) {
        el.focus();
        await sleep(40);
        el.blur();
        await sleep(200);
        t = (el.value || "").trim();
      }
      if (!t) {
        clearTimeout(timeoutId);
        CONNECTING = false;
        btn.disabled = false;
        btn.textContent = "اتصال";
        msg.textContent = "أدخل التوكن أولاً";
        msg.className = "msg er";
        el.focus();
        return;
      }

      console.log("[NOX v10] connecting token len=" + t.length);
      TK = t;
      var me = await api("GET", "/users/@me");
      console.log("[NOX v10] connected:", me.username);
      msg.textContent = "متصل: " + me.username;
      msg.className = "msg ok";
      await loadServers();
      go("servers");
    } catch (e) {
      console.error("[NOX v10] connect error:", e);
      TK = null;
      var err = e && e.message ? e.message : String(e);
      msg.textContent = "خطأ: " + err;
      msg.className = "msg er";
    } finally {
      clearTimeout(timeoutId);
      CONNECTING = false;
      btn.disabled = false;
      btn.textContent = "اتصال";
    }
  }

  async function loadServers() {
    var list = document.getElementById("serversList");
    list.innerHTML = '<div class="msg">تحميل...</div>';
    try {
      GUILDS = await api("GET", "/users/@me/guilds");
      if (!GUILDS.length) {
        list.innerHTML = '<div class="msg">لا سيرفرات</div>';
        return;
      }
      list.innerHTML = GUILDS.map(function(g, i) {
        return '<div class="item" data-i="' + i + '">' +
          '<div>' +
            '<b>' + esc(g.name) + (g.owner ? ' <span style="font-size:11px">★</span>' : '') + '</b>' +
            '<small>' + esc(g.id) + '</small>' +
          '</div>' +
          '<span class="arrow">←</span>' +
        '</div>';
      }).join("");
      list.querySelectorAll(".item").forEach(function(el) {
        el.addEventListener("click", function() {
          var i = parseInt(el.getAttribute("data-i"), 10);
          pickServer(i);
        });
      });
    } catch (e) {
      list.innerHTML = '<div class="msg er">' + esc(e.message) + '</div>';
    }
  }

  function pickServer(i) {
    G = GUILDS[i];
    document.getElementById("menuServerName").textContent = G.name;
    go("menu");
  }

  async function fetchChannels() {
    return await api("GET", "/guilds/" + G.id + "/channels");
  }

  // ===== REORDER (no regex escape) =====
  async function reorderByPrefix(prefix) {
    try {
      var chans = await api("GET", "/guilds/" + G.id + "/channels");
      var prefixDash = prefix + "-";
      var ours = [];
      for (var i = 0; i < chans.length; i++) {
        var c = chans[i];
        if (c.name.indexOf(prefixDash) === 0) {
          var rest = c.name.slice(prefixDash.length);
          var isNum = rest.length > 0;
          for (var j = 0; j < rest.length; j++) {
            var ch = rest.charCodeAt(j);
            if (ch < 48 || ch > 57) { isNum = false; break; }
          }
          if (isNum) {
            ours.push({ num: parseInt(rest, 10), id: c.id, position: c.position || 0 });
          }
        }
      }
      if (ours.length < 2) return;
      ours.sort(function(a, b) { return a.num - b.num; });
      var inOrder = true;
      for (var k = 1; k < ours.length; k++) {
        if (ours[k].position < ours[k - 1].position) { inOrder = false; break; }
      }
      if (inOrder) {
        log("الترتيب صحيح (" + ours.length + " روم)", "ok");
        return;
      }
      log("إعادة ترتيب " + ours.length + " روم...", "in");
      var oursIds = {};
      for (var m = 0; m < ours.length; m++) oursIds[ours[m].id] = true;
      var others = chans.filter(function(c) { return !oursIds[c.id]; });
      var base = -1;
      if (others.length > 0) {
        base = 0;
        for (var n = 0; n < others.length; n++) {
          if ((others[n].position || 0) > base) base = others[n].position || 0;
        }
      }
      for (var p = 0; p < ours.length; p += REORDER_BATCH) {
        if (STOP) return;
        var batch = ours.slice(p, p + REORDER_BATCH);
        await Promise.all(batch.map(function(c, idx) {
          return api("PATCH", "/channels/" + c.id, { position: base + 1 + p + idx }).catch(function() {});
        }));
        await sleep(80);
      }
      log("رُتّب " + ours.length + " روم", "ok");
    } catch (e) {
      log("ترتيب: " + e.message, "er");
    }
  }

  // ===== DELETE =====
  async function runDelete() {
    var code = document.getElementById("delCode").value.trim();
    var msg = document.getElementById("delMsg");
    if (code !== "1234") {
      msg.textContent = "اكتب 1234 للتأكيد";
      msg.className = "msg er";
      return;
    }
    msg.textContent = "";
    openProgress("حذف الكل");

    try {
      log("جلب الرومات والرتب...", "in");
      var r1 = await Promise.all([
        api("GET", "/guilds/" + G.id + "/channels").catch(function() { return []; }),
        api("GET", "/guilds/" + G.id + "/roles").catch(function() { return []; })
      ]);
      var chans = r1[0];
      var roles = r1[1];
      var delRoles = (roles || []).filter(function(r) {
        return r.name !== "@everyone" && !r.managed;
      });
      var total = chans.length + delRoles.length;
      if (total === 0) { log("لا شيء للحذف", "er"); return; }
      log("رومات: " + chans.length + " | رتب: " + delRoles.length, "in");

      var ok = 0, fail = 0, done = 0;
      var items = chans.map(function(c) { return { kind: "ch", id: c.id, name: c.name }; })
        .concat(delRoles.map(function(r) { return { kind: "role", id: r.id, name: r.name }; }));

      for (var i = 0; i < items.length; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var batch = items.slice(i, i + PARALLEL);
        var results = await Promise.all(batch.map(async function(it) {
          if (STOP) return { ok: false, it: it, err: "stopped" };
          try {
            if (it.kind === "ch") await api("DELETE", "/channels/" + it.id);
            else await api("DELETE", "/guilds/" + G.id + "/roles/" + it.id);
            return { ok: true, it: it };
          } catch (e) {
            return { ok: false, it: it, err: e.message };
          }
        }));
        for (var q = 0; q < results.length; q++) {
          var r = results[q];
          if (r.err === "stopped") continue;
          done++;
          if (r.ok) { ok++; log("[-] " + r.it.name, "ok"); }
          else { fail++; log("[!] " + r.it.name + ": " + r.err, "er"); }
        }
        stats(ok, fail, total - done);
        prog(Math.round(done / total * 100));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " نجح، " + fail + " فشل", "ok");
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  // ===== CREATE =====
  async function runCreate() {
    var name = document.getElementById("creName").value.trim();
    var msgText = document.getElementById("creMsg").value.trim();
    var count = parseInt(document.getElementById("creCount").value, 10);
    var type = parseInt(document.getElementById("creType").value, 10);
    var msgBox = document.getElementById("creResultMsg");

    if (!name) { msgBox.textContent = "اسم القناة مطلوب"; msgBox.className = "msg er"; return; }
    if (!msgText) { msgBox.textContent = "الرسالة مطلوبة"; msgBox.className = "msg er"; return; }
    if (!count || count < 1 || count > 300) { msgBox.textContent = "العدد 1-300"; msgBox.className = "msg er"; return; }
    msgBox.textContent = "";

    openProgress("إنشاء رومات");
    log("إنشاء " + count + " روم — " + name + "-N", "in");

    try {
      var ok = 0, fail = 0, done = 0;

      for (var i = 0; i < count; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var ids = [];
        for (var j = i; j < Math.min(i + PARALLEL, count); j++) ids.push(j + 1);
        var results = await Promise.all(ids.map(async function(num) {
          if (STOP) return { ok: false, num: num, err: "stopped" };
          var cname = name + "-" + num;
          try {
            var ch = await api("POST", "/guilds/" + G.id + "/channels", { name: cname, type: type });
            return { ok: true, num: num, cname: cname, ch: ch };
          } catch (e) {
            return { ok: false, num: num, cname: cname, err: e.message };
          }
        }));
        for (var q = 0; q < results.length; q++) {
          var r = results[q];
          if (r.err === "stopped") continue;
          done++;
          if (r.ok) {
            ok++;
            log("[+] " + r.cname, "ok");
            if (type === 0 && r.ch && r.ch.id) {
              api("POST", "/channels/" + r.ch.id + "/messages", { content: msgText }).catch(function() {});
            }
          } else {
            fail++;
            log("[!] " + r.cname + ": " + r.err, "er");
          }
        }
        stats(ok, fail, count - done);
        prog(Math.round(done / count * 100));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " نجح، " + fail + " فشل", "ok");

      if (ok > 0 && !STOP) {
        await sleep(400);
        await reorderByPrefix(name);
      }
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  // ===== RENAME =====
  async function runRename() {
    var name = document.getElementById("renName").value.trim();
    var msgBox = document.getElementById("renMsg");
    if (!name) { msgBox.textContent = "الاسم مطلوب"; msgBox.className = "msg er"; return; }
    msgBox.textContent = "";

    openProgress("إعادة تسمية");
    try {
      var chans = await fetchChannels();
      if (!chans.length) { log("لا رومات", "er"); return; }
      log("تسمية " + chans.length + " روم إلى " + name + "-N", "in");

      var ok = 0, fail = 0, done = 0;
      var total = chans.length;

      for (var i = 0; i < chans.length; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var batch = chans.slice(i, i + PARALLEL);
        var results = await Promise.all(batch.map(async function(c, k) {
          if (STOP) return { ok: false, c: c, err: "stopped" };
          var idx = i + k + 1;
          var newName = name + "-" + idx;
          try {
            var payload = { name: newName };
            if (c.type === 0) payload.topic = "by nox";
            await api("PATCH", "/channels/" + c.id, payload);
            return { ok: true, c: c, newName: newName };
          } catch (e) {
            return { ok: false, c: c, newName: newName, err: e.message };
          }
        }));
        for (var q = 0; q < results.length; q++) {
          var r = results[q];
          if (r.err === "stopped") continue;
          done++;
          if (r.ok) { ok++; log("[~] " + r.c.name + " -> " + r.newName, "ok"); }
          else { fail++; log("[!] " + r.c.name + ": " + r.err, "er"); }
        }
        stats(ok, fail, total - done);
        prog(Math.round(done / total * 100));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " نجح، " + fail + " فشل", "ok");

      if (ok > 0 && !STOP) {
        await sleep(400);
        await reorderByPrefix(name);
      }
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  // ===== BROADCAST =====
  async function runBroadcast() {
    var text = document.getElementById("broText").value.trim();
    var times = parseInt(document.getElementById("broTimes").value, 10);
    var msgBox = document.getElementById("broMsg");
    if (!text) { msgBox.textContent = "النص مطلوب"; msgBox.className = "msg er"; return; }
    if (!times || times < 1 || times > 10) { msgBox.textContent = "عدد 1-10"; msgBox.className = "msg er"; return; }
    msgBox.textContent = "";

    openProgress("إرسال نص");
    try {
      var chans = await fetchChannels();
      var textChans = chans.filter(function(c) { return c.type === 0; });
      if (!textChans.length) { log("لا رومات نصية", "er"); return; }
      var total = textChans.length * times;
      log("بث " + times + "x إلى " + textChans.length + " روم = " + total + " رسالة", "in");

      var ok = 0, fail = 0, done = 0;
      for (var i = 0; i < textChans.length; i += PARALLEL) {
        if (stopIfNeeded()) return;
        var batch = textChans.slice(i, i + PARALLEL);
        await Promise.all(batch.map(async function(c) {
          for (var n = 0; n < times; n++) {
            if (STOP) return;
            try {
              await api("POST", "/channels/" + c.id + "/messages", { content: text });
              ok++; done++;
            } catch (e) { fail++; done++; }
            stats(ok, fail, total - done);
            prog(Math.round(done / total * 100));
            await sleep(MSG_DELAY);
          }
          log("[✓] " + c.name, "ok");
        }));
        await sleep(BATCH_DELAY);
      }
      log("اكتمل: " + ok + " إرسال، " + fail + " فشل", "ok");
    } catch (e) {
      log("خطأ: " + e.message, "er");
    } finally {
      finishProgress();
    }
  }

  function esc(s) {
    if (s == null) return "";
    return String(s).replace(/[&<>"']/g, function(c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // ===== ATTACH =====
  function attach() {
    console.log("[NOX v10] attaching handlers");

    function bind(id, fn) {
      var el = document.getElementById(id);
      if (el) { el.addEventListener("click", fn); }
      else { console.log("[NOX v10] MISSING #" + id); }
    }

    bind("connectBtn", connect);
    bind("backToToken", function() { go("token"); });
    bind("refreshServers", loadServers);
    bind("backToServers", function() { go("servers"); });
    bind("btnDelete", function() { go("action-delete"); });
    bind("btnCreate", function() { go("action-create"); });
    bind("btnRename", function() { go("action-rename"); });
    bind("btnBroadcast", function() { go("action-broadcast"); });
    bind("backFromDelete", function() { go("menu"); });
    bind("backFromCreate", function() { go("menu"); });
    bind("backFromRename", function() { go("menu"); });
    bind("backFromBroadcast", function() { go("menu"); });
    bind("delBtn", runDelete);
    bind("creBtn", runCreate);
    bind("renBtn", runRename);
    bind("broBtn", runBroadcast);
    bind("progBackBtn", progressBackClick);
    bind("installBtn", installApp);

    var tk = document.getElementById("tk");
    if (tk) {
      tk.addEventListener("keydown", function(e) {
        if (e.key === "Enter") { e.preventDefault(); connect(); }
      });
      tk.addEventListener("input", function() {
        var msg = document.getElementById("tokenMsg");
        if (msg && msg.className.indexOf("er") !== -1) {
          msg.textContent = "";
          msg.className = "msg";
        }
      });
    }
    var dc = document.getElementById("delCode");
    if (dc) dc.addEventListener("keydown", function(e) { if (e.key === "Enter") { e.preventDefault(); runDelete(); } });
    var rn = document.getElementById("renName");
    if (rn) rn.addEventListener("keydown", function(e) { if (e.key === "Enter") { e.preventDefault(); runRename(); } });

    document.addEventListener("keydown", function(e) {
      if (e.key === "Escape") {
        var cur = document.querySelector(".scr.on");
        if (cur && cur.id !== "scr-token") {
          if (cur.id === "scr-progress") progressBackClick();
          else go("servers");
        }
      }
    });

    console.log("[NOX v10] all handlers attached");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", attach);
  } else {
    attach();
  }

  console.log("[NOX v10] script end");
})();
</script>
</body>
</html>"""


@app.route("/")
def index():
    return Response(HTML, content_type="text/html; charset=utf-8")


application = app
