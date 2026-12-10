# Hujjatlar ichidan ma'no bo'yicha qidiruv

O'zbek tilidagi PDF hujjatlarni yuklab, oddiy so'z yoki gap bilan **ma'no bo'yicha** qidiradigan veb-ilova.
Natijada fayl nomi, sahifa raqami, matn parchasi va o'xshashlik foizi chiqadi. Hammasi lokal ishlaydi, pullik API yo'q.

## Ishga tushirish

Faqat **Docker** va **Docker Compose** kerak. Diskda kamida 12 GB, xotirada 8 GB bo'sh joy tavsiya etiladi.

```sh
git clone https://github.com/VALIJONY/semantic-doc-search.git
cd semantic-doc-search
docker compose up -d --build
```

Keyin brauzerda `http://localhost:8000` ni oching. Sozlash shart emas. 8000-port band bo'lsa, `cp .env.example .env` qilib, `.env` dagi `WEB_PORT` ni o'zgartiring.

- Birinchi build 10–20 daqiqa oladi: kutubxonalar va model yuklanadi. Internet faqat shu vaqtda kerak.
- Image allaqachon bor bo'lsa, `docker compose up -d --no-build` soniyalarda ishga tushiradi.
- Qayta-qayta build qilish diskda kesh yig'adi. Tozalash: `docker builder prune`.
- Testlar: `docker compose exec web python manage.py test`

## Qanday ishlaydi

```
Brauzer
   │
   ▼
[web]  Django + gunicorn ──── [db] PostgreSQL + pgvector
   │                               ▲
   │  PDF faylni saqlaydi,         │  bo'laklar va vektorlar
   │  holat = Navbatda             │
   ▼                               │
[worker]  python manage.py run_worker ─┘
          (PDF'ni o'qiydi → bo'laklaydi → vektorga aylantiradi)
```

Qidiruvda so'rov ham vektorga aylantiriladi va pgvector kosinus masofa bo'yicha eng yaqin 10 bo'lakni topadi.

## Tanlangan yondashuv va nima uchun

