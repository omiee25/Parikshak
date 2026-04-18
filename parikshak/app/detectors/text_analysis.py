import re
from collections import Counter
from typing import List

from rapidfuzz.distance import Levenshtein

from app.schemas import ModuleScore, OCRRegion, RegionFlag
from app.utils.text_patterns import DATE_REGEX, PAN_REGEX, dominant_date_delimiter


def analyze_text(regions: List[OCRRegion]) -> ModuleScore:
    reasons: List[str] = []
    findings: List[RegionFlag] = []
    texts = [region.text for region in regions if region.text]
    joined_text = " ".join(texts)
    tokens = re.findall(r"[A-Za-z]{3,}", joined_text)
    uppercase_lines = [token for token in texts if token.isupper() and len(token) > 4]

    delimiter = dominant_date_delimiter(texts)
    date_matches = DATE_REGEX.findall(joined_text)
    if date_matches and delimiter == "mixed":
        reasons.append("Multiple date formats appear in the same document.")
        findings.append(
            RegionFlag(
                label="Mixed date formats",
                severity="medium",
                score=0.58,
                page=regions[0].page if regions else 0,
                bbox=regions[0].bbox if regions else None,
                reason="Dates use inconsistent separators and formatting, which can indicate manual edits.",
                module="text_analysis",
                metadata={"pattern": "date"},
            )
        )

    for region in regions:
        text = region.text
        if any(char.isdigit() for char in text) and any(char.isalpha() for char in text):
            if "aadhaar" in joined_text.lower() and len(re.findall(r"\d", text)) >= 10 and not re.fullmatch(r"[\d\s]{12,14}", text):
                reasons.append("Possible Aadhaar formatting anomaly detected.")
                findings.append(
                    RegionFlag(
                        label="Identifier format mismatch",
                        severity="high",
                        score=0.72,
                        page=region.page,
                        bbox=region.bbox,
                        reason="Numeric identifier contains inconsistent grouping or unexpected characters.",
                        module="text_analysis",
                        metadata={"text": text},
                    )
                )
            if "pan" in joined_text.lower() and len(text) >= 10 and not PAN_REGEX.fullmatch(text.replace(" ", "")):
                reasons.append("PAN-style identifier does not match expected format.")
                findings.append(
                    RegionFlag(
                        label="PAN pattern mismatch",
                        severity="medium",
                        score=0.65,
                        page=region.page,
                        bbox=region.bbox,
                        reason="PAN identifiers should follow the `AAAAA9999A` structure.",
                        module="text_analysis",
                        metadata={"text": text},
                    )
                )

        letters_only = re.sub(r"[^A-Za-z]", "", text)
        if len(letters_only) >= 8 and Levenshtein.distance(letters_only.lower(), letters_only.lower().title().lower()) > 2 and region.source == "easyocr":
            findings.append(
                RegionFlag(
                    label="Spelling anomaly",
                    severity="low",
                    score=0.38,
                    page=region.page,
                    bbox=region.bbox,
                    reason="The text pattern looks unusual compared with common name/title casing.",
                    module="text_analysis",
                    metadata={"text": text},
                )
            )

    duplicate_counter = Counter(uppercase_lines)
    if any(count == 1 and len(text.split()) <= 2 for text, count in duplicate_counter.items()):
        reasons.append("Headline-style text varies in capitalization across fields.")

    raw_score = min(1.0, sum(flag.score for flag in findings) / max(len(regions), 8) * 3.6 + (0.12 if reasons else 0.0))
    if not reasons and not findings:
        reasons.append("Structured text patterns appear internally consistent.")
    return ModuleScore(raw_score=raw_score, weighted_score=0.0, reasons=reasons, findings=findings)
