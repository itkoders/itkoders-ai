import base64
import io
import os
from flask import Flask, request, jsonify, render_template_string
from pypdf import PdfReader
from docx import Document
import requests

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
<section class="panel"><div id="chat"><div class="msg bot">Assalomu alaykum! 👋 Men ITKODERS AI — ITKODERS jamoasi yaratgan dasturiy yordamchiman. OpenAI mahsuloti emasman. Javoblarim Gemini (sozlangan bo‘lsa), tasdiqlangan bilimlar bazasi va dasturiy qoidalarga tayanadi. Men mustaqil, noldan yaratilgan katta til modeli emasman.</div></div>
<form id="chatform"><input id="prompt" aria-label="Xabar" placeholder="Xabaringizni yozing..." autocomplete="off"><button>Yuborish</button></form>
<div class="tools"><label>🖼️ Rasm tanlash <input id="image" type="file" accept="image/*" hidden></label><label>🎬 Video tanlash <input id="video" type="file" accept="video/*" hidden></label></div><div id="status" role="status"></div>
</section>
<section class="panel reader"><h2>📖 PDF va Word Reader — ovozli o‘qish</h2><p>PDF yoki Word DOCX yuklang, matnini ajrating va ilovaning o‘zida tinglang.</p>
<label class="filelabel" for="pdf">📄 PDF / Word DOCX tanlash</label><input id="pdf" type="file" accept="application/pdf,.pdf,.docx,.txt" hidden>
<div id="pdfname" class="tag">PDF tanlanmagan</div><div class="controls"><button id="extract">Matnni ajratish</button><button id="speak">▶ O‘qish</button><button id="pause">⏸ Pauza</button><button id="resume">Davom etish</button><button id="stop">⏹ To‘xtatish</button></div>
<div class="controls"><label for="rate">O‘qish tezligi</label><select id="rate"><option value="0.8">Sekin</option><option value="1" selected>Oddiy</option><option value="1.2">Tezroq</option><option value="1.5">Tez</option></select><label for="voice">Ovoz</label><select id="voice"><option value="">Avtomatik (o‘zbekcha)</option></select></div>
<textarea id="pdftext" aria-label="PDF matni" placeholder="Ajratilgan PDF matni shu yerda ko‘rinadi..."></textarea><div id="pdfstatus" class="tag" role="status"></div>
</section><p class="muted">Eslatma: matnli PDF fayllar qo‘llab-quvvatlanadi. Skaner qilingan PDF rasmlaridan matn olish uchun OCR keyingi bosqichda qo‘shiladi. Ovoz qurilmangiz va brauzeringizdagi mavjud nutq ovozlariga bog‘liq.</p>

<section class="panel reader" id="knowledge-admin">
<h2>🧠 ITKODERS AI — bilimlar markazi</h2>
<p>PDF, Word DOCX yoki TXT hujjatni yuklang. Matn PostgreSQL bazasida saqlanadi va bot undan javob qidiradi.</p>
<label for="adminKey">Admin kaliti</label><input id="adminKey" type="password" autocomplete="off" placeholder="ITKODERS_ADMIN_KEY" style="width:100%;margin:8px 0">
<div class="controls"><input id="docTitle" placeholder="Hujjat nomi" style="flex:1;min-width:180px"><input id="docSource" placeholder="Manba" style="flex:1;min-width:180px"></div>
<div class="controls"><input id="docFile" type="file" accept=".pdf,.docx,.txt,application/pdf" style="flex:1"><button id="saveDoc" type="button">Bazaga saqlash</button></div>
<div class="controls"><button id="refreshDocs" type="button">Hujjatlar ro‘yxati</button></div>
<div id="knowledgeStatus" class="tag" role="status">Admin kalitini kiriting.</div><pre id="docList" class="tag" style="white-space:pre-wrap"></pre>
</section>
<section class="panel reader" id="knowledge-suggest">
<h2>💡 Bilim taklif qilish</h2><p>Foydali ma’lumot yuboring. Administrator tekshirganidan keyin bilimlar bazasiga qo‘shiladi.</p>
<input id="suggestTitle" aria-label="Taklif sarlavhasi" placeholder="Mavzu nomi" style="width:100%;margin:6px 0">
<input id="suggestSource" aria-label="Manba" placeholder="Manba yoki havola (ixtiyoriy)" style="width:100%;margin:6px 0">
<textarea id="suggestContent" aria-label="Taklif matni" placeholder="Ma’lumot matnini yozing..." style="width:100%;min-height:120px;margin:6px 0"></textarea>
<button id="sendSuggestion" type="button">Taklifni yuborish</button><div id="suggestStatus" class="tag" role="status"></div>
</section>
<section class="panel reader" id="suggestion-admin">
<h2>🛡️ Takliflarni tekshirish</h2><p>Admin kaliti kiritilgach, kutayotgan takliflarni ko‘rishingiz va tasdiqlashingiz yoki rad etishingiz mumkin.</p>
<button id="loadSuggestions" type="button">Tekshiruv navbatini yuklash</button><div id="suggestionList" class="tag"></div>
</section>
</main><script>

