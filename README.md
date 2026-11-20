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
- Rasm va video fayllarni 25 MB gacha qabul qilish (hozircha AI tahlili yo‘q).
- Health endpoint: /health

## Maxfiylik
Telegram tokenini faqat Render → Environment bo‘limiga kiriting. Uni chatga, kodga yoki GitHub fayllariga joylamang.
