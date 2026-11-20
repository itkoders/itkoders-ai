# ITKODERS AI

O‘zbek tilidagi AI loyihasining boshlang‘ich web versiyasi.

## Hozirgi imkoniyatlar
- Telefon va kompyuterga mos chat interfeysi
- Oddiy mahalliy javoblar bilan chat sinovi
- Rasm va video fayllarni 25 MB gacha qabul qilish
- Health endpoint: `/health`

## Muhim cheklov
Bu boshlang‘ich versiya rasm/video mazmunini hali AI yordamida tushunmaydi. Fayllarni qabul qilish va haqiqiy multimodal tahlil — alohida bosqichlar. API kalitisiz ishlash uchun keyinchalik ochiq vaznli modelni mos serverga joylash kerak; Render bepul rejasi katta AI modellarini ishlatish uchun yetarli bo‘lmasligi mumkin.

## Render
Build: `pip install -r requirements.txt`
Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`
