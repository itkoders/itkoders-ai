import io
import os
from flask import Flask, request, jsonify, render_template_string, send_file
from PIL import Image, ImageOps, ImageStat
from pypdf import PdfReader
from docx import Document

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 25 * 1024 * 1024

# Start the API-free Telegram bot when TELEGRAM_BOT_TOKEN is configured.
from bot import start_bot, answer as local_answer
start_bot()

PAGE = """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ITKODERS AI</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#080d18;color:#eef4ff;font:16px system-ui}
main{max-width:850px;margin:0 auto;padding:24px 16px}.brand{display:flex;gap:12px;align-items:center}
.logo{width:44px;height:44px;border-radius:14px;background:linear-gradient(135deg,#16c7d9,#645bff);display:grid;place-items:center;font-weight:900}
h1{font-size:24px;margin:0}.muted{color:#94a3b8}.panel{margin-top:20px;padding:18px;border:1px solid #263449;border-radius:20px;background:#111a2b}
#chat{height:220px;overflow:auto;display:flex;flex-direction:column;gap:12px}.msg{padding:12px 14px;border-radius:14px;max-width:90%;white-space:pre-wrap}.bot{background:#1d2b43;align-self:flex-start}.user{background:#174e69;align-self:flex-end}
form{display:flex;gap:9px;margin-top:12px}input,button,select,textarea{font:inherit;border-radius:12px;border:1px solid #34445c;padding:12px;background:#0c1525;color:#fff}#prompt{flex:1;min-width:0}button{background:#176b89;border:0;font-weight:700;cursor:pointer;min-height:44px}.tools{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}.tools label,.filelabel{padding:10px 13px;border:1px solid #34445c;border-radius:12px;cursor:pointer;display:inline-block}.tools input{max-width:100%}#status{margin-top:12px;color:#8dd8e8;font-size:14px}
.reader{margin-top:20px}.reader h2{font-size:19px;margin:0 0 8px}.reader p{color:#94a3b8;margin:0 0 14px}.reader textarea{width:100%;min-height:230px;resize:vertical;line-height:1.6}.controls{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}.controls button{flex:1}.controls select{min-width:150px}.tag{font-size:12px;color:#8dd8e8;margin-top:8px}
</style></head><body><main><div class="brand"><div class="logo">AI</div><div><h1>ITKODERS AI</h1><div class="muted">O‘zbekcha sun’iy intellekt loyihasi</div></div></div>
<section class="panel"><div id="chat"><div class="msg bot">Assalomu alaykum! PDF faylingizdagi matnni ajratib, shu sahifaning o‘zida ovoz chiqarib o‘qib berishim mumkin.</div></div>
<form id="chatform"><input id="prompt" aria-label="Xabar" placeholder="Xabaringizni yozing..." autocomplete="off"><button>Yuborish</button></form>
<div class="tools"><label>🖼️ Rasm tanlash <input id="image" type="file" accept="image/*" hidden></label><label>🎬 Video tanlash <input id="video" type="file" accept="video/*" hidden></label></div><div id="status" role="status"></div><div id="imagebox" hidden style="margin-top:12px"><img id="preview" alt="Yuklangan rasm" style="max-width:100%;max-height:280px;border-radius:14px;display:block"><div id="imageinfo" class="tag"></div><div class="controls"><select id="imageop" aria-label="Rasm amali"><option value="grayscale">Oq-qora qilish</option><option value="rotate">90° aylantirish</option><option value="thumbnail">Hajmini kichraytirish</option></select><button id="imageprocess">Rasmni qayta ishlash</button><a id="imagedownload" hidden style="color:#8dd8e8;align-self:center" download="itkoders-rasm.png">Natijani saqlash</a></div></div>
</section>
<section class="panel"><h2 style="margin-top:0">🎨 ITKODERS AI — Rasm yaratish</h2><p class="muted">Matnli tavsifdan SVG illyustratsiya yaratadi. Bu hozircha kod asosidagi sodda generator, katta AI rasm modeli emas.</p><form id="generateform"><input id="imageprompt" placeholder="Masalan: tog‘lar, quyosh botishi, ko‘l..." maxlength="240" required><button>Yaratish</button></form><div id="generatedbox" hidden style="margin-top:14px"><img id="generatedimg" alt="Yaratilgan illyustratsiya" style="width:100%;max-height:360px;object-fit:contain;background:#0b1321;border-radius:14px"><div class="controls"><a id="generateddownload" download="itkoders-ai-rasm.svg" style="color:#8dd8e8">SVG rasmni saqlash</a></div></div><div id="generatestatus" class="tag" role="status"></div></section>
<section class="panel reader"><h2>📖 PDF va Word Reader — ovozli o‘qish</h2><p>PDF yoki Word DOCX yuklang, matnini ajrating va ilovaning o‘zida tinglang.</p>
<label class="filelabel" for="pdf">📄 PDF / Word DOCX tanlash</label><input id="pdf" type="file" accept="application/pdf,.pdf,.docx" hidden>
<div id="pdfname" class="tag">PDF tanlanmagan</div><div class="controls"><button id="extract">Matnni ajratish</button><button id="speak">▶ O‘qish</button><button id="pause">⏸ Pauza</button><button id="resume">Davom etish</button><button id="stop">⏹ To‘xtatish</button></div>
<div class="controls"><label for="rate">O‘qish tezligi</label><select id="rate"><option value="0.8">Sekin</option><option value="1" selected>Oddiy</option><option value="1.2">Tezroq</option><option value="1.5">Tez</option></select><label for="voice">Ovoz</label><select id="voice"><option value="">Avtomatik (o‘zbekcha)</option></select></div>
<textarea id="pdftext" aria-label="PDF matni" placeholder="Ajratilgan PDF matni shu yerda ko‘rinadi..."></textarea><div id="pdfstatus" class="tag" role="status"></div>
</section><p class="muted">Eslatma: matnli PDF fayllar qo‘llab-quvvatlanadi. Skaner qilingan PDF rasmlaridan matn olish uchun OCR keyingi bosqichda qo‘shiladi. Ovoz qurilmangiz va brauzeringizdagi mavjud nutq ovozlariga bog‘liq.</p>
</main><script>
const chat=document.querySelector('#chat'),status=document.querySelector('#status');
function add(text,who){let d=document.createElement('div');d.className='msg '+who;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight}
document.querySelector('#chatform').addEventListener('submit',async e=>{e.preventDefault();let v=document.querySelector('#prompt').value.trim();if(!v)return;add(v,'user');document.querySelector('#prompt').value='';try{let r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:v,conversation_id:(localStorage.getItem('uzum_chat_id')||(localStorage.setItem('uzum_chat_id',((window.crypto&&crypto.randomUUID)?crypto.randomUUID():String(Date.now())+Math.random())),localStorage.getItem('uzum_chat_id')))})});let j=await r.json();add(j.reply||j.error,'bot')}catch(_){add('Server bilan aloqa uzildi.','bot')}});
async function upload(file){if(!file)return;status.textContent='Video yuklanmoqda...';let f=new FormData();f.append('file',file);try{let r=await fetch('/api/upload',{method:'POST',body:f});let j=await r.json();status.textContent=j.message||j.error}catch(_){status.textContent='Yuklashda xatolik yuz berdi.'}}
const imageInput=document.querySelector('#image'),imageBox=document.querySelector('#imagebox'),preview=document.querySelector('#preview'),imageInfo=document.querySelector('#imageinfo'),imageDownload=document.querySelector('#imagedownload');
let selectedImage=null,processedUrl=null;
imageInput.onchange=async e=>{selectedImage=e.target.files[0];if(!selectedImage)return;if(processedUrl)URL.revokeObjectURL(processedUrl);imageDownload.hidden=true;preview.src=URL.createObjectURL(selectedImage);imageBox.hidden=false;status.textContent='Rasm tahlil qilinmoqda...';const fd=new FormData();fd.append('file',selectedImage);try{const r=await fetch('/api/image/analyze',{method:'POST',body:fd});const j=await r.json();if(!r.ok)throw new Error(j.error||'Rasmni tahlil qilib bo‘lmadi');imageInfo.textContent='Format: '+j.format+' · O‘lcham: '+j.width+'×'+j.height+' · Rang turi: '+j.mode+' · O‘rtacha RGB: '+j.average_color.join(', ');status.textContent='Rasm qabul qilindi va texnik tahlil qilindi.'}catch(err){status.textContent=err.message}};
document.querySelector('#imageprocess').onclick=async()=>{if(!selectedImage){status.textContent='Avval rasm tanlang.';return}const fd=new FormData();fd.append('file',selectedImage);fd.append('operation',document.querySelector('#imageop').value);status.textContent='Rasm qayta ishlanmoqda...';try{const r=await fetch('/api/image/process',{method:'POST',body:fd});if(!r.ok){const j=await r.json();throw new Error(j.error||'Qayta ishlashda xatolik')}const blob=await r.blob();if(processedUrl)URL.revokeObjectURL(processedUrl);processedUrl=URL.createObjectURL(blob);preview.src=processedUrl;imageDownload.href=processedUrl;imageDownload.hidden=false;status.textContent='Tayyor! Natijani saqlash havolasidan foydalaning.'}catch(err){status.textContent=err.message}};
document.querySelector('#video').onchange=e=>upload(e.target.files[0]);
document.querySelector('#generateform').addEventListener('submit',async e=>{e.preventDefault();const prompt=document.querySelector('#imageprompt').value.trim();if(!prompt)return;const out=document.querySelector('#generatestatus');out.textContent='Rasm yaratilmoqda...';try{const r=await fetch('/api/image/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({prompt})});const j=await r.json();if(!r.ok)throw new Error(j.error||'Rasm yaratilmadi');const blob=new Blob([j.svg],{type:'image/svg+xml'});const url=URL.createObjectURL(blob);document.querySelector('#generatedimg').src=url;document.querySelector('#generateddownload').href=url;document.querySelector('#generatedbox').hidden=false;out.textContent='Illyustratsiya tayyor. Generator turi: '+j.generator}catch(err){out.textContent=err.message}});
const pdfInput=document.querySelector('#pdf'),pdfText=document.querySelector('#pdftext'),pdfStatus=document.querySelector('#pdfstatus');
pdfInput.onchange=()=>{document.querySelector('#pdfname').textContent=pdfInput.files[0]?.name||'PDF tanlanmagan';pdfStatus.textContent=''};
document.querySelector('#extract').onclick=async()=>{const file=pdfInput.files[0];if(!file){pdfStatus.textContent='Avval PDF yoki DOCX faylni tanlang.';return}pdfStatus.textContent='PDF matni ajratilmoqda...';const data=new FormData();data.append('file',file);try{const r=await fetch('/api/pdf/extract',{method:'POST',body:data});const j=await r.json();if(!r.ok)throw new Error(j.error||'PDFni o‘qib bo‘lmadi');pdfText.value=j.text;pdfStatus.textContent=j.pages+' sahifa tekshirildi. '+j.characters+' ta belgi ajratildi.'+(j.text?'':' Matn topilmadi — fayl skanerlangan bo‘lishi mumkin.')}catch(e){pdfStatus.textContent=e.message}};
function loadVoices(){const select=document.querySelector('#voice');const old=select.value;select.innerHTML='<option value="">Avtomatik (o‘zbekcha)</option>';if(!('speechSynthesis'in window))return; speechSynthesis.getVoices().forEach((v,i)=>{const o=document.createElement('option');o.value=String(i);o.textContent=v.name+' ('+v.lang+')';select.appendChild(o)});select.value=old}
if('speechSynthesis'in window){loadVoices();speechSynthesis.onvoiceschanged=loadVoices}
document.querySelector('#speak').onclick=()=>{const text=pdfText.value.trim();if(!text){pdfStatus.textContent='Avval PDF matnini ajrating.';return}if(!('speechSynthesis'in window)){pdfStatus.textContent='Bu brauzer ovozli o‘qishni qo‘llamaydi.';return}speechSynthesis.cancel();const chunks=[];let rest=text;while(rest.length){let cut=Math.min(2500,rest.length);if(cut<rest.length){const space=rest.lastIndexOf(' ',cut);if(space>1200)cut=space}chunks.push(rest.slice(0,cut));rest=rest.slice(cut).trimStart()}let n=0;const idx=document.querySelector('#voice').value;const voices=speechSynthesis.getVoices();function nextChunk(){if(n>=chunks.length){pdfStatus.textContent='Kitobni o‘qish tugadi.';return}const u=new SpeechSynthesisUtterance(chunks[n++]);u.lang='uz-UZ';u.rate=Number(document.querySelector('#rate').value);if(idx!==''&&voices[Number(idx)])u.voice=voices[Number(idx)];u.onend=nextChunk;u.onerror=()=>pdfStatus.textContent='Ovozli o‘qishda xatolik. Boshqa ovozni tanlab ko‘ring.';speechSynthesis.speak(u)}nextChunk();pdfStatus.textContent='Kitob bo‘laklarga bo‘linib o‘qilmoqda.'};
document.querySelector('#pause').onclick=()=>speechSynthesis.pause();document.querySelector('#resume').onclick=()=>speechSynthesis.resume();document.querySelector('#stop').onclick=()=>speechSynthesis.cancel();
</script></body></html>"""