const kStatus=document.querySelector('#knowledgeStatus'),kList=document.querySelector('#docList'),kKey=document.querySelector('#adminKey');
kKey.value=sessionStorage.getItem('itk_admin_key')||'';
kKey.addEventListener('change',()=>sessionStorage.setItem('itk_admin_key',kKey.value));
function adminHeaders(){return {'X-ITKODERS-ADMIN-KEY':kKey.value}}
async function refreshDocs(){if(!kKey.value){kStatus.textContent='Avval admin kalitini kiriting.';return}try{const r=await fetch('/api/knowledge/documents',{headers:adminHeaders()});const j=await r.json();if(!r.ok)throw new Error(j.error||'Ro‘yxatni olishda xatolik');kList.textContent=j.documents.length?j.documents.map(x=>'#'+x.id+' — '+x.title+' ('+x.chunks+' bo‘lak)').join('\\n'):'Hozircha hujjat yo‘q.';kStatus.textContent='Bazadagi hujjatlar: '+j.documents.length}catch(e){kStatus.textContent=e.message}}
document.querySelector('#refreshDocs').onclick=refreshDocs;
document.querySelector('#loadSuggestions').onclick=async()=>{const box=document.querySelector('#suggestionList');if(!kKey.value){box.textContent='Avval admin kalitini kiriting.';return}box.textContent='Yuklanmoqda...';try{const r=await fetch('/api/admin/knowledge/suggestions',{headers:adminHeaders()});const j=await r.json();if(!r.ok)throw new Error(j.error||'Yuklab bo‘lmadi');box.replaceChildren();if(!j.suggestions.length){box.textContent='Hozircha taklif yo‘q.';return}j.suggestions.forEach(item=>{const card=document.createElement('div');card.style.cssText='padding:12px;margin:10px 0;border:1px solid #34445c;border-radius:12px';const title=document.createElement('b');title.textContent='#'+item.id+' — '+item.title+' ['+item.status+']';const body=document.createElement('p');body.textContent=item.content;const meta=document.createElement('small');meta.textContent='Manba: '+(item.source||'ko‘rsatilmagan');card.append(title,meta,body);if(item.status==='pending'){for(const decision of ['approve','reject']){const btn=document.createElement('button');btn.type='button';btn.textContent=decision==='approve'?'Tasdiqlash':'Rad etish';btn.style.marginRight='8px';btn.onclick=async()=>{btn.disabled=true;try{const rr=await fetch('/api/admin/knowledge/suggestions',{method:'POST',headers:{...adminHeaders(),'Content-Type':'application/json'},body:JSON.stringify({id:item.id,decision})});const jj=await rr.json();if(!rr.ok)throw new Error(jj.error||'Amal bajarilmadi');card.remove()}catch(e){btn.disabled=false;alert(e.message)}};card.appendChild(btn)}}box.appendChild(card)})}catch(e){box.textContent=e.message}};
document.querySelector('#sendSuggestion').onclick=async()=>{const status=document.querySelector('#suggestStatus');const payload={title:document.querySelector('#suggestTitle').value.trim(),source:document.querySelector('#suggestSource').value.trim(),content:document.querySelector('#suggestContent').value.trim()};status.textContent='Yuborilmoqda...';try{const r=await fetch('/api/knowledge/suggestions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const j=await r.json();if(!r.ok)throw new Error(j.error||'Yuborilmadi');status.textContent='Taklif yuborildi. Administrator tekshiruvini kutadi.';document.querySelector('#suggestTitle').value='';document.querySelector('#suggestSource').value='';document.querySelector('#suggestContent').value=''}catch(e){status.textContent=e.message}};
document.querySelector('#saveDoc').onclick=async()=>{const file=document.querySelector('#docFile').files[0],title=document.querySelector('#docTitle').value.trim()||(file?file.name:'');if(!kKey.value){kStatus.textContent='Admin kalitini kiriting.';return}if(!file){kStatus.textContent='PDF, DOCX yoki TXT fayl tanlang.';return}kStatus.textContent='Hujjat matni ajratilmoqda...';try{const fd=new FormData();fd.append('file',file);const er=await fetch('/api/pdf/extract',{method:'POST',body:fd});const extracted=await er.json();if(!er.ok)throw new Error(extracted.error||'Matn ajratilmadi');if(!extracted.text||extracted.text.trim().length<20)throw new Error('Hujjatdan yetarli matn topilmadi. Skaner PDF uchun OCR kerak.');kStatus.textContent='Matn ajratildi. Bazaga saqlanmoqda...';const sr=await fetch('/api/knowledge/documents',{method:'POST',headers:{...adminHeaders(),'Content-Type':'application/json'},body:JSON.stringify({title,source:document.querySelector('#docSource').value.trim()||file.name,content:extracted.text})});const saved=await sr.json();if(!sr.ok)throw new Error(saved.error||'Bazaga saqlanmadi');kStatus.textContent='Saqlandi: '+saved.document.title+' — '+saved.document.chunks+' bo‘lak.';await refreshDocs()}catch(e){kStatus.textContent=e.message}};

const chat=document.querySelector('#chat'),status=document.querySelector('#status');
let lastQuestion='',lastAnswer='';
function add(text,who){let d=document.createElement('div');d.className='msg '+who;d.textContent=text;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;return d}
function addFeedback(question,answer){const wrap=document.createElement('div');wrap.className='tag';wrap.style.display='flex';wrap.style.gap='8px';wrap.style.flexWrap='wrap';wrap.style.alignItems='center';const label=document.createElement('span');label.textContent='Javob foydali bo‘ldimi?';wrap.appendChild(label);for(let n=1;n<=5;n++){const btn=document.createElement('button');btn.type='button';btn.textContent='★'.repeat(n);btn.style.minHeight='36px';btn.style.padding='6px 9px';btn.onclick=async()=>{try{const r=await fetch('/api/feedback',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({conversation_id:localStorage.getItem('uzum_chat_id')||'web',question,answer,rating:n})});const j=await r.json();if(!r.ok)throw new Error(j.error||'Saqlanmadi');label.textContent='Rahmat! Bahoyingiz saqlandi.';wrap.querySelectorAll('button').forEach(x=>x.disabled=true)}catch(e){label.textContent=e.message}};wrap.appendChild(btn)}chat.appendChild(wrap);chat.scrollTop=chat.scrollHeight}
document.querySelector('#chatform').addEventListener('submit',async e=>{e.preventDefault();let v=document.querySelector('#prompt').value.trim();if(!v)return;lastQuestion=v;add(v,'user');document.querySelector('#prompt').value='';try{let r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:v,conversation_id:(localStorage.getItem('uzum_chat_id')||(localStorage.setItem('uzum_chat_id',((window.crypto&&crypto.randomUUID)?crypto.randomUUID():String(Date.now())+Math.random())),localStorage.getItem('uzum_chat_id')))})});let j=await r.json();lastAnswer=j.reply||j.error||'Javob olinmadi.';add(lastAnswer,'bot');addFeedback(lastQuestion,lastAnswer)}catch(_){lastAnswer='Server bilan aloqa uzildi.';add(lastAnswer,'bot')}});
async function upload(file){if(!file)return;status.textContent='Fayl yuklanmoqda...';let f=new FormData();f.append('file',file);try{let r=await fetch('/api/upload',{method:'POST',body:f});let j=await r.json();status.textContent=j.message||j.error}catch(_){status.textContent='Yuklashda xatolik yuz berdi.'}}
document.querySelector('#image').onchange=e=>upload(e.target.files[0]);document.querySelector('#video').onchange=e=>upload(e.target.files[0]);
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
        return jsonify(error="Render PostgreSQL bazasi bilan aloqa vaqtincha mavjud emas. Administrator Render → Logs va DATABASE_URL ulanishini tekshirishi kerak."), 503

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
        return jsonify(error="Render PostgreSQL bazasiga ulanib bo‘lmadi. Birozdan keyin qayta urinib ko‘ring."), 503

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
        return jsonify(error="PDF, Word DOCX yoki TXT fayl tanlanmagan."), 400
    name = f.filename.lower()
    try:
        if name.endswith(".txt"):
            full_text = f.read().decode("utf-8-sig", errors="replace")
            parts = [full_text]
            page_count = 1
        elif name.endswith(".pdf"):
            pdf_bytes = f.read()
            reader = PdfReader(io.BytesIO(pdf_bytes), strict=False)
            parts = [page.extract_text() or "" for page in reader.pages]
            page_count = len(reader.pages)
            if sum(len(part.strip()) for part in parts) < 40:
                api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
                if api_key and len(pdf_bytes) <= 20 * 1024 * 1024:
                    model = (os.getenv("GEMINI_MODEL") or "gemini-2.5-flash").strip()
                    prompt = ("Ushbu PDF hujjatdagi ko‘rinadigan matnni sahifalar tartibida aniq ko‘chir. "
                              "Jadval va raqamlarni saqla. O‘qilmaydigan joyni [o‘qilmadi] deb belgila. "
                              "Izoh yoki taxmin qo‘shma; faqat ajratilgan matnni qaytar.")
                    response = requests.post(
                        "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent",
                        params={"key": api_key},
                        json={"contents":[{"parts":[
                            {"text":prompt},
                            {"inline_data":{"mime_type":"application/pdf","data":base64.b64encode(pdf_bytes).decode("ascii")}}
                        ]}],"generationConfig":{"temperature":0,"maxOutputTokens":12000}},
                        timeout=90,
                    )
                    response.raise_for_status()
                    payload = response.json()
                    ocr_parts = payload.get("candidates",[{}])[0].get("content",{}).get("parts",[])
                    ocr_text = "\n".join(p.get("text","") for p in ocr_parts if p.get("text")).strip()
                    if ocr_text:
                        parts = [ocr_text]
        elif name.endswith(".docx"):
            doc = Document(io.BytesIO(f.read()))
            parts = [p.text for p in doc.paragraphs if p.text.strip()]
            parts.extend(" | ".join(cell.text for cell in row.cells) for table in doc.tables for row in table.rows)
            page_count = len(parts)
        else:
            return jsonify(error="PDF, Word DOCX va TXT formatlari qo‘llanadi. Eski .doc formati qo‘llanmaydi."), 415
        full_text = "\n\n".join(parts).strip()
        return jsonify(text=full_text, pages=page_count, characters=len(full_text),
                       format="PDF" if name.endswith(".pdf") else ("DOCX" if name.endswith(".docx") else "TXT"))
    except Exception as exc:
        app.logger.warning("Hujjatni ajratish/OCR xatosi (%s)", type(exc).__name__)
        return jsonify(error="Hujjatni o‘qib bo‘lmadi. Fayl buzilgan, parol bilan himoyalangan yoki OCR xizmati vaqtincha ishlamayotgan bo‘lishi mumkin."), 422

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


