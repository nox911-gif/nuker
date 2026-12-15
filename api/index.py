#!/usr/bin/env python3
"""NOX — Discord tool. Vercel-ready."""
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
    return jsonify({"ok": True, "tg": NOX_TG, "version": "3.0"})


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
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#08080f">
<title>NOX</title>
<style>
*{margin:0;padding:0;box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{
  background:#08080f;color:#d4d4d8;
  font:14px/1.5 -apple-system,'Segoe UI',Tahoma,sans-serif;
  min-height:100vh;
  padding:max(16px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right))
          max(16px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));
  background-image:
    radial-gradient(ellipse 80% 50% at 50% 0%, rgba(124,58,237,.12), transparent),
    radial-gradient(ellipse 60% 40% at 50% 100%, rgba(168,85,247,.06), transparent);
  background-attachment:fixed;
}
.w{max-width:640px;margin:0 auto;width:100%}

/* ===== Header ===== */
header{text-align:center;padding:8px 0 16px}
.brand{
  font-size:28px;font-weight:900;letter-spacing:6px;
  background:linear-gradient(135deg,#fff 0%,#c084fc 50%,#7c3aed 100%);
  -webkit-background-clip:text;background-clip:text;
  color:transparent;-webkit-text-fill-color:transparent;
  text-shadow:0 0 40px rgba(124,58,237,.35);
  margin-bottom:6px;
}
.tg{
  font-size:12px;color:#8b95a5;
}
.tg a{
  color:#c084fc;text-decoration:none;direction:ltr;
  display:inline-flex;align-items:center;gap:4px;
  padding:4px 10px;border-radius:100px;
  background:rgba(124,58,237,.1);
  border:1px solid rgba(124,58,237,.25);
  transition:all .15s;
}
.tg a:hover{background:rgba(124,58,237,.2);border-color:#7c3aed}

/* ===== Back ===== */
.backrow{
  display:flex;align-items:center;gap:8px;margin-bottom:12px;
}
.backbtn{
  background:rgba(124,58,237,.1);color:#c084fc;
  border:1px solid rgba(124,58,237,.25);
  padding:8px 14px;border-radius:8px;
  font:inherit;font-size:13px;font-weight:600;
  cursor:pointer;min-height:38px;
  display:inline-flex;align-items:center;gap:6px;
}
.backbtn:hover{background:rgba(124,58,237,.2)}
.crumb{color:#6b7280;font-size:12px}

/* ===== Screens ===== */
.scr{display:none;animation:fadeIn .15s ease}
.scr.on{display:block}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}

/* ===== Card ===== */
.card{
  background:#0f0f18;
  border:1px solid rgba(124,58,237,.15);
  border-radius:12px;
  padding:16px;
  margin-bottom:12px;
  box-shadow:0 4px 24px rgba(0,0,0,.4);
}
.card .hd{
  color:#fff;font-size:14px;font-weight:700;
  margin-bottom:12px;padding-bottom:10px;
  border-bottom:1px solid rgba(124,58,237,.15);
  display:flex;justify-content:space-between;align-items:center;
}
.card .hd .ico{color:#a855f7;margin-left:6px}

/* ===== Inputs ===== */
label{display:block;color:#9ca3af;font-size:12px;margin-bottom:6px}
input,select{
  width:100%;padding:10px 12px;
  background:#16161f;color:#e4e4e7;
  border:1px solid #2a2a3a;border-radius:8px;
  font:inherit;font-size:14px;margin-bottom:10px;
  transition:border .15s,box-shadow .15s;
}
input:focus,select:focus{
  outline:none;border-color:#7c3aed;
  box-shadow:0 0 0 3px rgba(124,58,237,.15);
}
input::placeholder{color:#52525b}

/* ===== Buttons ===== */
button{
  padding:10px 18px;background:linear-gradient(135deg,#7c3aed,#a855f7);
  color:#fff;border:none;border-radius:8px;
  font:inherit;font-size:14px;font-weight:600;
  cursor:pointer;min-height:42px;
  transition:transform .1s,box-shadow .15s;
  box-shadow:0 2px 12px rgba(124,58,237,.25);
}
button:hover:not(:disabled){
  transform:translateY(-1px);
  box-shadow:0 6px 20px rgba(124,58,237,.4);
}
button:active:not(:disabled){transform:translateY(0)}
button:disabled{background:#27272a;color:#52525b;cursor:not-allowed;box-shadow:none}
button.red{background:linear-gradient(135deg,#b91c1c,#dc2626);box-shadow:0 2px 12px rgba(220,38,38,.25)}
button.red:hover:not(:disabled){box-shadow:0 6px 20px rgba(220,38,38,.4)}
button.gh{background:#16161f;border:1px solid #2a2a3a;color:#d4d4d8;box-shadow:none}
button.gh:hover:not(:disabled){background:#1e1e28}

/* ===== Row ===== */
.r{display:flex;gap:8px;align-items:center;margin-bottom:8px}
.r input,.r select{margin:0;flex:1}
.r button{flex-shrink:0}

/* ===== Server/Channel list ===== */
.item{
  background:#16161f;padding:12px 14px;border-radius:8px;
  margin-bottom:6px;cursor:pointer;
  border:1px solid transparent;
  display:flex;justify-content:space-between;align-items:center;gap:10px;
  transition:border .15s,background .15s;
  min-height:52px;
}
.item:hover{border-color:rgba(124,58,237,.4);background:#1a1a24}
.item b{color:#fff;font-size:13px;font-weight:600;word-break:break-word}
.item small{color:#52525b;font-size:11px;font-family:monospace;direction:ltr;display:block;margin-top:2px}
.item .arrow{color:#52525b;font-size:16px}

/* ===== Menu ===== */
.menu-btn{
  width:100%;background:#16161f;color:#e4e4e7;
  border:1px solid #2a2a3a;border-radius:10px;
  padding:14px 16px;margin-bottom:8px;
  font:inherit;font-size:14px;font-weight:600;
  cursor:pointer;text-align:right;
  display:flex;justify-content:space-between;align-items:center;
  box-shadow:none;min-height:52px;
  transition:all .15s;
}
.menu-btn:hover{background:#1a1a24;border-color:#7c3aed;transform:translateX(-2px)}
.menu-btn .lbl{display:flex;align-items:center;gap:10px}
.menu-btn .ico{font-size:16px}
.menu-btn .arrow{color:#52525b;font-size:18px;transition:transform .15s}
.menu-btn:hover .arrow{color:#a855f7;transform:translateX(-4px)}
.menu-btn.danger{border-color:rgba(220,38,38,.3)}
.menu-btn.danger:hover{border-color:#dc2626;background:rgba(220,38,38,.08)}

/* ===== Progress ===== */
.p{height:4px;background:#16161f;border-radius:2px;overflow:hidden;margin:12px 0}
.p i{display:block;height:100%;background:linear-gradient(90deg,#7c3aed,#a855f7);width:0;transition:width .15s}
.st{
  display:grid;grid-template-columns:repeat(3,1fr);gap:8px;
  margin-bottom:10px;
}
.st div{
  background:#16161f;padding:10px;border-radius:8px;text-align:center;
  border:1px solid #262626;
}
.st b{display:block;font-size:18px;font-weight:700}
.st .a b{color:#4ade80}
.st .b b{color:#f87171}
.st .c b{color:#a855f7}
.st small{color:#6b7280;font-size:11px}

/* ===== Log ===== */
.lg{
  background:#000;border:1px solid #1a1a24;border-radius:8px;
  padding:10px;font:11px/1.5 'Courier New',monospace;
  max-height:220px;overflow-y:auto;
  direction:ltr;text-align:left;color:#71717a;
}
.lg div{margin-bottom:2px;word-break:break-all}
.lg .ok{color:#4ade80}
.lg .er{color:#f87171}
.lg .in{color:#a855f7}

/* ===== Status ===== */
.msg{font-size:12px;color:#71717a;margin-top:6px;text-align:center}
.msg.ok{color:#4ade80}
.msg.er{color:#f87171}

/* ===== Hidden ===== */
.h{display:none!important}

/* ===== Responsive ===== */
@media(min-width:700px){
  body{padding:32px}
  .w{max-width:760px}
  .brand{font-size:36px;letter-spacing:10px}
}

/* ===== Scrollbar ===== */
::-webkit-scrollbar{width:6px;height:6px}
::-webkit-scrollbar-track{background:#08080f}
::-webkit-scrollbar-thumb{background:#2a2a3a;border-radius:3px}
::-webkit-scrollbar-thumb:hover{background:#3a3a4a}
</style>
</head>
<body>
<div class="w">

<header>
  <div class="brand">NOX</div>
  <div class="tg">
    <a href="https://t.me/Grh_shr7" target="_blank">✈ t.me/Grh_shr7</a>
  </div>
</header>

<!-- ===== Screen: Token ===== -->
<div class="scr on" id="scr-token">
  <div class="card">
    <div class="hd"><span><span class="ico">🔑</span> التوكن</span></div>
    <label>Bot Token</label>
    <div class="r">
      <input type="password" id="tk" placeholder="MTIz..." autocomplete="off" autocapitalize="off" spellcheck="false">
      <button onclick="connect()" id="connectBtn">اتصال</button>
    </div>
    <div class="msg" id="tokenMsg"></div>
  </div>
</div>

<!-- ===== Screen: Servers ===== -->
<div class="scr" id="scr-servers">
  <div class="backrow">
    <div class="crumb" id="crumb-servers">اختر سيرفر</div>
    <button class="gh" onclick="refreshServers()" style="margin-right:auto;padding:8px 14px;font-size:12px">↻ تحديث</button>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🖥️</span> السيرفرات</span></div>
    <div id="serversList"></div>
  </div>
</div>

<!-- ===== Screen: Menu ===== -->
<div class="scr" id="scr-menu">
  <div class="backrow">
    <button class="backbtn" onclick="go('servers')">← رجوع</button>
    <div class="crumb" id="crumb-menu">القائمة</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">⚡</span> <span id="menuServerName"></span></span></div>
    <button class="menu-btn danger" onclick="go('action-delete')">
      <span class="lbl"><span class="ico">🗑️</span> حذف جميع الرومات والرتب</span>
      <span class="arrow">←</span>
    </button>
    <button class="menu-btn" onclick="go('action-create')">
      <span class="lbl"><span class="ico">➕</span> إنشاء رومات</span>
      <span class="arrow">←</span>
    </button>
    <button class="menu-btn" onclick="go('action-rename')">
      <span class="lbl"><span class="ico">✏️</span> إعادة تسمية الرومات</span>
      <span class="arrow">←</span>
    </button>
    <button class="menu-btn" onclick="go('action-broadcast')">
      <span class="lbl"><span class="ico">📢</span> إرسال نص لكل الرومات</span>
      <span class="arrow">←</span>
    </button>
  </div>
</div>

<!-- ===== Screen: Delete ===== -->
<div class="scr" id="scr-action-delete">
  <div class="backrow">
    <button class="backbtn" onclick="go('menu')">← رجوع</button>
    <div class="crumb">حذف الكل</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">🗑️</span> حذف جميع الرومات والرتب</span></div>
    <label>اكتب <b style="color:#f87171">1234</b> للتأكيد</label>
    <div class="r">
      <input type="text" id="delCode" placeholder="1234" maxlength="4" inputmode="numeric" autocomplete="off">
      <button class="red" onclick="runDelete()" id="delBtn">حذف</button>
    </div>
    <div class="msg" id="delMsg"></div>
  </div>
</div>

<!-- ===== Screen: Create ===== -->
<div class="scr" id="scr-action-create">
  <div class="backrow">
    <button class="backbtn" onclick="go('menu')">← رجوع</button>
    <div class="crumb">إنشاء رومات</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">➕</span> إنشاء رومات</span></div>
    <label>اسم القناة</label>
    <input type="text" id="creName" placeholder="اكتب الاسم" autocomplete="off">
    <label>الرسالة في كل روم</label>
    <input type="text" id="creMsg" placeholder="اكتب الرسالة" autocomplete="off">
    <label>العدد (1-300)</label>
    <div class="r">
      <input type="number" id="creCount" placeholder="5" min="1" max="300">
      <select id="creType">
        <option value="0">نص</option>
        <option value="2">صوت</option>
      </select>
    </div>
    <button onclick="runCreate()" id="creBtn" style="width:100%">إنشاء</button>
    <div class="msg" id="creResultMsg"></div>
  </div>
</div>

<!-- ===== Screen: Rename ===== -->
<div class="scr" id="scr-action-rename">
  <div class="backrow">
    <button class="backbtn" onclick="go('menu')">← رجوع</button>
    <div class="crumb">إعادة تسمية</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">✏️</span> إعادة تسمية الرومات</span></div>
    <label>الاسم الجديد</label>
    <div class="r">
      <input type="text" id="renName" placeholder="اكتب الاسم" autocomplete="off">
      <button onclick="runRename()" id="renBtn">تسمية</button>
    </div>
    <div class="msg" id="renMsg"></div>
  </div>
</div>

<!-- ===== Screen: Broadcast ===== -->
<div class="scr" id="scr-action-broadcast">
  <div class="backrow">
    <button class="backbtn" onclick="go('menu')">← رجوع</button>
    <div class="crumb">إرسال نص</div>
  </div>
  <div class="card">
    <div class="hd"><span><span class="ico">📢</span> إرسال نص لكل الرومات</span></div>
    <label>النص</label>
    <input type="text" id="broText" placeholder="اكتب النص" autocomplete="off">
    <label>عدد المرات لكل روم (1-10)</label>
    <div class="r">
      <input type="number" id="broTimes" placeholder="5" min="1" max="10">
      <button onclick="runBroadcast()" id="broBtn">إرسال</button>
    </div>
    <div class="msg" id="broMsg"></div>
  </div>
</div>

<!-- ===== Screen: Progress (shared) ===== -->
<div class="scr" id="scr-progress">
  <div class="backrow">
    <button class="backbtn" onclick="go('menu')">← رجوع</button>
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
    <div class="lg" id="logBox"></div>
  </div>
</div>

</div>

<script>
const API = "/api";
let TK = null;
let GUILDS = [];
let G = null;
let CHANS = null;
let STOP = false;

// ===== State =====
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

// ===== API =====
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
        await sleep(400);
        return api(method, path, body, retries - 1);
      }
      throw new Error(err.message || r.status);
    }
    return r.json();
  } catch (e) {
    if (retries > 0 && !e.message.includes("limit")) {
      await sleep(300);
      return api(method, path, body, retries - 1);
    }
    throw e;
  }
}

// ===== Connect =====
async function connect() {
  const t = document.getElementById("tk").value.trim();
  const msg = document.getElementById("tokenMsg");
  if (!t) { msg.textContent = "أدخل التوكن"; msg.className = "msg er"; return; }
  msg.textContent = "اتصال...";
  msg.className = "msg";
  document.getElementById("connectBtn").disabled = true;

  try {
    TK = t;
    const me = await api("GET", "/users/@me");
    msg.textContent = "✓ متصل: " + me.username;
    msg.className = "msg ok";
    await loadServers();
    go("servers");
  } catch (e) {
    TK = null;
    msg.textContent = "✗ " + e.message;
    msg.className = "msg er";
  } finally {
    document.getElementById("connectBtn").disabled = false;
  }
}

// ===== Servers =====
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
          <b>${esc(g.name)}${g.owner ? ' <span style="color:#a855f7;font-size:10px">★</span>' : ''}</b>
          <small>${esc(g.id)}</small>
        </div>
        <span class="arrow">←</span>
      </div>
    `).join("");
  } catch (e) {
    list.innerHTML = `<div class="msg er">${esc(e.message)}</div>`;
  }
}

async function refreshServers() {
  await loadServers();
}

async function pickServer(i) {
  G = GUILDS[i];
  CHANS = null;
  document.getElementById("menuServerName").textContent = G.name;
  go("menu");
}

// ===== Progress screen helper =====
function openProgress(title) {
  STOP = false;
  document.getElementById("progTitle").textContent = title;
  document.getElementById("crumb-progress").textContent = title;
  document.getElementById("logBox").innerHTML = "";
  document.getElementById("progBar").style.width = "0%";
  stats(0, 0, 0);
  go("progress");
}

function stopIfNeeded() {
  if (STOP) {
    log("⏹ أُوقف", "er");
    return true;
  }
  return false;
}

function stopRun() {
  STOP = true;
}

// ===== Refresh channels =====
async function fetchChannels() {
  return await api("GET", `/guilds/${G.id}/channels`);
}

// ===== DELETE ALL (channels + roles) =====
async function runDelete() {
  const code = document.getElementById("delCode").value.trim();
  const msg = document.getElementById("delMsg");
  if (code !== "1234") {
    msg.textContent = "اكتب 1234 للتأكيد";
    msg.className = "msg er";
    return;
  }
  msg.textContent = "";
  openProgress("حذف الكل");

  try {
    log(`جلب الرومات والرتب...`, "in");
    const [chans, roles] = await Promise.all([
      api("GET", `/guilds/${G.id}/channels`).catch(() => []),
      api("GET", `/guilds/${G.id}/roles`).catch(() => [])
    ]);
    const delRoles = (roles || []).filter(r => r.name !== "@everyone" && !r.managed);
    const total = chans.length + delRoles.length;

    if (total === 0) { log("لا شيء للحذف", "er"); return; }
    log(`رومات: ${chans.length}  |  رتب: ${delRoles.length}`, "in");

    let ok = 0, fail = 0, done = 0;
    const BATCH = 5;
    const items = [
      ...chans.map(c => ({ kind: "ch", id: c.id, name: c.name })),
      ...delRoles.map(r => ({ kind: "role", id: r.id, name: r.name }))
    ];

    for (let i = 0; i < items.length; i += BATCH) {
      if (stopIfNeeded()) return;
      const batch = items.slice(i, i + BATCH);
      const results = await Promise.all(batch.map(async (it) => {
        try {
          if (it.kind === "ch") await api("DELETE", `/channels/${it.id}`);
          else await api("DELETE", `/guilds/${G.id}/roles/${it.id}`);
          return { ok: true, it };
        } catch (e) {
          return { ok: false, it, err: e.message };
        }
      }));
      for (const r of results) {
        done++;
        if (r.ok) { ok++; log(`[-] ${r.it.name}`, "ok"); }
        else { fail++; log(`[!] ${r.it.name}: ${r.err}`, "er"); }
      }
      stats(ok, fail, total - done);
      prog(Math.round(done / total * 100));
      await sleep(180);
    }
    log(`✓ اكتمل: ${ok} نجح، ${fail} فشل`, "ok");
  } catch (e) {
    log(`✗ ${e.message}`, "er");
  }
}

// ===== CREATE =====
async function runCreate() {
  const name = document.getElementById("creName").value.trim();
  const msgText = document.getElementById("creMsg").value.trim();
  const count = parseInt(document.getElementById("creCount").value);
  const type = parseInt(document.getElementById("creType").value);

  if (!name) { document.getElementById("creResultMsg").textContent = "اسم القناة مطلوب"; document.getElementById("creResultMsg").className = "msg er"; return; }
  if (!msgText) { document.getElementById("creResultMsg").textContent = "الرسالة مطلوبة"; document.getElementById("creResultMsg").className = "msg er"; return; }
  if (!count || count < 1 || count > 300) { document.getElementById("creResultMsg").textContent = "العدد 1-300"; document.getElementById("creResultMsg").className = "msg er"; return; }
  document.getElementById("creResultMsg").textContent = "";

  openProgress("إنشاء رومات");
  log(`إنشاء ${count} روم — ${name}-N`, "in");

  let ok = 0, fail = 0, done = 0;
  const BATCH = 5;

  for (let i = 0; i < count; i += BATCH) {
    if (stopIfNeeded()) return;
    const ids = [];
    for (let j = i; j < Math.min(i + BATCH, count); j++) ids.push(j + 1);

    const results = await Promise.all(ids.map(async (num) => {
      const cname = `${name}-${num}`;
      try {
        const ch = await api("POST", `/guilds/${G.id}/channels`, { name: cname, type });
        return { ok: true, num, cname, ch };
      } catch (e) {
        return { ok: false, num, cname, err: e.message };
      }
    }));

    for (const r of results) {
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
    await sleep(180);
  }
  log(`✓ اكتمل: ${ok} نجح، ${fail} فشل`, "ok");
}

// ===== RENAME =====
async function runRename() {
  const name = document.getElementById("renName").value.trim();
  if (!name) { document.getElementById("renMsg").textContent = "الاسم مطلوب"; document.getElementById("renMsg").className = "msg er"; return; }
  document.getElementById("renMsg").textContent = "";

  openProgress("إعادة تسمية");
  try {
    const chans = await fetchChannels();
    if (!chans.length) { log("لا رومات", "er"); return; }
    log(`تسمية ${chans.length} روم إلى ${name}-N`, "in");

    let ok = 0, fail = 0, done = 0;
    const total = chans.length;
    const BATCH = 5;

    for (let i = 0; i < chans.length; i += BATCH) {
      if (stopIfNeeded()) return;
      const batch = chans.slice(i, i + BATCH);
      const results = await Promise.all(batch.map(async (c, k) => {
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
        done++;
        if (r.ok) { ok++; log(`[~] ${r.c.name} → ${r.newName}`, "ok"); }
        else { fail++; log(`[!] ${r.c.name}: ${r.err}`, "er"); }
      }
      stats(ok, fail, total - done);
      prog(Math.round(done / total * 100));
      await sleep(180);
    }
    log(`✓ اكتمل: ${ok} نجح، ${fail} فشل`, "ok");
  } catch (e) {
    log(`✗ ${e.message}`, "er");
  }
}

// ===== BROADCAST =====
async function runBroadcast() {
  const text = document.getElementById("broText").value.trim();
  const times = parseInt(document.getElementById("broTimes").value) || 5;
  if (!text) { document.getElementById("broMsg").textContent = "النص مطلوب"; document.getElementById("broMsg").className = "msg er"; return; }
  if (times < 1 || times > 10) { document.getElementById("broMsg").textContent = "1-10"; document.getElementById("broMsg").className = "msg er"; return; }
  document.getElementById("broMsg").textContent = "";

  openProgress("إرسال نص");
  try {
    const chans = await fetchChannels();
    const textChans = chans.filter(c => c.type === 0);
    if (!textChans.length) { log("لا رومات نصية", "er"); return; }
    const total = textChans.length * times;
    log(`بث ${times}x إلى ${textChans.length} روم = ${total} رسالة`, "in");

    let ok = 0, fail = 0, done = 0;
    const BATCH = 5;

    for (let i = 0; i < textChans.length; i += BATCH) {
      if (stopIfNeeded()) return;
      const batch = textChans.slice(i, i + BATCH);
      for (const c of batch) {
        for (let n = 0; n < times; n++) {
          if (stopIfNeeded()) return;
          try {
            await api("POST", `/channels/${c.id}/messages`, { content: text });
            ok++; done++;
          } catch (e) {
            fail++; done++;
          }
          stats(ok, fail, total - done);
          prog(Math.round(done / total * 100));
          await sleep(200);
        }
        log(`[✓] ${c.name}`, "ok");
      }
      await sleep(120);
    }
    log(`✓ اكتمل: ${ok} إرسال، ${fail} فشل`, "ok");
  } catch (e) {
    log(`✗ ${e.message}`, "er");
  }
}

// ===== Escaper =====
function esc(s) {
  if (s == null) return "";
  return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

// ===== Events =====
document.getElementById("tk").addEventListener("keypress", e => { if (e.key === "Enter") connect(); });
document.getElementById("delCode").addEventListener("keypress", e => { if (e.key === "Enter") runDelete(); });
document.getElementById("renName").addEventListener("keypress", e => { if (e.key === "Enter") runRename(); });
</script>
</body>
</html>"""


@app.route("/")
def index():
    return Response(HTML, content_type="text/html; charset=utf-8")


application = app