@app.get("/")
def home():
    return render_template_string(PAGE)

@app.get("/health")
def health():
    return jsonify(status="ok", app="ITKODERS AI", version="0.2.0")

@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify(error="Xabar bo‘sh."), 400
    return jsonify(reply=local_answer(message, conversation_id=(data.get('conversation_id') or 'web')))

def _bearer_token():
    value = request.headers.get("Authorization", "")
    return value[7:].strip() if value.lower().startswith("bearer ") else ""

@app.route("/api/keys", methods=["GET", "POST"])
def manage_api_keys():
    from api_keys import admin_key_valid, issue_api_key, list_api_keys
    if not admin_key_valid(request.headers.get("X-ITKODERS-ADMIN-KEY", "")):
        return jsonify(error="Admin ruxsati talab qilinadi."), 401
    try:
        if request.method == "GET":
            return jsonify(keys=list_api_keys())
        data = request.get_json(silent=True) or {}
        owner = str(data.get("owner", "")).strip()
        label = str(data.get("label", "API key")).strip()
        limit_count = int(data.get("request_limit", 1000))
        key = issue_api_key(owner, label, limit_count)
        return jsonify(api_key=key, warning="Kalit faqat hozir ko‘rsatiladi. Uni xavfsiz saqlang."), 201
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("API key boshqaruvi xatosi")
        return jsonify(error="API key bazasi ishlamayapti. DATABASE_URL/Neon sozlamasini tekshiring."), 503

