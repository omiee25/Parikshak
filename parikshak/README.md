# Parikshak

Parikshak is a demo-ready Explainable AI document forgery detection system built for college admissions, scholarship verification, and government document validation workflows.

## What it does

- Accepts `PDF`, `JPG`, `JPEG`, and `PNG` uploads
- Converts PDF pages to images for page-wise inspection
- Preprocesses pages for stronger OCR quality
- Runs hybrid detection using:
  - OCR fusion with Tesseract and EasyOCR
  - Text pattern checks
  - Font/style consistency checks
  - Layout alignment analysis
  - Error Level Analysis based image forensics
- Produces officer-friendly explainability:
  - Forgery confidence score
  - Human-readable reasons
  - Suspicious region cards
  - Highlight overlays
  - ELA view
  - Heatmap view

## Folder structure

```text
parikshak/
├── app/
│   ├── config.py
│   ├── main.py
│   ├── schemas.py
│   ├── detectors/
│   │   ├── explainability.py
│   │   ├── font_analysis.py
│   │   ├── fusion.py
│   │   ├── image_forensics.py
│   │   ├── layout_analysis.py
│   │   ├── ocr_engine.py
│   │   └── text_analysis.py
│   ├── services/
│   │   └── pipeline.py
│   ├── utils/
│   │   ├── file_io.py
│   │   ├── imaging.py
│   │   └── text_patterns.py
│   └── web/
│       ├── static/
│       │   ├── app.js
│       │   └── styles.css
│       └── templates/
│           └── index.html
├── data/
│   ├── outputs/
│   └── uploads/
├── samples/
│   ├── generate_samples.py
│   └── generated/
├── requirements.txt
└── README.md
```

## Architecture

1. `Input handling`
   - Uploads are saved locally.
   - PDF files are rasterized page by page using `PyMuPDF`.

2. `Preprocessing`
   - Resize
   - Denoise
   - Grayscale conversion
   - Contrast enhancement
   - Brightness normalization

3. `OCR`
   - Tesseract extracts detailed text boxes
   - EasyOCR provides a second OCR stream for robustness
   - Supported language list: `en`, `hi`, `mr`

4. `Forgery detection modules`
   - `text_analysis.py`: regex checks, format mismatch detection, spelling anomalies
   - `font_analysis.py`: thickness, size, spacing variation
   - `layout_analysis.py`: alignment and spacing irregularities
   - `image_forensics.py`: ELA-based anomaly detection for edited regions

5. `Feature fusion`
   - Adjustable module weights live in [app/config.py](C:/Users/Om/Documents/Codex/2026-04-18-you-are-an-expert-ai-engineer/parikshak/app/config.py)

6. `Explainability`
   - Each suspicious region includes:
     - label
     - severity
     - module
     - confidence
     - officer-friendly reason

## API endpoints

- `GET /` - officer dashboard UI
- `GET /health` - service health check
- `POST /api/analyze` - analyze uploaded document

### `POST /api/analyze`

Form fields:

- `file`: PDF or image
- `languages`: comma-separated OCR languages, for example `en,hi,mr`

Response includes:

- `confidence_score`
- `verdict`
- `module_scores`
- `reasons`
- `suspicious_regions`
- `page_artifacts`
- `extracted_text`

## Run locally

### 1. Create and activate a virtual environment

```powershell
cd C:\Users\Om\Documents\Codex\2026-04-18-you-are-an-expert-ai-engineer\parikshak
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install Python dependencies

```powershell
pip install -r requirements.txt
```

### 3. Install OCR engines

- Install Tesseract OCR and ensure `tesseract.exe` is in your `PATH`
- Install language packs for:
  - English
  - Hindi
  - Marathi

If Tesseract is installed in a non-default path, set:

```powershell
$env:TESSDATA_PREFIX="C:\Program Files\Tesseract-OCR\tessdata"
```

### 4. Generate sample documents

```powershell
python samples\generate_samples.py
```

### 5. Start the app

```powershell
uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Demo test cases

After running `python samples\generate_samples.py`, use:

- [samples/generated/genuine_certificate.png](C:/Users/Om/Documents/Codex/2026-04-18-you-are-an-expert-ai-engineer/parikshak/samples/generated/genuine_certificate.png)
- [samples/generated/forged_certificate.png](C:/Users/Om/Documents/Codex/2026-04-18-you-are-an-expert-ai-engineer/parikshak/samples/generated/forged_certificate.png)
- [samples/generated/verification_bundle.pdf](C:/Users/Om/Documents/Codex/2026-04-18-you-are-an-expert-ai-engineer/parikshak/samples/generated/verification_bundle.pdf)

Suggested demos:

1. Genuine scholarship certificate with consistent typography and layout
2. Forged scholarship certificate with altered name, modified date format, pasted stamp, and replaced signature
3. Multilingual ID or admission form in English plus Hindi/Marathi
4. PDF upload containing multiple pages

## Notes for hackathon presentation

- The prototype is intentionally explainable-first rather than black-box-first.
- Detection weights can be tuned quickly for different document classes.
- The frontend supports toggling between:
  - Original page
  - Highlighted output
  - ELA image
  - Suspicion heatmap

## Optional next upgrades

- Add reference document comparison for a known genuine template
- Train a lightweight classifier on region patches for stamp/signature authenticity
- Persist analysis history in SQLite or PostgreSQL
- Add role-based login for verification officers
