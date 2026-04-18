from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
OUTPUT_DIR = DATA_DIR / "outputs"
SAMPLE_DIR = BASE_DIR / "samples" / "generated"
STATIC_DIR = BASE_DIR / "app" / "web" / "static"
TEMPLATE_DIR = BASE_DIR / "app" / "web" / "templates"

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg"}
SUPPORTED_LANGUAGES = ["en", "hi", "mr"]

MODULE_WEIGHTS = {
    "text_analysis": 0.28,
    "font_style_analysis": 0.2,
    "layout_analysis": 0.22,
    "image_forensics": 0.3,
}


for directory in [DATA_DIR, UPLOAD_DIR, OUTPUT_DIR, SAMPLE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)
