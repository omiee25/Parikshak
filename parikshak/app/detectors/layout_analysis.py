from typing import List

import numpy as np

from app.schemas import ModuleScore, OCRRegion, RegionFlag


def analyze_layout(regions: List[OCRRegion]) -> ModuleScore:
    reasons: List[str] = []
    findings: List[RegionFlag] = []
    if len(regions) < 4:
        return ModuleScore(
            raw_score=0.0,
            weighted_score=0.0,
            reasons=["Not enough OCR regions for layout analysis."],
            findings=[],
        )

    grouped_by_page = {}
    for region in regions:
        grouped_by_page.setdefault(region.page, []).append(region)

    for page, page_regions in grouped_by_page.items():
        sorted_regions = sorted(page_regions, key=lambda item: (item.bbox.y1, item.bbox.x1))
        left_edges = np.array([region.bbox.x1 for region in sorted_regions], dtype=float)
        heights = np.array([region.bbox.y2 - region.bbox.y1 for region in sorted_regions], dtype=float)
        line_gaps = np.diff([region.bbox.y1 for region in sorted_regions])

        left_std = float(left_edges.std()) if left_edges.size else 0.0
        height_std = float(heights.std() / max(heights.mean(), 1.0)) if heights.size else 0.0
        gap_std = float(line_gaps.std() / max(line_gaps.mean(), 1.0)) if line_gaps.size else 0.0

        for region in sorted_regions:
            local_score = 0.0
            if abs(region.bbox.x1 - left_edges.mean()) > max(40, left_std * 1.5):
                local_score += 0.4
            if abs((region.bbox.y2 - region.bbox.y1) - heights.mean()) > max(18, heights.std() * 1.5):
                local_score += 0.25
            if len(region.text.strip()) <= 2:
                continue
            if local_score >= 0.45:
                findings.append(
                    RegionFlag(
                        label="Layout displacement",
                        severity="medium",
                        score=min(1.0, local_score + gap_std * 0.2),
                        page=page,
                        bbox=region.bbox,
                        reason="This text block appears shifted relative to nearby content.",
                        module="layout_analysis",
                        metadata={"text": region.text[:28]},
                    )
                )
        if gap_std > 0.55:
            reasons.append(f"Page {page + 1} has irregular vertical spacing between text rows.")
        if left_std > 60:
            reasons.append(f"Page {page + 1} shows unusual left-edge alignment variation.")
        if height_std > 0.45:
            reasons.append(f"Page {page + 1} contains inconsistent text block heights.")

    raw_score = min(1.0, sum(flag.score for flag in findings) / max(len(regions), 10) * 3.2 + min(0.2, len(reasons) * 0.05))
    if not findings and not reasons:
        reasons.append("Document layout appears stable and aligned.")
    return ModuleScore(raw_score=raw_score, weighted_score=0.0, reasons=reasons[:8], findings=findings)
