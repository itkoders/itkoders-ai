"""UZUM AI V1 — Telegram bot with a local, API-free rule engine.

This is deliberately transparent: it is a small rule/knowledge engine, not a trained
large language model. It never calls third-party AI APIs.
"""
import ast
import logging
import os
import threading
import time
from datetime import datetime

import requests

log = logging.getLogger("uzum_bot")
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}" if TOKEN else ""
_started = False
_lock = threading.Lock()

FAQ = [
    (("python", "питон"), "Python — dasturlash tili. Masalan:\n\nism = \"Ali\"\nprint(\"Salom\", ism)\n\nBu kod ekranga Salom Ali chiqaradi."),
    (("html",), "HTML veb-sahifaning tuzilishini belgilaydi. CSS ko‘rinishini, JavaScript esa interaktivligini boshqaradi."),
    (("css",), "CSS veb-sahifaning ranglari, joylashuvi, shriftlari va moslashuvchan dizaynini boshqaradi."),
    (("javascript", " js "), "JavaScript veb-sahifaga interaktivlik qo‘shadi va server tomonida ham ishlashi mumkin."),
    (("render",), "Render — ilova va serverlarni internetda joylashtirish uchun bulutli hosting platformasi."),
    (("github",), "GitHub — kodni saqlash, versiyalarni boshqarish va jamoa bilan ishlash platformasi."),
    (("uzum ai", "uzumai"), "Men UZUM AI V1 — ITKODERS yaratgan, hozircha mahalliy qoidalar va bilimlar bazasi bilan ishlaydigan ilk botman."),
    (("quyosh",), "Quyosh — Yerga eng yaqin yulduz. U Yer uchun asosiy yorug‘lik va issiqlik manbaidir."),
    (("yer sayyorasi", "yer haqida"), "Yer — Quyosh tizimidagi hayot mavjudligi ma’lum bo‘lgan sayyora. U Quyosh atrofida aylanadi."),
    (("o‘zbekiston", "uzbekiston"), "O‘zbekiston — Markaziy Osiyodagi davlat. Poytaxti — Toshkent."),
    (("matematika",), "Matematika sonlar, shakllar, miqdorlar va ularning munosabatlarini o‘rganadi. Oddiy arifmetik misol yuboring, hisoblab beraman."),
]

def safe_math(expr):
    """Evaluate only basic arithmetic AST nodes; never eval arbitrary code."""
    tree = ast.parse(expr, mode="eval")
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod,
               ast.Pow, ast.USub, ast.UAdd, ast.Load)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError("unsupported expression")
        if isinstance(node, ast.Constant) and (not isinstance(node.value, (int, float)) or abs(node.value) > 10**12):
            raise ValueError("invalid number")
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow):
            if not isinstance(node.right, ast.Constant) or not isinstance(node.right.value, (int, float)) or abs(node.right.value) > 10:
                raise ValueError("exponent too large")
    result = eval(compile(tree, "<math>", "eval"), {"__builtins__": {}}, {})
    if isinstance(result, complex) or abs(result) > 10**100:
        raise ValueError("result too large")
    return result

def answer(message):
    raw = (message or "").strip()
    q = raw.lower()
    if not q:
        return "Xabaringizni yozing 🙂"
    if any(x in q for x in ("salom", "assalomu", "привет", "hello")):
        return "Va alaykum assalom! 🍇 Men UZUM AI V1. Savolingizni yozing."
    if any(x in q for x in ("isming", "kimsan", "o‘zing haqingda", "o'zing haqingda")):
        return ("Men UZUM AI V1 — ITKODERS loyihasiman. Hozircha tashqi AI API ishlatmayman; "
                "mahalliy qoidalar va bilimlar bazasi orqali javob beraman.")
    if any(x in q for x in ("soat", "bugun sana", "sana nech")):
        return "Server vaqti: " + datetime.now().strftime("%Y-%m-%d %H:%M")
    if q.startswith("/start") or q.startswith("/help"):
        return ("Assalomu alaykum! 🍇 UZUM AI V1 ga xush kelibsiz.\n"
                "Men hozircha oddiy mahalliy bilimlar bazasi va qoidalar bilan ishlayman.\n"
                "Misollar: Python nima? HTML nima? O‘zbekiston haqida ayt. 12 * 8")
    # Arithmetic: accept a plain expression only if it contains digits/operators.
    candidate = raw.replace(",", ".").replace("×", "*").replace("÷", "/")
    if len(candidate) <= 80 and any(c.isdigit() for c in candidate) and all(c in "0123456789.+-*/()% \t" for c in candidate):
        try:
            return f"Javob: {safe_math(candidate)}"
        except Exception:
            pass
    padded = " " + q + " "
    for keys, reply in FAQ:
        if any(k in padded for k in keys):
            return reply
    return ("Bu savol bo‘yicha hozircha mahalliy bilimlar bazamda yetarli ma’lumot yo‘q. "
            "Men boshqa AI xizmatlarining API'siga ulanmaganman. V1 rivojlangani sari "
            "o‘z bilimlar bazamizni kengaytiramiz.")

def telegram(method, payload=None, timeout=35):
    response = requests.post(f"{API}/{method}", json=payload or {}, timeout=timeout)
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(data.get("description", "Telegram API xatosi"))
    return data["result"]

def polling_loop():
    offset = None
    backoff = 2
    log.info("UZUM AI Telegram polling ishga tushdi")
    while True:
        try:
            params = {"timeout": 25}
            if offset is not None:
                params["offset"] = offset
            response = requests.get(f"{API}/getUpdates", params=params, timeout=35)
            response.raise_for_status()
            data = response.json()
            if not data.get("ok"):
                raise RuntimeError(data.get("description", "getUpdates xatosi"))
            backoff = 2
            for update in data.get("result", []):
                offset = update["update_id"] + 1
                msg = update.get("message") or update.get("edited_message")
                if not msg or not msg.get("text") or not msg.get("chat"):
                    continue
                chat_id = msg["chat"]["id"]
                try:
                    telegram("sendMessage", {
                        "chat_id": chat_id,
                        "text": answer(msg["text"]),
                        "reply_to_message_id": msg.get("message_id"),
                    }, timeout=15)
                except Exception:
                    log.exception("Xabar yuborilmadi")
        except Exception:
            log.exception("Telegram polling xatosi; qayta uriniladi")
            time.sleep(backoff)
            backoff = min(backoff * 2, 30)

def start_bot():
    global _started
    if not TOKEN:
        log.info("TELEGRAM_BOT_TOKEN kiritilmagan — Telegram bot o‘chirilgan.")
        return False
    with _lock:
        if _started:
            return True
        thread = threading.Thread(target=polling_loop, name="uzum-telegram-bot", daemon=True)
        thread.start()
        _started = True
    return True
