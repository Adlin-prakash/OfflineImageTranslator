# Offline Image Translator

Local, privacy-friendly image text translator powered by **FastAPI**, **PaddleOCR**, **Argos Translate**, **OpenCV/Pillow**, and **React 19 + Vite + Tailwind CSS v4**. Runs OCR, text removal/inpainting, translation, and re-rendering completely offline once models are installed.

## Features

- Local OCR detection with **PaddleOCR**
- Text grouping and background text removal with **OpenCV** / **Pillow**
- Offline translation via **Argos Translate** (Japanese → English installer included)
- Translated text rendering back onto the original image
- React 19 + Vite 8 + Tailwind CSS v4 web UI with image upload, language selector, preview, and theme switching

## Project Structure

```text
OfflineImageTranslator/
├── backend/
│   ├── app/
│   │   ├── api/routes/translator.py  # FastAPI endpoints
│   │   ├── core/config.py            # Upload limits & directories
│   │   ├── services/                 # OCR, grouping, translation, editing, rendering
│   │   └── main.py                   # FastAPI app, CORS, /outputs static mount
│   ├── models/                       # Local model directory (ignored by git)
│   ├── uploads/                      # Runtime uploads (ignored by git)
│   ├── outputs/                      # Generated images (ignored by git)
│   ├── install_translation_model.py  # Downloads & installs Argos ja -> en model
│   ├── requirements.txt
│   └── run.py
└── frontend/
    ├── src/
    │   ├── components/               # Uploader, preview, language selector, header/footer
    │   ├── pages/fullpage.jsx
    │   ├── services/translatorApi.js
    │   └── theme/                    # Theme tokens & light/dark switching
    ├── package.json
    └── vite.config.js
```

## API Endpoints

- `GET /` — Health check
- `POST /api/translate-image` — Detect and translate text in an image
- `POST /api/remove-text` — Remove detected text from an image
- `POST /api/translate-image-final` — Full pipeline: OCR → translate → remove text → render translated image

Interactive docs (local dev): `http://127.0.0.1:8000/docs`

## Setup & Run

### 1. Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Install the offline translation package (one-time download):

```powershell
python install_translation_model.py
```

Start the FastAPI server:

```powershell
python run.py
```

### 2. Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` (or `http://127.0.0.1:5173`).

## Notes

- Runtime directories (`uploads/`, `outputs/`, `models/`), virtual environments (`venv/`, `adenv/`), `node_modules/`, and `dist/` are excluded by `.gitignore`.
- Uploaded image validation supports `.jpg`, `.jpeg`, `.png`, and `.webp` up to 20 MB (`backend/app/core/config.py`).
