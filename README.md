# ITKODERS AI

O‘zbek tilidagi AI loyihasining boshlang‘ich web versiyasi.

## Hozirgi imkoniyatlar
- Telefon va kompyuterga mos chat interfeysi (hozircha oddiy sinov javoblari)
- Matnli PDF fayldan matn ajratish (`POST /api/pdf/extract`)
- Brauzerning mavjud nutq ovozlari orqali PDF matnini sahifada ovoz chiqarib o‘qish
- O‘qishni boshlash, pauza qilish, davom ettirish va to‘xtatish
- O‘qish tezligini va mavjud ovozni tanlash
- Rasm va video fayllarni 25 MB gacha qabul qilish
- Health endpoint: `/health`

## PDF Reader cheklovlari
- Hozircha matn qatlamiga ega PDF fayllar o‘qiladi.
- Skaner qilingan, faqat rasm ko‘rinishidagi PDF uchun OCR hali qo‘shilmagan.
- Ovoz sifati va o‘zbekcha ovoz mavjudligi foydalanuvchi qurilmasi/brauzeridagi nutq ovozlariga bog‘liq.
- PDF matni serverda doimiy saqlanmaydi; so‘rov davomida ajratiladi.

## Keyingi bosqichlar
- API kalitlarini xavfsiz boshqarish va Telegram botlarni autentifikatsiya bilan ulash
- OCR va server tomondagi audio yaratish
- Haqiqiy chat, rasm va video tahlili uchun model integratsiyasi

## Muhim cheklov
ITKODERS AI platformasining API kaliti boshqa loyihalarni autentifikatsiya qiladi; u o‘z-o‘zidan AI modelini bermaydi. Ochiq modelni joylash uchun mos server resurslari kerak bo‘ladi. Render bepul rejasi katta AI modellarini ishlatish uchun yetarli bo‘lmasligi mumkin.

## Render
Build: `pip install -r requirements.txt`
Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120`