@app.delete("/api/keys/<int:key_id>")
def revoke_api_key_route(key_id):
    from api_keys import admin_key_valid, revoke_api_key
    if not admin_key_valid(request.headers.get("X-ITKODERS-ADMIN-KEY", "")):
        return jsonify(error="Admin ruxsati talab qilinadi."), 401
    try:
        if not revoke_api_key(key_id):
            return jsonify(error="Faol kalit topilmadi."), 404
        return jsonify(status="revoked", id=key_id)
    except Exception:
        app.logger.exception("API key bekor qilish xatosi")
        return jsonify(error="API key bazasiga ulanib bo‘lmadi."), 503

@app.post("/api/v1/chat")
def public_api_chat():
    from api_keys import authenticate_api_key
    identity = authenticate_api_key(_bearer_token())
    if not identity:
        return jsonify(error="API kalit noto‘g‘ri, bekor qilingan yoki limiti tugagan."), 401
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify(error="message maydoni bo‘sh bo‘lmasin."), 400
    reply = local_answer(message, conversation_id="api:" + str(identity["owner"]))
    return jsonify(reply=reply, remaining_requests=identity["remaining"])

@app.post("/api/pdf/extract")
def extract_pdf():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify(error="PDF yoki Word DOCX fayl tanlanmagan."), 400
    name = f.filename.lower()
    try:
        if name.endswith(".pdf"):
            reader = PdfReader(io.BytesIO(f.read()), strict=False)
            parts = [page.extract_text() or "" for page in reader.pages]
            page_count = len(reader.pages)
        elif name.endswith(".docx"):
            doc = Document(io.BytesIO(f.read()))
            parts = [p.text for p in doc.paragraphs if p.text.strip()]
            parts.extend(" | ".join(cell.text for cell in row.cells) for table in doc.tables for row in table.rows)
            page_count = len(parts)
        else:
            return jsonify(error="PDF va Word DOCX formatlari qo‘llanadi. Eski .doc formati qo‘llanmaydi."), 415
        full_text = "\n\n".join(parts).strip()
        return jsonify(text=full_text, pages=page_count, characters=len(full_text),
                       format="PDF" if name.endswith(".pdf") else "DOCX")
    except Exception:
        return jsonify(error="Hujjatni o‘qib bo‘lmadi. Fayl buzilgan, parol bilan himoyalangan yoki skaner bo‘lishi mumkin."), 422

