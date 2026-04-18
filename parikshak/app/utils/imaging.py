import base64
import io
from typing import Iterable, List, Optional

import cv2
import numpy as np
from PIL import Image, ImageDraw

from app.schemas import BoundingBox, RegionFlag


def pil_to_cv(image: Image.Image) -> np.ndarray:
    return cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2BGR)


def cv_to_pil(image: np.ndarray) -> Image.Image:
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


def preprocess_image(image: Image.Image) -> Image.Image:
    img = pil_to_cv(image)
    target_width = 1400
    if img.shape[1] > target_width:
        ratio = target_width / img.shape[1]
        img = cv2.resize(img, (target_width, int(img.shape[0] * ratio)), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.fastNlMeansDenoising(gray, h=9)
    normalized = cv2.equalizeHist(denoised)
    balanced = cv2.convertScaleAbs(normalized, alpha=1.15, beta=8)
    sharpened = cv2.GaussianBlur(balanced, (0, 0), 1.2)
    combined = cv2.addWeighted(balanced, 1.5, sharpened, -0.5, 0)
    return Image.fromarray(combined)


def image_to_base64(image: Image.Image, format_hint: str = "PNG") -> str:
    buffer = io.BytesIO()
    image.save(buffer, format=format_hint)
    return f"data:image/{format_hint.lower()};base64," + base64.b64encode(buffer.getvalue()).decode("utf-8")


def bbox_from_points(points: Iterable[int]) -> BoundingBox:
    x1, y1, x2, y2 = points
    return BoundingBox(x1=int(x1), y1=int(y1), x2=int(x2), y2=int(y2))


def clamp_bbox(bbox: BoundingBox, width: int, height: int) -> BoundingBox:
    return BoundingBox(
        x1=max(0, min(width - 1, bbox.x1)),
        y1=max(0, min(height - 1, bbox.y1)),
        x2=max(0, min(width - 1, bbox.x2)),
        y2=max(0, min(height - 1, bbox.y2)),
    )


def draw_flags(image: Image.Image, flags: List[RegionFlag], page_number: int) -> Image.Image:
    canvas = image.convert("RGB").copy()
    draw = ImageDraw.Draw(canvas)
    for flag in flags:
        if flag.page != page_number or flag.bbox is None:
            continue
        color = (220, 53, 69) if flag.score >= 0.5 else (255, 193, 7)
        bbox = flag.bbox
        draw.rectangle([bbox.x1, bbox.y1, bbox.x2, bbox.y2], outline=color, width=4)
        draw.rectangle([bbox.x1, max(0, bbox.y1 - 22), min(canvas.width, bbox.x1 + 240), bbox.y1], fill=color)
        draw.text((bbox.x1 + 6, max(0, bbox.y1 - 18)), flag.label[:28], fill=(255, 255, 255))
    return canvas


def build_heatmap(image: Image.Image, flags: List[RegionFlag], page_number: int) -> Image.Image:
    base = pil_to_cv(image)
    heat = np.zeros((base.shape[0], base.shape[1]), dtype=np.float32)
    for flag in flags:
        if flag.page != page_number or flag.bbox is None:
            continue
        bbox = clamp_bbox(flag.bbox, base.shape[1], base.shape[0])
        heat[bbox.y1:bbox.y2, bbox.x1:bbox.x2] += flag.score * 255
    heat = np.clip(heat, 0, 255).astype(np.uint8)
    colored = cv2.applyColorMap(heat, cv2.COLORMAP_JET)
    blended = cv2.addWeighted(base, 0.7, colored, 0.45, 0)
    return cv_to_pil(blended)
