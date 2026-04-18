from typing import List

import cv2
import numpy as np
from PIL import Image

from app.schemas import ModuleScore, OCRRegion, RegionFlag
from app.utils.imaging import pil_to_cv


def _region_metrics(image: np.ndarray, region: OCRRegion) -> dict:
    bbox = region.bbox
    crop = image[max(0, bbox.y1):bbox.y2, max(0, bbox.x1):bbox.x2]
    if crop.size == 0:
        return {"thickness": 0.0, "size": 0.0, "spacing": 0.0}
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    density = float(binary.mean() / 255.0)
    size = float((bbox.y2 - bbox.y1) * (bbox.x2 - bbox.x1))
    projection = binary.sum(axis=0) / 255.0
    whitespace = float(np.mean(projection == 0))
    return {"thickness": density, "size": size, "spacing": whitespace}


def analyze_font_style(image: Image.Image, regions: List[OCRRegion]) -> ModuleScore:
    reasons: List[str] = []
    findings: List[RegionFlag] = []
    cv_image = pil_to_cv(image.convert("RGB"))
    meaningful = [region for region in regions if len(region.text.strip()) >= 2]
    metrics = [_region_metrics(cv_image, region) for region in meaningful]
    if not metrics:
        return ModuleScore(
            raw_score=0.0,
            weighted_score=0.0,
            reasons=["No OCR regions were available for font analysis."],
            findings=[],
        )

    thickness_values = np.array([metric["thickness"] for metric in metrics])
    size_values = np.array([metric["size"] for metric in metrics])
    spacing_values = np.array([metric["spacing"] for metric in metrics])

    thickness_mean = float(thickness_values.mean())
    size_mean = float(size_values.mean()) if size_values.size else 0.0
    spacing_mean = float(spacing_values.mean()) if spacing_values.size else 0.0

    for region, metric in zip(meaningful, metrics):
        thickness_delta = abs(metric["thickness"] - thickness_mean)
        size_delta = abs(metric["size"] - size_mean) / max(size_mean, 1.0)
        spacing_delta = abs(metric["spacing"] - spacing_mean)
        score = min(1.0, thickness_delta * 1.9 + size_delta * 0.8 + spacing_delta * 1.4)
        if score >= 0.45:
            reasons.append(f"Font-style variation detected near '{region.text[:20]}'.")
            findings.append(
                RegionFlag(
                    label="Font mismatch",
                    severity="high" if score > 0.7 else "medium",
                    score=score,
                    page=region.page,
                    bbox=region.bbox,
                    reason="Character thickness, text box size, or spacing differs from the dominant style on the page.",
                    module="font_style_analysis",
                    metadata={"text": region.text[:30]},
                )
            )

    raw_score = min(1.0, sum(flag.score for flag in findings) / max(len(meaningful), 10) * 2.8)
    if not findings:
        reasons.append("Font style is broadly consistent across extracted text regions.")
    return ModuleScore(raw_score=raw_score, weighted_score=0.0, reasons=reasons[:8], findings=findings)
