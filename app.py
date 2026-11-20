import os
from flask import Flask, request, jsonify, render_template_string
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "/tmp/itkoders_uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ITKODERS AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#080d18;color:#eef4ff;font:16px system-ui}
main{max-width:850px;margin:0 auto;padding:28px 16px}.brand{display:flex;gap:12px;align-items:center}
.logo{width:44px;height:44px;border-radius:14px;background:linear-gradient(135deg,#16c7d9,#645bff);display:grid;place-items:center;font-weight:900}
h1{font-size:24px;margin:0}.muted{color:#94a3b8}.panel{margin-top:22px;padding:20px;border:1px solid #263449;border-radius:20px;background:#111a2b}
#chat{height:330px;overflow:auto;display:flex;flex-direction:column;gap:12px}.msg{padding:12px 14px;border-radius:14px;max-width:90%;white-space:pre-wrap}.bot{background:#1d2b43;align-self:flex-start}.user{background:#174e69;align-self:flex-end}
form{display:flex;gap:9px;margin-top:12px}input,button{font:inherit;border-radius:12px;border:1px solid #34445c;padding:12px;background:#0c1525;color:#fff}#prompt{flex:1;min-width:0}button{background:#176b89;border:0;font-weight:700;cursor:pointer}.tools{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}.tools label{padding:10px 13px;border:1px solid #34445c;border-radius:12px;cursor:pointer}.tools input{max-width:100%}#status{margin-top:12px;color:#8dd8e8;font-size:14px}
</style></head><body><main><div class="brand"><div class="logo">AI</div><div><h1>ITKODERS AI</h1><div class="muted">O‘zbekcha sun’iy intellekt loyihasi · 1-versiya</div></div></div>
<section class="panel"><div id="chat"><div class="msg bot">Assalomu alaykum! Men ITKODERS AI loyihasining ilk sinov versiyasiman. Hozircha matnli suhbat va fayl qabul qilish ishlaydi.</div></div>
<form id="chatform"><input id="prompt" placeholder="Xabaringizni yozing..." autocomplete="off"><button>Yuborish</button></form>
<div class="tools"><label>🖼️ Rasm tanlash <input id="image" type="file" accept="image/*" hidden></label><label>🎬 Video tanlash <input id="video" type="file" accept="video/*" hidden></label></div><div id="status"></div>
</section><p class="muted">Eslatma: rasm/video faylini qabul qilish mavjud. Mazmunini AI orqali tahlil qilish keyingi bosqichda ko‘p modalli model ulangandan so‘ng yoqiladi.</p>
</main><script>
const chat=document.querySelector('#chat'),status=document.querySelector('#status');
function add(text,who){let d=document.createElement('div');d.className='msg '+who;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight}
document.querySelector('#chatform').addEventListener('submit',async e=>{e.preventDefault();let v=document.querySelector('#prompt').value.trim();if(!v)return;add(v,'user');document.querySelector('#prompt').value='';try{let r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:v})});let j=await r.json();add(j.reply||j.error,'bot')}catch(_){add('Server bilan aloqa uzildi.','bot')}});
async function upload(file){if(!file)return;status.textContent='Fayl yuklanmoqda...';let f=new FormData();f.append('file',file);try{let r=await fetch('/api/upload',{method:'POST',body:f});let j=await r.json();status.textContent=j.message||j.error}catch(_){status.textContent='Yuklashda xatolik yuz berdi.'}}
document.querySelector('#image').onchange=e=>upload(e.target.files[0]);document.querySelector('#video').onchange=e=>upload(e.target.files[0]);
</script></body></html>"""

@app.get("/")
def home():
    return render_template_string(PAGE)

@app.get("/health")
def health():
    return jsonify(status="ok", app="ITKODERS AI", version="0.1.0")

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify(error="Xabar bo‘sh."), 400
    reply = ("Savolingizni qabul qildim. Hozirgi sinov versiyasida javoblar oddiy mahalliy qoidalar asosida beriladi. "
             "Haqiqiy mustaqil AI javoblari uchun keyingi bosqichda ochiq modelni serverga joylash yoki ruxsat etilgan model xizmatini ulash kerak.")
    low = message.lower()
    if any(x in low for x in ["salom", "assalomu"]):
        reply = "Va alaykum assalom! ITKODERS AI sinov versiyasiga xush kelibsiz."
    elif "isming" in low:
        reply = "Mening nomim ITKODERS AI."
    return jsonify(reply=reply)

@app.post("/api/upload")
def upload():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify(error="Fayl tanlanmagan."), 400
    name = secure_filename(f.filename)
    ext = os.path.splitext(name)[1].lower()
    allowed = {".png",".jpg",".jpeg",".webp",".gif",".mp4",".mov",".webm",".m4v"}
    if ext not in allowed:
        return jsonify(error="Faqat rasm yoki video fayl yuboring."), 415
    path = os.path.join(UPLOAD_DIR, name)
    # Avoid overwriting an earlier upload with the same name.
    stem, suffix = os.path.splitext(name)
    i = 1
    while os.path.exists(path):
        path = os.path.join(UPLOAD_DIR, f"{stem}_{i}{suffix}")
        i += 1
    f.save(path)
    kind = "Rasm" if ext in {".png",".jpg",".jpeg",".webp",".gif"} else "Video"
    return jsonify(message=f"{kind} qabul qilindi ({os.path.getsize(path)} bayt). Hozircha fayl saqlandi, mazmuniy AI tahlili hali ulanmagan.")

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Fayl hajmi 25 MB dan oshmasligi kerak."), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
