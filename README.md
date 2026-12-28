# Smart Couple Finance & Travel Planner App

Aplikasi web kolaboratif untuk pasangan dalam mencatat keuangan bersama, menghitung *split bill*, memindai struk belanja (OCR), memantau *Tabungan Impian*, serta merencanakan *itinerary* dan *budget* perjalanan.

## Tech Stack
- **Backend**: Python, FastAPI, SQLAlchemy (SQLite), Pydantic v2
- **Data & Analytics**: Pandas
- **OCR (Modular)**: Pillow & `pytesseract` (dilengkapi mode *placeholder* jika binary Tesseract belum terpasang)
- **Frontend**: Jinja2 Templates + HTML/CSS/JS modular (siap di-*upgrade* ke Next.js melalui CORS & `/api/*`)
- **Testing**: Pytest + HTTPX

---

## Struktur Folder

```text
Smart_Couple_Finance_&_Travel_Planner_App/
├── backend/
│   └── app/
│       ├── main.py              # Entry point FastAPI, CORS, static/templates & router
│       ├── database.py          # Konfigurasi SQLite & SQLAlchemy session
│       ├── models/              # ORM models: user.py, transaction.py, trip.py, budget.py
│       ├── schemas/             # Pydantic schemas: finance.py, travel.py, ocr.py
│       ├── routes/              # Endpoint terpisah: finance.py, travel.py, ocr.py
│       └── services/            # Business logic: finance_service.py, split_bill.py, travel_service.py, ocr_service.py
├── frontend/
│   ├── templates/               # base.html, dashboard.html, transactions.html, travel.html
│   └── static/                  # css/style.css & js/{api,dashboard,transactions,travel}.js
├── tests/                       # Unit & API tests dengan pytest
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Cara Setup & Menjalankan Lokal

### 1. Clone & Buat Virtual Environment
```bash
git clone <url-repo-github-anda>
cd Smart_Couple_Finance_&_Travel_Planner_App

# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install Dependencies & Konfigurasi `.env`
```bash
pip install -r requirements.txt
cp .env.example .env   # Di Windows PowerShell: Copy-Item .env.example .env
```
*(Opsional)* Jika ingin mengaktifkan OCR asli, pasang **Tesseract OCR** di OS Anda lalu atur `TESSERACT_CMD` di `.env`. Jika belum dipasang, endpoint `/api/ocr/scan-receipt` otomatis berjalan dalam mode simulasi (*placeholder*).

### 3. Jalankan Server Lokal (Uvicorn)
```bash
uvicorn backend.app.main:app --reload
```
Buka browser:
- **Dashboard Web**: http://127.0.0.1:8000/
- **Transaksi & OCR**: http://127.0.0.1:8000/transactions
- **Travel Planner**: http://127.0.0.1:8000/travel
- **Swagger API Docs**: http://127.0.0.1:8000/docs

### 4. Jalankan Unit Test (Pytest)
```bash
pytest -v
```

---

## Aturan Kolaborasi GitHub (2 Developer)

Struktur folder sengaja dipisah per domain (`finance`, `travel`, `ocr`) agar kedua developer jarang menyentuh file yang sama.

### Pembagian Modul yang Disarankan
- **Developer A**: Fokus di modul **Finance & Split Bill** (`models/transaction.py`, `models/budget.py`, `schemas/finance.py`, `services/finance_service.py`, `services/split_bill.py`, `routes/finance.py`, `dashboard.js`).
- **Developer B**: Fokus di modul **Travel Planner & OCR** (`models/trip.py`, `schemas/travel.py`, `schemas/ocr.py`, `services/travel_service.py`, `services/ocr_service.py`, `routes/travel.py`, `routes/ocr.py`, `travel.js`).

### Aturan Branching & Pull Request
1. **Jangan push langsung ke `main`**. Lindungi branch `main` di GitHub.
2. Buat branch baru per fitur dari `main` terbaru:
   - `feat/finance-split-bill`
   - `feat/travel-itinerary`
   - `feat/ocr-opencv-parser`
   - `fix/summary-pandas-filter`
3. Gunakan commit message yang jelas (Conventional Commits): `feat: ...`, `fix: ...`, `test: ...`, `docs: ...`.
4. Sebelum membuat **Pull Request (PR)** ke `main`:
   - `git pull origin main` dan selesaikan konflik di lokal jika ada.
   - Pastikan seluruh test lulus: `pytest -v`.
5. Minta partner melakukan **Code Review** minimal 1 approval sebelum *merge* ke `main`.
