from typing import Dict, List

from app.schemas import ModuleScore, RegionFlag


def build_reason_list(module_scores: Dict[str, ModuleScore]) -> List[str]:
    reasons: List[str] = []
    for module_name, module_score in module_scores.items():
        if module_score.raw_score >= 0.2:
            for reason in module_score.reasons:
                reasons.append(f"{module_name.replace('_', ' ').title()}: {reason}")
    return reasons[:12] or ["No strong forgery indicators were detected."]


def build_summary(confidence_score: float, reasons: List[str]) -> str:
    if confidence_score >= 75:
        prefix = "High forgery risk."
    elif confidence_score >= 45:
        prefix = "Moderate forgery risk."
    else:
        prefix = "Low forgery risk."
    top_reason = reasons[0] if reasons else "No strong anomalies were found."
    return f"{prefix} Primary observation: {top_reason}"


def flatten_findings(module_scores: Dict[str, ModuleScore]) -> List[RegionFlag]:
    findings: List[RegionFlag] = []
    for score in module_scores.values():
        findings.extend(score.findings)
    return sorted(findings, key=lambda item: item.score, reverse=True)