- **Semantik qidiruv (embedding):** oddiy so'z qidiruvi faqat aynan shu so'zni topadi. Embedding "olov chiqsa" so'roviga "Yong'in sodir bo'lganda" sahifasini topa oladi.
- **`BAAI/bge-m3`:** ko'p tilli, o'zbek tilini tushunadi, bepul, lokal, CPU'da ishlaydi. `multilingual-e5-base` dan og'irroq, lekin o'zbekcha so'rovlarda ancha aniqroq (pastdagi taqqoslashga qarang).
- **pgvector:** vektor va oddiy ma'lumot bitta bazada, alohida vektor baza kerak emas.
- **Sahifa bo'yicha bo'laklash + overlap:** sahifa raqami doim aniq bo'ladi, bo'laklar ustma-ust tushgani uchun gap ma'nosi uzilmaydi.
- **Normalizatsiya:** `o'`, `o‘`, `` o` `` va `oʻ` bitta ko'rinishga keltiriladi, shunda hujjat va so'rov bir xil yoziladi.
- **Oddiy worker (Celery emas):** 3 soniyada bazani tekshiradigan sikl yetarli, Redis kerak emas.
- **OCR:** sahifada 20 belgidan kam matn bo'lsa, Tesseract (`uzb`, `uzb_cyrl`, `rus`) o'qiydi.

## O'xshashlik foizi qanday hisoblanadi

`foiz = (1 − kosinus masofa) × 100`

Bu mutlaq "to'g'rilik" emas. Sinovda to'g'ri natijalar 50–67%, mavzuga aloqasiz so'rovlarning eng yuqori
natijasi 29–47% chiqdi. Belgi rangi: 60% dan yuqori yashil, 50–60% sariq, qolgani kulrang.
Chegaralar shu kichik sinovdan olingan, boshqa model yoki hujjatlarda qayta sozlash kerak bo'lishi mumkin.

## Sinov natijalari

Sinov `docs/namuna/` dagi 7 ta hujjatda o'tkazilgan (6 tasi matnli, 1 tasi skan).
Bular sinov uchun **o'ylab topilgan** qisqa hujjatlar (jami 20 sahifa), haqiqiy hujjatlarda natija boshqacha bo'lishi mumkin.

![Bosh sahifa](docs/screenshots/0.png)

| # | So'rov | Top natija | Foiz | To'g'rimi |
|---|---|---|---|---|
| 1 | ish haqi qanday hisoblanadi | mehnat_haqi_nizomi, 1-sahifa | 60.8 | Ha, sinonim (ish haqi → maosh) |
| 2 | olov chiqsa nima qilish kerak | yongin_xavfsizligi, 1-sahifa | 65.0 | Ha, sinonim (olov → yong'in, alanga) |
| 3 | tunda ishlaganga qo'shimcha pul beriladimi | mehnat_haqi_nizomi, 2-sahifa | 67.3 | Ha, sinonim (tunda → tungi smena) |
| 4 | shubhali elektron xat kelsa nima qilaman | axborot_xavfsizligi, 3-sahifa | 57.3 | Ha |
| 5 | tushlik soat nechada | ichki_tartib_qoidalari, 1-sahifa | 50.8 | Ha |

![1](docs/screenshots/1.png)
![2](docs/screenshots/2.png)
![3](docs/screenshots/3.png)
![4](docs/screenshots/4.png)
![5](docs/screenshots/5.png)

### Model taqqoslash

10 ta so'rovda o'lchov:

| Model | To'g'ri sahifa 1-o'rinda | Birinchi uchlikda |
|---|---|---|
| `multilingual-e5-base` | 4/10 | 6/10 |
| `BAAI/bge-m3` (hozirgi) | 8/10 | 10/10 |

Shu sababli SDD'dagi boshlang'ich `e5-base` o'rniga `bge-m3` tanlandi.

### Modelni almashtirish

`.env` ga yozing (masalan, yengilroq model uchun):

```
EMBEDDING_MODEL=intfloat/multilingual-e5-base
EMBEDDING_DIMENSIONS=768
```

Vektor o'lchami o'zgargani uchun baza qaytadan yaratiladi. **Yuklangan hujjatlar o'chadi**, ularni qayta yuklaysiz:

```sh
docker compose down -v
docker compose up -d --build
```

## Cheklovlar va yaxshilash yo'llari

- Yaqin mavzudagi sahifalar o'rin almashishi mumkin → reranker (cross-encoder) qo'shish.
- `bge-m3` og'ir: `web` va `worker` har biri modelni xotiraga alohida yuklaydi.
- Kirill alifbosidagi hujjat va lotincha so'rov: model qisman tushunadi → transliteratsiya.
- Juda qisqa so'rovlar (1 so'z) kuchsizroq → gibrid qidiruv (PostgreSQL full-text + vektor).
- Jadval va formulalar matni buzilib chiqadi.
- Sifatsiz skanlarda OCR xato qiladi.
- Hujjatlar ko'paysa: HNSW indeks, Celery, media fayllar uchun nginx.
- Login yo'q: sahifaga kira olgan har kim fayl yuklay va o'chira oladi. Ochiq internetga qo'yishdan oldin himoyalang.

## Loyiha tuzilmasi

```
config/              Django sozlamalari
search/
  models.py          Document, Chunk
  text_utils.py      normalizatsiya, bo'laklash, so'zlarni ajratish
  pdf_utils.py       PDF o'qish va OCR
  embeddings.py      model
  processing.py      bitta PDF'ni qayta ishlash
  searching.py       qidiruv
  views.py           sahifa, yuklash, o'chirish, holat
  management/commands/   run_worker, download_model
docs/                namuna PDF'lar va skrinshotlar
Dockerfile, docker-compose.yml
```
