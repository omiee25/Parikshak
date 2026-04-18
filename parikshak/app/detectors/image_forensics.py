from typing import List, Tuple

import cv2
import numpy as np
from PIL import Image

from app.schemas import ModuleScore, RegionFlag
from app.utils.imaging import bbox_from_points, cv_to_pil, pil_to_cv


def error_level_analysis(image: Image.Image, quality: int = 92) -> Tuple[Image.Image, np.ndarray]:
    temp_buffer = cv2.imencode(".jpg", pil_to_cv(image), [int(cv2.IMWRITE_JPEG_QUALITY), quality])[1]
    recompressed = cv2.imdecode(temp_buffer, cv2.IMREAD_COLOR)
    original = pil_to_cv(image)
    diff = cv2.absdiff(original, recompressed)
    gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    amplified = cv2.normalize(gray, None, 0, 255, cv2.NORM_MINMAX)
    ela_vis = cv2.applyColorMap(amplified, cv2.COLORMAP_HOT)
    return cv_to_pil(ela_vis), amplified


def analyze_image_forensics(image: Image.Image, page_number: int) -> Tuple[ModuleScore, Image.Image]:
    reasons: List[str] = []
    findings: List[RegionFlag] = []
    ela_image, ela_map = error_level_analysis(image)
    blur = cv2.GaussianBlur(ela_map, (11, 11), 0)
    _, threshold = cv2.threshold(blur, 210, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for contour in contours[:12]:
        x, y, w, h = cv2.boundingRect(contour)
        area = w * h
        if area < 1500:
            continue
        local_score = min(1.0, 0.35 + area / max(image.width * image.height * 0.18, 1))
        findings.append(
            RegionFlag(
                label="ELA anomaly",
                severity="high" if local_score > 0.72 else "medium",
                score=local_score,
                page=page_number,
                bbox=bbox_from_points((x, y, x + w, y + h)),
                reason="This region shows unusually high compression error, which can happen after local editing or pasted content.",
                module="image_forensics",
                metadata={"area": str(area)},
            )
        )

    if findings:
        reasons.append("Error Level Analysis found localized compression anomalies.")
    else:
        reasons.append("ELA did not reveal strong localized editing signatures.")

    raw_score = min(1.0, sum(flag.score for flag in findings) / max(len(findings), 1) * 0.42)
    return ModuleScore(raw_score=raw_score, weighted_score=0.0, reasons=reasons, findings=findings), ela_image
