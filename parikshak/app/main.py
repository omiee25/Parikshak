from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import STATIC_DIR, TEMPLATE_DIR
from app.services.pipeline import analyze_document
from app.utils.file_io import save_upload


app = FastAPI(
    title="Parikshak",
    description="Explainable AI based document forgery detection prototype.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
async def health():
    return {"status": "ok", "service": "Parikshak"}


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...), languages: str = Form("en,hi,mr")):
    try:
        upload_path = save_upload(file)
        selected_languages = [item.strip() for item in languages.split(",") if item.strip()]
        result = analyze_document(upload_path, selected_languages)
        return JSONResponse(result.model_dump())
    except Exception as exc:  # pragma: no cover - runtime surfacing for demo
        return JSONResponse({"error": str(exc)}, status_code=400)
