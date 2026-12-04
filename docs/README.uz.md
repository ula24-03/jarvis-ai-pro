# JARVIS AI PRO — o‘zbekcha qo‘llanma

Android telefonida Termux orqali ishlaydigan mahalliy, matnli sun’iy intellekt yordamchisi. Qwen modeli, llama.cpp, SQLite va Python standart kutubxonasidan foydalanadi.

## Avvalgi JARVIS loyihasidan o‘tish

Yangi repozitoriy eski loyiha bilan yonma-yon turadi. Qwen modelini qayta yuklash yoki ko‘chirish shart emas. Eski JARVIS interfeysini Ctrl+C orqali to‘xtating.

```bash
cd ~/projects/jarvis-ai-pro-public/jarvis-ai-pro
python main.py --start --model "$HOME/projects/jarvis-ai-pro/models/qwen.gguf" --threads 4
```

Brauzer: http://127.0.0.1:8090. Agar 8080-portda AI server ishlayotgan bo‘lsa, u qayta ishlatiladi. Yangi SQLite xotirasi repozitoriydagi `memory/` papkasida yaratiladi. Eski tarix alohida qoladi. Istasangiz, eski tarixni ishlatish uchun:

```bash
JARVIS_DB="$HOME/projects/jarvis-ai-pro/memory/jarvis.sqlite3" python main.py --start --model "$HOME/projects/jarvis-ai-pro/models/qwen.gguf"
```

Eski va yangi interfeyslarni bir vaqtda bir portda ishlatmang. Eski xotiradan foydalanishdan oldin zaxira nusxa oling.

## Rejimlar

Standart — qisqa kontekstli bitta AI so‘rovi. Batafsil — uzunroq javob. AI buyruq — ayrim sayt ochish niyatlarini tahlil qiladi; faqat tasdiqlangan havolalar ko‘rsatiladi. Kesh — oldingi aynan bir xil savol javobini qaytarishi mumkin; eskirgan bo‘lishi mumkin. Oddiy salomlashish va arifmetika modelni kutmaydi.

## Diagnostika

```bash
curl --max-time 10 http://127.0.0.1:8080/health
curl --max-time 10 http://127.0.0.1:8090/api/health
python -m unittest discover -v
```

Server yangi modelni ishga tushirgan bo‘lsa, `logs/llama.log` faylini tekshiring. CPU tezligi telefon harorati va yuklanishiga bog‘liq. 4 va 6 oqimni alohida sinab taqqoslash mumkin. Barcha savollarga millisekundda javob yoki ChatGPT darajasidagi sifat kafolatlanmaydi.


## v4.0 — yangi imkoniyatlar

Hujjat bo‘limi PDF (poppler kerak) va UTF-8 matn/kod fayllarini o‘qiydi. Chegara: 3 MiB, PDF dastlabki 12 sahifa; OCR yo‘q. Tanlangan 1800 belgilik parcha mahalliy AI bilan tahlil qilinadi. Dasturlash rejimi kodni tushuntiradi, uni bajarmaydi. Qidiruv bo‘limi Wikipedia manbalarini ko‘rsatadi (internet talab etiladi).

GGUF modelni `--model` bilan ishga tushirishda tanlang. Avvalgi AI server ishlayotgan bo‘lsa, dastur uni qayta ishlatadi; model almashtirishdan avval o‘sha serverni to‘xtating. Cloud ixtiyoriy, HTTPS provayder sozlamalari va alohida rozilik talab etiladi; kalit repozitoriyga kiritilmaydi. Mahalliy rejim bepul va kalitsiz qoladi.

Nashr qilish: mavjud GitHub klonining main branchida ZIPni oching, `bash scripts/publish.sh /path/to/release.zip` buyrug‘ini bajaring. Skript testlarni ishga tushiradi va faqat reliz fayllarini stage qiladi; force-push yo‘q.

## v5.0 — Professional Workspace

Kod bo‘limida kod yozish, rangli sintaksisni ko‘rish, nusxalash va faylga saqlash mumkin. AI bilan tekshirish uchun dastlabki 850 belgi suhbatga o‘tadi; yuborish tugmasini o‘zingiz bosasiz. Kod bajarilmaydi.

Modellar bo‘limi models/ ichidagi GGUF fayllarning nomi va hajmini ko‘rsatadi. Model startup vaqtida tanlanadi. Benchmark bo‘limi shaxsiy suhbatlardan foydalanmasdan 64 tokengacha test o‘tkazadi. Birinchi matn va umumiy vaqt o‘lchanadi, token/s faqat AI serveri berganida ko‘rsatiladi.

GitHub Pages — statik loyiha sayti, haqiqiy AI emas. Docker Linux uchun ixtiyoriy. [Joylash qo‘llanmasi](deployment.md).

Kod yoki hujjat tahlilida kerakli parchani belgilashingiz mumkin. Tayyorlangan xabarni suhbat oynasida ko‘rib, **Yuborish** tugmasini bosing.