def _knowledge_admin_allowed():
    from api_keys import admin_key_valid
    return admin_key_valid(request.headers.get("X-ITKODERS-ADMIN-KEY", ""))


@app.route("/api/knowledge/documents", methods=["GET", "POST"])
def knowledge_documents():
    if not _knowledge_admin_allowed():
        return jsonify(error="Admin ruxsati talab qilinadi."), 401
    from knowledge import list_documents, save_document
    try:
        if request.method == "GET":
            return jsonify(documents=list_documents())
        data = request.get_json(silent=True) or {}
        result = save_document(data.get("title"), data.get("content"), data.get("source", ""))
        return jsonify(status="saved", document=result), 201
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("Bilimlar bazasiga hujjat saqlashda xatolik")
        return jsonify(error="Hujjatni bazaga saqlab bo‘lmadi. DATABASE_URL va Render Logs ni tekshiring."), 503


@app.get("/api/knowledge/search")
def knowledge_search():
    if not _knowledge_admin_allowed():
        return jsonify(error="Admin ruxsati talab qilinadi."), 401
    query = (request.args.get("q") or "").strip()
    if not query:
        return jsonify(error="q parametri kerak."), 400
    try:
        from knowledge import search_knowledge
        return jsonify(query=query, results=search_knowledge(query))
    except Exception:
        app.logger.exception("Bilimlar bazasidan qidirishda xatolik")
        return jsonify(error="Bilimlar bazasidan qidirib bo‘lmadi."), 503


