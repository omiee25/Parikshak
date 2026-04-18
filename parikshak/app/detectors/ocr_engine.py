from functools import lru_cache
from typing import List, Optional

import numpy as np
import pytesseract
from PIL import Image
from pytesseract import TesseractError, TesseractNotFoundError

from app.schemas import OCRRegion
from app.utils.imaging import bbox_from_points

try:
    import easyocr
except Exception:  # pragma: no cover - optional import safety
    easyocr = None


def _tesseract_regions(image: Image.Image, languages: List[str], page_number: int) -> List[OCRRegion]:
    lang_map = {"en": "eng", "hi": "hin", "mr": "mar"}
    language_code = "+".join([lang_map.get(lang, "eng") for lang in languages]) or "eng"
    try:
        data = pytesseract.image_to_data(image, lang=language_code, output_type=pytesseract.Output.DICT)
    except (TesseractNotFoundError, TesseractError):
        return []
    regions: List[OCRRegion] = []
    total = len(data.get("text", []))
    for index in range(total):
        text = (data["text"][index] or "").strip()
        conf = float(data["conf"][index]) if str(data["conf"][index]).strip() not in {"", "-1"} else 0.0
        if not text:
            continue
        left = int(data["left"][index])
        top = int(data["top"][index])
        width = int(data["width"][index])
        height = int(data["height"][index])
        regions.append(
            OCRRegion(
                text=text,
                confidence=max(0.0, min(conf / 100.0, 1.0)),
                bbox=bbox_from_points((left, top, left + width, top + height)),
                source="tesseract",
                page=page_number,
            )
        )
    return regions


@lru_cache(maxsize=4)
def _get_easyocr_reader(language_key: tuple):
    if easyocr is None:
        return None
    return easyocr.Reader(list(language_key), gpu=False)


def _easyocr_regions(image: Image.Image, languages: List[str], page_number: int) -> List[OCRRegion]:
    if easyocr is None:
        return []
    reader_languages = [lang for lang in languages if lang in {"en", "hi", "mr"}] or ["en"]
    try:
        reader = _get_easyocr_reader(tuple(sorted(set(reader_languages))))
    except Exception:
        reader = _get_easyocr_reader(("en",))
    if reader is None:
        return []
    try:
        results = reader.readtext(np.array(image))
    except Exception:
        return []
    regions: List[OCRRegion] = []
    for box, text, confidence in results:
        xs = [point[0] for point in box]
        ys = [point[1] for point in box]
        regions.append(
            OCRRegion(
                text=text.strip(),
                confidence=float(confidence),
                bbox=bbox_from_points((min(xs), min(ys), max(xs), max(ys))),
                source="easyocr",
                page=page_number,
            )
        )
    return [region for region in regions if region.text]


def extract_regions(image: Image.Image, languages: Optional[List[str]] = None, page_number: int = 0) -> List[OCRRegion]:
    languages = languages or ["en"]
    tesseract_regions = _tesseract_regions(image, languages, page_number)
    easyocr_regions = _easyocr_regions(image, languages, page_number)
    combined = tesseract_regions + easyocr_regions
    return sorted(combined, key=lambda region: (region.page, region.bbox.y1, region.bbox.x1))
