#!/usr/bin/env python3
"""NOX — Discord tool. Vercel-ready. HTML مدمج."""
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
    return jsonify({"ok": True, "tg": NOX_TG, "version": "2.0"})


@app.route("/api/<path:path>", methods=ALLOWED)
def proxy(path):
    if request.method == "OPTIONS":
        return "", 204

    url = f"{DISCORD}/{path}"
    auth = request.headers.get("Authorization", "")
    ct = (request.content_type or "").lower()
    t0 = time.time()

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
                time.sleep(0.2)
            except requests.RequestException as e:
                if attempt == 1:
                    return jsonify({"error": str(e)[:100]}), 502
                time.sleep(0.2)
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


# ==================== HTML مدمج ====================
HTML = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NOX</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0a0a0a;color:#ddd;font:14px/1.5 system-ui,Tahoma,sans-serif;padding:16px;min-height:100vh}
.w{max-width:640px;margin:0 auto}
h1{color:#fff;font-size:22px;text-align:center;letter-spacing:2px;margin-bottom:4px}
.tg{text-align:center;font-size:11px;margin-bottom:20px}
.tg a{color:#a855f7;text-decoration:none}
.box{background:#141414;border:1px solid #262626;border-radius:6px;padding:14px;margin-bottom:12px}
.t{color:#fff;font-size:13px;font-weight:700;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #262626}
input,select{width:100%;padding:9px 11px;background:#1c1c1c;color:#ddd;border:1px solid #2e2e2e;border-radius:4px;font:inherit;font-size:13px;margin-bottom:8px}
input:focus,select:focus{outline:none;border-color:#7c3aed}
button{padding:9px 16px;background:#7c3aed;color:#fff;border:none;border-radius:4px;font:inherit;font-size:13px;font-weight:600;cursor:pointer;min-height:38px}
button:hover{background:#8b5cf6}
button:disabled{background:#333;color:#666;cursor:not-allowed}
button.red{background:#b91c1c}
button.red:hover{background:#dc2626}
.r{display:flex;gap:6px;align-items:center;margin-bottom:8px}
.r input{margin:0;flex:1}
.r button{flex-shrink:0}
.srv{background:#1c1c1c;padding:10px 12px;border-radius:4px;margin-bottom:6px;cursor:pointer;border:1px solid transparent;font-size:13px}
.srv:hover{border-color:#2e2e2e}
.srv.on{border-color:#7c3aed}
.srv b{color:#fff}
.srv small{color:#666;font-size:11px;font-family:monospace;direction:ltr;display:block;margin-top:2px}
.p{height:3px;background:#1c1c1c;border-radius:2px;overflow:hidden;margin:8px 0}
.p i{display:block;height:100%;background:#7c3aed;width:0;transition:width .1s}
.st{display:flex;justify-content:space-around;font-size:11px;padding:6px;background:#0a0a0a;border-radius:4px;margin-bottom:8px}
.st b{display:block;font-size:15px;text-align:center}
.st .a b{color:#4ade80}
.st .b b{color:#f87171}
.st .c b{color:#a855f7}
.lg{background:#000;border:1px solid #1c1c1c;border-radius:4px;padding:8px;font:11px/1.4 'Courier New',monospace;max-height:160px;overflow-y:auto;direction:ltr;text-align:left;color:#888}
.lg div{margin-bottom:2px}
.lg .ok{color:#4ade80}
.lg .er{color:#f87171}
.h{display:none}
.hint{color:#666;font-size:11px;margin-bottom:10px}
.hint code{background:#1c1c1c;padding:1px 4px;border-radius:3px;color:#a855f7}
.msg{font-size:12px;color:#888;margin-top:6px}
@media(min-width:700px){body{padding:24px}.w{max-width:820px}}
</style>
</head>
<body>
<div class="w">

<h1>NOX</h1>
<div class="tg"><a href="https://t.me/Grh_shr7" target="_blank">t.me/Grh_shr7</a></div>

<div class="box" id="b1">
  <div class="t">التوكن</div>
  <div class="r">
    <input type="password" id="tk" placeholder="Bot Token" autocomplete="off">
    <button onclick="conn()" id="cb">اتصال</button>
  </div>
  <div class="msg" id="ms"></div>
</div>

<div class="box h" id="b2">
  <div class="t">السيرفرات</div>
  <div id="sl"></div>
</div>

<div class="box h" id="b3">
  <div class="t">الرومات</div>
  <div id="cl" class="msg">-</div>
</div>

<div class="h" id="b4">

  <div class="box">
    <div class="t">حذف الرومات</div>
    <div class="r">
      <input type="text" id="cc" placeholder="اكتب 123" maxlength="3" inputmode="numeric">
      <button class="red" onclick="del()" id="db">حذف</button>
    </div>
    <div class="hint">لا رجعة — تأكيد بـ <code>123</code></div>
  </div>

  <div class="box">
    <div class="t">إنشاء رومات</div>
    <div class="r">
      <input type="text" id="cn" placeholder="اسم القناة" value="nox">
      <input type="text" id="cm" placeholder="الرسالة" value="by nox">
    </div>
    <div class="r">
      <input type="number" id="cq" placeholder="العدد" value="5" min="1" max="300" style="max-width:100px">
      <select id="ct" style="max-width:110px">
        <option value="0">نص</option>
        <option value="2">صوت</option>
      </select>
      <button onclick="cre()" id="crb">إنشاء</button>
    </div>
  </div>

  <div class="box">
    <div class="t">إعادة تسمية</div>
    <div class="r">
      <input type="text" id="rn" placeholder="الاسم الجديد" value="nox">
      <button onclick="ren()" id="rnb">تسمية</button>
    </div>
  </div>

  <div class="box">
    <div class="t">التقدم</div>
    <div class="p"><i id="pb"></i></div>
    <div class="st">
      <div class="a">نجح<b id="s1">0</b></div>
      <div class="b">فشل<b id="s2">0</b></div>
      <div class="c">متبقي<b id="s3">0</b></div>
    </div>
    <div class="lg" id="lg"></div>
  </div>

</div>

</div>

<script>
let TK=null, GS=[], G=null;
const A="/api";

function L(m,t){let l=document.getElementById("lg");let d=document.createElement("div");d.className=t||"";d.textContent=m;l.appendChild(d);l.scrollTop=l.scrollHeight}
function S(a,b,c){document.getElementById("s1").textContent=a;document.getElementById("s2").textContent=b;document.getElementById("s3").textContent=c}
function P(p){document.getElementById("pb").style.width=p+"%"}
function Z(ms){return new Promise(r=>setTimeout(r,ms))}

async function R(m,p,b){
  let o={method:m,headers:{Authorization:"Bot "+TK,"Content-Type":"application/json"}};
  if(b)o.body=JSON.stringify(b);
  let r=await fetch(A+p,o);
  if(r.status===429){let w=parseInt(r.headers.get("Retry-After")||"2");await Z(w*1000);return R(m,p,b)}
  if(!r.ok){let e=await r.json().catch(()=>({}));throw new Error(e.message||r.status)}
  return r.status===204?{}:r.json()
}

async function conn(){
  let t=document.getElementById("tk").value.trim();
  if(!t){document.getElementById("ms").textContent="أدخل التوكن";return}
  document.getElementById("ms").textContent="اتصال...";
  try{
    TK=t;
    let me=await R("GET","/users/@me");
    document.getElementById("ms").textContent="✓ "+me.username;
    document.getElementById("ms").style.color="#4ade80";
    GS=await R("GET","/users/@me/guilds");
    document.getElementById("sl").innerHTML=GS.map((g,i)=>
      `<div class="srv" onclick="sg(${i})"><b>${g.name}</b><small>${g.id}</small></div>`
    ).join("")||"لا سيرفرات";
    document.getElementById("b1").classList.add("h");
    document.getElementById("b2").classList.remove("h");
  }catch(e){
    TK=null;
    document.getElementById("ms").textContent="✗ "+e.message;
    document.getElementById("ms").style.color="#f87171";
  }
}

async function sg(i){
  G=GS[i];
  document.querySelectorAll(".srv").forEach(e=>e.classList.remove("on"));
  document.querySelectorAll(".srv")[i].classList.add("on");
  document.getElementById("b3").classList.remove("h");
  document.getElementById("b4").classList.remove("h");
  await lc();
}

async function lc(){
  try{
    let c=await R("GET",`/guilds/${G.id}/channels`);
    document.getElementById("cl").innerHTML=`<b style="color:#fff">${c.length} روم</b> · `+c.map(x=>x.name).slice(0,15).join(", ");
  }catch(e){document.getElementById("cl").textContent=e.message}
}

async function del(){
  if(document.getElementById("cc").value!=="123"){L("اكتب 123","er");return}
  let c=await R("GET",`/guilds/${G.id}/channels`);
  if(!c.length){L("لا رومات","er");return}
  L(`حذف ${c.length} روم...`);
  let ok=0,f=0;
  for(let i=0;i<c.length;i++){
    try{await R("DELETE",`/channels/${c[i].id}`);ok++;L(`[-] ${c[i].name}`,"ok")}
    catch(e){f++;L(`[!] ${c[i].name}`,"er")}
    S(ok,f,c.length-i-1);P(Math.round((i+1)/c.length*100));
    await Z(250)
  }
  L(`تم: ${ok}/${c.length}`,"ok");P(0);
  await lc();
}

async function cre(){
  let n=parseInt(document.getElementById("cq").value);
  let nm=document.getElementById("cn").value.trim()||"nox";
  let m=document.getElementById("cm").value.trim()||"by nox";
  let t=parseInt(document.getElementById("ct").value);
  if(!n||n<1||n>300){L("عدد خاطئ","er");return}
  L(`إنشاء ${n} روم...`);
  let ok=0,f=0;
  for(let i=1;i<=n;i++){
    let name=`${nm}-${i}`;
    try{
      let c=await R("POST",`/guilds/${G.id}/channels`,{name,type:t});
      ok++;L(`[+] ${name}`,"ok");
      if(t===0&&c.id){try{await R("POST",`/channels/${c.id}/messages`,{content:m})}catch(_){}}
    }catch(e){f++;L(`[!] ${name}`,"er")}
    S(ok,f,n-i);P(Math.round(i/n*100));
    await Z(250)
  }
  L(`تم: ${ok}/${n}`,"ok");P(0);
  await lc();
}

async function ren(){
  let nm=document.getElementById("rn").value.trim()||"nox";
  let c=await R("GET",`/guilds/${G.id}/channels`);
  if(!c.length){L("لا رومات","er");return}
  L(`تسمية ${c.length} روم...`);
  let ok=0,f=0;
  for(let i=0;i<c.length;i++){
    let nn=`${nm}-${i+1}`;
    try{await R("PATCH",`/channels/${c[i].id}`,{name:nn});ok++;L(`[~] ${nn}`,"ok")}
    catch(e){f++;L(`[!] ${c[i].name}`,"er")}
    S(ok,f,c.length-i-1);P(Math.round((i+1)/c.length*100));
    await Z(250)
  }
  L(`تم: ${ok}/${c.length}`,"ok");P(0);
  await lc();
}

document.getElementById("tk").addEventListener("keypress",e=>{if(e.key==="Enter")conn()});
document.getElementById("cc").addEventListener("keypress",e=>{if(e.key==="Enter")del()});
</script>
</body>
</html>"""


@app.route("/")
def index():
    return Response(HTML, content_type="text/html; charset=utf-8")


# Vercel exports
application = app
