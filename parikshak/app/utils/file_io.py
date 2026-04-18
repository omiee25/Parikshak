import io
import uuid
from pathlib import Path
from typing import List, Tuple

import fitz
from PIL import Image

from app.config import ALLOWED_EXTENSIONS, OUTPUT_DIR, UPLOAD_DIR


def validate_extension(filename: str) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix}")
    return suffix


def save_upload(upload_file) -> Path:
    suffix = validate_extension(upload_file.filename)
    target = UPLOAD_DIR / f"{uuid.uuid4().hex}{suffix}"
    with target.open("wb") as handle:
        handle.write(upload_file.file.read())
    upload_file.file.seek(0)
    return target


def load_document_images(path: Path) -> Tuple[str, List[Image.Image]]:
    if path.suffix.lower() == ".pdf":
        return "pdf", render_pdf_to_images(path)
    image = Image.open(path).convert("RGB")
    return "image", [image]


def render_pdf_to_images(path: Path) -> List[Image.Image]:
    pages: List[Image.Image] = []
    with fitz.open(path) as document:
        for page in document:
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            image = Image.open(io.BytesIO(pixmap.tobytes("png"))).convert("RGB")
            pages.append(image)
    return pages


def output_file(name: str) -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR / name
