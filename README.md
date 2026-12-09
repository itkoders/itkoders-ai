# ITKODERS AI — ITKODERS AI

O‘zbek tilidagi AI loyihasi va Telegram botining birinchi sinov versiyasi.

## ITKODERS AI imkoniyatlari
- Telegram bot: /start, suhbat va mahalliy bilimlar bazasi.
- O‘zbek tilida salomlashish va loyiha haqida ma’lumot.
- Python, HTML, CSS, JavaScript, GitHub, Render kabi mavzularga tayyor javoblar.
- Xavfsiz, cheklangan oddiy arifmetik hisoblash.
- Hech qanday tashqi AI provayderi yoki AI modeli API kaliti ishlatilmaydi.
- Mavjud web chat va PDF Reader funksiyalari saqlangan.

## Muhim: bu hali katta til modeli emas
V1 hozircha Python'da yozilgan qoidalar va mahalliy bilimlar bazasi asosida ishlaydi. U istalgan mavzudagi savolga ChatGPT kabi mustaqil, yangi javob yarata olmaydi. Bilmagan savolini ochiq aytadi. Haqiqiy generativ modelni noldan o‘qitish uchun katta ma’lumotlar, GPU va hisoblash resurslari kerak bo‘ladi.

## Render sozlamalari
- Build Command: pip install -r requirements.txt
- Start Command: gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120
- Health Check Path: /health
- Environment Variable: TELEGRAM_BOT_TOKEN (BotFather bergan token).

Bot Flask serveri ishga tushganda alohida daemon thread ichida Telegram long-polling orqali ishlaydi. Token bo‘lmasa web ilova ishlashda davom etadi, bot esa ishga tushmaydi. Render bepul rejasi xizmatni uxlatib qo‘yishi mumkin; uxlagan vaqtda bot javob bermasligi mumkin.

## Mavjud web imkoniyatlari
- Telefon va kompyuterga mos chat interfeysi.
- Matnli PDF fayldan matn ajratish: POST /api/pdf/extract.
- Brauzer ovozlari orqali PDF matnini o‘qish.
- Rasm va video fayllarni 25 MB gacha qabul qilish (hozircha AI tahlili yo‘q).
- Health endpoint: /health

## Maxfiylik
Telegram tokenini faqat Render → Environment bo‘limiga kiriting. Uni chatga, kodga yoki GitHub fayllariga joylamang.


## ITKODERS AI API (V1)
- `POST /api/v1/chat` — API kalit bilan savol yuborish.
- `POST /api/keys` — admin yangi kalit yaratadi (X-ITKODERS-ADMIN-KEY).
- `GET /api/keys` — kalitlar ro'yxati; `DELETE /api/keys/<id>` — kalitni bekor qilish.
- Telegram foydalanuvchisi `/apikey` yuborib 1000 so'rovli shaxsiy kalit olishi mumkin.
- Kalitlar PostgreSQL/Render SQL bazasida faqat SHA-256 xesh ko'rinishida saqlanadi; to'liq kalit faqat yaratilganda ko'rsatiladi.

### Kerakli Render Environment
- `DATABASE_URL`: Render PostgreSQL ulanish satri.
- `ITKODERS_ADMIN_KEY`: uzun, tasodifiy admin maxfiy kaliti.
- `TELEGRAM_BOT_TOKEN`: Telegram bot tokeni.

### API misoli
```bash
curl -X POST https://itkoders-ai.onrender.com/api/v1/chat \
  -H "Authorization: Bearer itk_live_YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message":"Python nima?"}'
```
API kalitni hech qachon brauzer frontend kodi yoki ochiq GitHub repozitoriyga joylamang. Serverdan-serverga so'rov yuboring.


## Render PostgreSQL ulanishi
1. Render Dashboard'da PostgreSQL bazasini oching.
2. Internal Database URL qiymatini oling.
3. Web Service → Environment bo‘limida `DATABASE_URL` nomli o‘zgaruvchiga shu qiymatni ulang.
4. Servisni qayta deploy qiling.
5. Telegram botda `/status` yuborib SQL ulanishini tekshiring.

**Muhim:** API kalitlari faqat Render PostgreSQL bazasida saqlanadi. Faqat Render PostgreSQL ishlatiladi; boshqa ma’lumotlar bazasi ulanmaydi.


## Doimiy bilimlar bazasi (RAG — hujjatdan qidirish)

ITKODERS AI hujjatlarni PostgreSQL'da saqlab, savolga mos bo‘laklarni qidirishi mumkin. Bu asosiy AI modelini avtomatik qayta o‘qitmaydi; tasdiqlangan manbalardan kerakli parchalarni topib javobga qo‘shadi.

### Admin kalitini sozlash
Render → itkoders-ai → Environment bo‘limida `ITKODERS_ADMIN_KEY` nomli maxfiy o‘zgaruvchi yarating. Uzun, tasodifiy qiymat tanlang va uni hech kimga yubormang.

### Hujjat qo‘shish
```bash
curl -X POST https://itkoders-ai-paaq.onrender.com/api/knowledge/documents \\
  -H "X-ITKODERS-ADMIN-KEY: $ITKODERS_ADMIN_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"title":"Fizika darsligi","source":"Fizika, 8-sinf, 2026","content":"Bu yerga hujjatdan ajratilgan matnni joylang..."}'
```

### Boshqarish
- `GET /api/knowledge/documents` — hujjatlar ro‘yxati.
- `GET /api/knowledge/search?q=elektr+toki` — bilimlar ichidan qidirish.
- `DELETE /api/knowledge/documents/ID` — hujjatni va uning bo‘laklarini o‘chirish.

Barcha endpointlar `X-ITKODERS-ADMIN-KEY` sarlavhasini talab qiladi. Hujjat matni 500 000 belgigacha qabul qilinadi; bir xil matn takror yuklansa, nusxa ko‘paytirilmaydi.