@app.post("/api/image/generate")
def generate_image():
    import html
    data = request.get_json(silent=True) or {}
    prompt = str(data.get("prompt") or "").strip()[:240]
    if not prompt:
        return jsonify(error="Rasm tavsifini yozing."), 400
    safe_prompt = html.escape(prompt)
    lowered = prompt.lower()
    # Deterministic, prompt-guided SVG illustration generator; no external AI service.
    if any(word in lowered for word in ("tog", "mountain", "tabiat", "landshaft", "nature", "ko‘l", "daryo", "quyosh")):
        shapes = """
        <rect width="900" height="560" fill="url(#sky)"/>
        <circle cx="690" cy="135" r="64" fill="#ffe08a"/>
        <path d="M0 390 L210 145 L410 390 Z" fill="#526d91"/>
        <path d="M210 390 L470 105 L760 390 Z" fill="#354e73"/>
        <path d="M470 390 L700 190 L900 390 Z" fill="#607d9e"/>
        <path d="M0 390 Q220 340 440 410 T900 390 V560 H0Z" fill="#1e7887"/>
        <path d="M0 460 Q230 410 460 475 T900 455 V560 H0Z" fill="#155b70"/>
        """
    elif any(word in lowered for word in ("shahar", "city", "uy", "house", "bino")):
        shapes = """
        <rect width="900" height="560" fill="url(#sky)"/>
        <circle cx="730" cy="105" r="48" fill="#ffe08a"/>
        <path d="M0 470 H900 V560 H0Z" fill="#182a43"/>
        <g fill="#314967"><rect x="65" y="245" width="130" height="225"/><rect x="230" y="175" width="150" height="295"/><rect x="420" y="225" width="125" height="245"/><rect x="585" y="135" width="170" height="335"/><rect x="785" y="260" width="95" height="210"/></g>
        <g fill="#f8d98a"><path d="M95 275h24v32H95z M145 275h24v32h-24z M260 210h28v34h-28z M320 210h28v34h-28z M625 175h28v35h-28z M690 175h28v35h-28z"/></g>
        """
    else:
        shapes = """
        <rect width="900" height="560" fill="url(#sky)"/>
        <circle cx="450" cy="280" r="155" fill="url(#orb)"/>
        <circle cx="450" cy="280" r="205" fill="none" stroke="#a8efff" stroke-opacity=".45" stroke-width="2"/>
        <path d="M0 420 Q180 310 350 420 T700 410 T900 400 V560 H0Z" fill="#253b63"/>
        <path d="M0 470 Q180 380 360 470 T720 450 T900 455 V560 H0Z" fill="#152b4d"/>
        <g fill="#fff"><circle cx="120" cy="100" r="4"/><circle cx="245" cy="170" r="3"/><circle cx="720" cy="220" r="4"/><circle cx="810" cy="95" r="3"/></g>
        """
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="560" viewBox="0 0 900 560">
    <defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#101b3b"/><stop offset="1" stop-color="#4e80a1"/></linearGradient>
    <radialGradient id="orb"><stop stop-color="#8be9ff"/><stop offset="1" stop-color="#5367c9"/></radialGradient></defs>
    {shapes}
    <rect x="24" y="490" width="852" height="48" rx="14" fill="#07111f" fill-opacity=".7"/>
    <text x="48" y="520" fill="#fff" font-size="19" font-family="Arial,sans-serif">{safe_prompt}</text>
    <text x="870" y="35" text-anchor="end" fill="#d8f6ff" font-size="13" font-family="Arial,sans-serif">ITKODERS AI • SVG</text>
    </svg>'''
    return jsonify(svg=svg, generator="SVG / prompt-based (model emas)")

    
@app.post("/api/image/analyze")
def analyze_image():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify(error="Rasm tanlanmagan."), 400
    try:
        raw = f.read()
        if len(raw) > 15 * 1024 * 1024:
            return jsonify(error="Rasm hajmi 15 MB dan oshmasin."), 413
        with Image.open(io.BytesIO(raw)) as source:
            if source.width * source.height > 20_000_000:
                return jsonify(error="Rasm juda katta. 20 megapikseldan kichik rasm yuboring."), 413
            image = ImageOps.exif_transpose(source).convert("RGB")
            stats = ImageStat.Stat(image)
            average = [int(round(value)) for value in stats.mean]
            return jsonify(format=source.format or "Noma’lum", width=image.width,
                           height=image.height, mode=source.mode,
                           average_color=average,
                           message="Rasmning texnik ma’lumotlari tahlil qilindi.")
    except Exception:
        return jsonify(error="Rasm formati noto‘g‘ri yoki fayl buzilgan."), 422


@app.post("/api/image/process")
def process_image():
    f = request.files.get("file")
    operation = (request.form.get("operation") or "").strip()
    if not f or not f.filename:
        return jsonify(error="Rasm tanlanmagan."), 400
    try:
        raw = f.read()
        if len(raw) > 15 * 1024 * 1024:
            return jsonify(error="Rasm hajmi 15 MB dan oshmasin."), 413
        with Image.open(io.BytesIO(raw)) as source:
            if source.width * source.height > 20_000_000:
                return jsonify(error="Rasm juda katta. 20 megapikseldan kichik rasm yuboring."), 413
            image = ImageOps.exif_transpose(source).convert("RGB")
        if operation == "grayscale":
            image = ImageOps.grayscale(image).convert("RGB")
        elif operation == "rotate":
            image = image.rotate(90, expand=True)
        elif operation == "thumbnail":
            image.thumbnail((1024, 1024), Image.Resampling.LANCZOS)
        else:
            return jsonify(error="Noma’lum rasm amali."), 400
        output = io.BytesIO()
        image.save(output, format="PNG", optimize=True)
        output.seek(0)
        return send_file(output, mimetype="image/png", as_attachment=True,
                         download_name="itkoders-rasm.png")
    except Exception:
        return jsonify(error="Rasmni qayta ishlashda xatolik yuz berdi."), 422


@app.post("/api/upload")
def upload():
    f = request.files.get("file")
    if not f or not f.filename:
        return jsonify(error="Fayl tanlanmagan."), 400
    from werkzeug.utils import secure_filename
    name = secure_filename(f.filename)
    ext = os.path.splitext(name)[1].lower()
    allowed = {".png",".jpg",".jpeg",".webp",".gif",".mp4",".mov",".webm",".m4v"}
    if ext not in allowed:
        return jsonify(error="Faqat rasm yoki video fayl yuboring."), 415
    upload_dir = os.environ.get("UPLOAD_DIR", "/tmp/itkoders_uploads")
    os.makedirs(upload_dir, exist_ok=True)
    path = os.path.join(upload_dir, name)
    stem, suffix = os.path.splitext(name)
    i = 1
    while os.path.exists(path):
        path = os.path.join(upload_dir, f"{stem}_{i}{suffix}")
        i += 1
    f.save(path)
    kind = "Rasm" if ext in {".png",".jpg",".jpeg",".webp",".gif"} else "Video"
    return jsonify(message=f"{kind} qabul qilindi ({os.path.getsize(path)} bayt). Mazmuniy AI tahlili hali ulanmagan.")

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Fayl hajmi 25 MB dan oshmasligi kerak."), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
