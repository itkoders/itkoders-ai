# ITKODERS AI V2 — noldan neyron tarmoq

## Maqsad

V1 dagi ishlayotgan web chat, Telegram bot, PDF Reader va API kalit boshqaruvini saqlagan holda, o‘zimiz yozgan va o‘qitadigan neyron tarmoqni bosqichma-bosqich qurish.

## Muhim texnik chegara

V2 ning birinchi bosqichi hali ChatGPT darajasidagi til modeli emas. Avval neyron tarmoqning hisoblash va o‘rganish mexanizmini o‘zimiz yozamiz. Katta til modelini noldan o‘qitish uchun katta va sifatli matn korpusi, uzoq trening va GPU resurslari kerak bo‘ladi. Bepul Render rejasi bunday trening uchun mo‘ljallanmagan.

## Bosqichlar

1. **V2.1 — matematik asos:** Python standart kutubxonasi bilan forward pass, tanh/sigmoid, loss, backpropagation va gradient descent. v2 papkasidagi XOR tajribasi shu bosqichni tekshiradi.
2. **V2.2 — matnni raqamga aylantirish:** o‘zbekcha tokenizer va kichik lug‘at/vektor ko‘rinishi.
3. **V2.3 — matn tasniflagichi:** kichik neyron tarmoq bilan mavzu va niyatlarni o‘rganish. Tayyor javoblar bazasidan farqli ravishda model o‘rgangan parametrlar asosida tasniflaydi, lekin bu hali erkin matn generatsiyasi emas.
4. **V2.4 — kichik generativ tajriba:** belgilar yoki tokenlar ketma-ketligini bashorat qiladigan kichik til modeli. Natija kichik o‘quv korpusiga bog‘liq va xatolar qilishi mumkin.
5. **V2.5 — baholash va integratsiya:** test to‘plami, xato tahlili, model versiyasi, API orqali web/Telegram bilan ulash.
6. **Keyingi rivojlanish:** kattaroq Transformer arxitekturasi, ma'lumotlarni tozalash, samarali trening va mos hisoblash infratuzilmasi.

## Birinchi tajribani ishga tushirish

Python 3 talab qilinadi. Qo‘shimcha paket kerak emas.

v2 papkasida quyidagi buyruqlarni bajaring:

    python train_xor.py
    python -m unittest test_neural_network.py

Pydroid 3 da v2 papkasini ochib train_xor.py faylini ishga tushirish mumkin. Model v2/xor_model.json fayliga saqlanadi.

## Hozirgi holat

- [x] V1 repository o‘zgartirilmasdan saqlandi.
- [x] V2 uchun alohida v2-from-scratch branch ochildi.
- [x] Standart Python bilan yozilgan kichik MLP qo‘shildi.
- [x] XOR o‘qitish va saqlash/yuklash testlari qo‘shildi.
- [ ] Android/Pydroid va Render muhitida alohida ishga tushirish sinovi.
- [ ] Matn tokenizer va o‘zbekcha o‘quv korpusi.
- [ ] Generativ til modeli.

## Shaffoflik qoidasi

XOR vazifasini o‘rgangan modelni umumiy suhbatdosh yoki ChatGPT darajasidagi AI deb taqdim etmaymiz. Har bir bosqichning real imkoniyati va cheklovi ochiq ko‘rsatiladi.
