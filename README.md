# ITKODERS AI — UZUM AI V1

O‘zbek tilidagi AI loyihasi va Telegram botining birinchi sinov versiyasi.

## UZUM AI V1 imkoniyatlari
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
- Rasm texnik tahlili: format, o‘lcham, rang rejimi va o‘rtacha RGB ranglarini ko‘rsatish (`POST /api/image/analyze`).
- Rasmni oq-qora qilish, 90° aylantirish va 1024 px gacha kichraytirish (`POST /api/image/process`).
- Video fayllarni 25 MB gacha qabul qilish; video mazmunini AI orqali tahlil qilish hali ulanmagan.
- Rasm mazmunini inson kabi tanish yoki yangi rasm generatsiya qilish hozircha mavjud emas; buning uchun alohida ko‘rish/generatsiya modeli kerak.
- Health endpoint: /health

## Maxfiylik
Telegram tokenini faqat Render → Environment bo‘limiga kiriting. Uni chatga, kodga yoki GitHub fayllariga joylamang.


## ITKODERS AI API (V1)
- `POST /api/v1/chat` — API kalit bilan savol yuborish.
- `POST /api/keys` — admin yangi kalit yaratadi (X-ITKODERS-ADMIN-KEY).
- `GET /api/keys` — kalitlar ro'yxati; `DELETE /api/keys/<id>` — kalitni bekor qilish.
- Telegram foydalanuvchisi `/apikey` yuborib 1000 so'rovli shaxsiy kalit olishi mumkin.
- Kalitlar PostgreSQL/Neon bazasida faqat SHA-256 xesh ko'rinishida saqlanadi; to'liq kalit faqat yaratilganda ko'rsatiladi.

### Kerakli Render Environment
- `DATABASE_URL`: Neon PostgreSQL ulanish satri.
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


## ITKODERS AI V2 — noldan neyron tarmoq

V2 ishlari alohida `v2-from-scratch` branchida olib boriladi. V1 kodi saqlanadi.

- Birinchi tajriba: standart Python bilan yozilgan kichik neyron tarmoq.
- Forward pass, backpropagation va gradient descent qo‘lda amalga oshirilgan.
- PyTorch, TensorFlow va tashqi AI API ishlatilmaydi.
- Hozirgi sinov XOR mantiqiy vazifasini o‘rganadi; bu hali umumiy til modeli emas.

Batafsil reja: [V2_PLAN.md](V2_PLAN.md).

Birinchi tajribani ishga tushirish uchun `v2` papkasiga kiring va `python train_xor.py` buyrug‘ini bajaring. Testlar: `python -m unittest test_neural_network.py`.
