from pathlib import Path
from typing import List

from app.detectors.explainability import build_reason_list, build_summary, flatten_findings
from app.detectors.font_analysis import analyze_font_style
from app.detectors.fusion import fuse_scores
from app.detectors.image_forensics import analyze_image_forensics
from app.detectors.layout_analysis import analyze_layout
from app.detectors.ocr_engine import extract_regions
from app.detectors.text_analysis import analyze_text
from app.schemas import AnalysisResponse, ModuleScore, OCRRegion, PageArtifact
from app.utils.file_io import load_document_images
from app.utils.imaging import build_heatmap, draw_flags, image_to_base64, preprocess_image


def analyze_document(path: Path, languages: List[str]) -> AnalysisResponse:
    document_type, pages = load_document_images(path)
    all_regions: List[OCRRegion] = []
    per_page_processed = []
    page_artifacts: List[PageArtifact] = []
    image_forensic_results = []
    font_scores = []
    font_findings = []
    font_reasons = []

    for page_number, image in enumerate(pages):
        processed = preprocess_image(image)
        per_page_processed.append((image, processed))
        page_regions = extract_regions(processed, languages=languages, page_number=page_number)
        all_regions.extend(page_regions)
        font_score = analyze_font_style(processed.convert("RGB"), page_regions)
        font_scores.append(font_score.raw_score)
        font_findings.extend(font_score.findings)
        font_reasons.extend(font_score.reasons)
        image_forensic_results.append(analyze_image_forensics(image, page_number))

    aggregated_font_score = ModuleScore(
        raw_score=sum(font_scores) / max(len(font_scores), 1) if font_scores else 0.0,
        weighted_score=0.0,
        reasons=font_reasons[:8] or ["Font style is broadly consistent across pages."],
        findings=font_findings,
    )

    forensic_findings = []
    forensic_reasons = []
    forensic_scores = []
    forensic_ela_images = []
    for forensic_score, ela_image in image_forensic_results:
        forensic_findings.extend(forensic_score.findings)
        forensic_reasons.extend(forensic_score.reasons)
        forensic_scores.append(forensic_score.raw_score)
        forensic_ela_images.append(ela_image)

    aggregated_forensics = ModuleScore(
        raw_score=sum(forensic_scores) / max(len(forensic_scores), 1) if forensic_scores else 0.0,
        weighted_score=0.0,
        reasons=forensic_reasons[:8] or ["ELA did not reveal strong localized editing signatures."],
        findings=forensic_findings,
    )

    module_scores = {
        "text_analysis": analyze_text(all_regions),
        "font_style_analysis": aggregated_font_score,
        "layout_analysis": analyze_layout(all_regions),
        "image_forensics": aggregated_forensics,
    }

    final_score, module_scores = fuse_scores(module_scores)
    suspicious_regions = flatten_findings(module_scores)
    reasons = build_reason_list(module_scores)
    explanation_summary = build_summary(final_score * 100, reasons)

    for page_number, (original, processed) in enumerate(per_page_processed):
        page_flags = [flag for flag in suspicious_regions if flag.page == page_number]
        ela_image = forensic_ela_images[page_number]
        highlighted = draw_flags(original, page_flags, page_number)
        heatmap = build_heatmap(original, suspicious_regions, page_number)
        page_artifacts.append(
            PageArtifact(
                original_image=image_to_base64(original),
                processed_image=image_to_base64(processed.convert("RGB")),
                highlighted_image=image_to_base64(highlighted),
                ela_image=image_to_base64(ela_image),
                heatmap_image=image_to_base64(heatmap),
            )
        )

    extracted_text = "\n".join(region.text for region in all_regions)
    confidence_percent = round(final_score * 100, 2)
    verdict = "Likely Forged" if confidence_percent >= 60 else "Needs Review" if confidence_percent >= 35 else "Likely Genuine"

    return AnalysisResponse(
        document_name=path.name,
        document_type=document_type,
        extracted_text=extracted_text,
        languages=languages,
        confidence_score=confidence_percent,
        verdict=verdict,
        explanation_summary=explanation_summary,
        module_scores=module_scores,
        reasons=reasons,
        suspicious_regions=suspicious_regions,
        page_artifacts=page_artifacts,
    )