@app.post("/api/feedback")
def submit_feedback():
    data = request.get_json(silent=True) or {}
    try:
        from knowledge import record_feedback
        result = record_feedback(
            data.get("conversation_id", ""),
            data.get("question", ""),
            data.get("answer", ""),
            data.get("rating", 0),
            data.get("comment", ""),
        )
        return jsonify(status="saved", feedback=result), 201
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("Fikr-mulohaza saqlashda xatolik")
        return jsonify(error="Fikr-mulohazani saqlab bo‘lmadi."), 503


@app.post("/api/knowledge/suggestions")
def create_knowledge_suggestion():
    data = request.get_json(silent=True) or {}
    try:
        from knowledge import submit_suggestion
        result = submit_suggestion(data.get("title"), data.get("content"), data.get("source", ""))
        return jsonify(status="pending_review", suggestion=result,
                       message="Taklif administrator tekshiruvidan keyin bilimlar bazasiga qo‘shiladi."), 201
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("Bilim taklifini saqlashda xatolik")
        return jsonify(error="Taklifni saqlab bo‘lmadi."), 503


@app.route("/api/admin/knowledge/suggestions", methods=["GET", "POST"])
def admin_knowledge_suggestions():
    if not _knowledge_admin_allowed():
        return jsonify(error="Admin ruxsati talab qilinadi."), 401
    try:
        from knowledge import list_suggestions, review_suggestion
        if request.method == "GET":
            return jsonify(suggestions=list_suggestions())
        data = request.get_json(silent=True) or {}
        result = review_suggestion(data.get("id"), data.get("decision"))
        if result is None:
            return jsonify(error="Taklif topilmadi yoki oldin ko‘rib chiqilgan."), 404
        return jsonify(result=result)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    except Exception:
        app.logger.exception("Taklifni ko‘rib chiqishda xatolik")
        return jsonify(error="Taklifni ko‘rib chiqib bo‘lmadi."), 503


@app.delete("/api/knowledge/documents/<int:document_id>")
def knowledge_delete_document(document_id):
    if not _knowledge_admin_allowed():
        return jsonify(error="Admin ruxsati talab qilinadi."), 401
    try:
        from knowledge import delete_document
        if not delete_document(document_id):
            return jsonify(error="Hujjat topilmadi."), 404
        return jsonify(status="deleted", id=document_id)
    except Exception:
        app.logger.exception("Bilim hujjatini o‘chirishda xatolik")
        return jsonify(error="Hujjatni o‘chirib bo‘lmadi."), 503


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Fayl hajmi 25 MB dan oshmasligi kerak."), 413

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
