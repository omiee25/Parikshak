from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x1: int
    y1: int
    x2: int
    y2: int


class OCRRegion(BaseModel):
    text: str
    confidence: float = 0.0
    bbox: BoundingBox
    source: str
    page: int = 0


class RegionFlag(BaseModel):
    label: str
    severity: str
    score: float = Field(ge=0.0, le=1.0)
    page: int = 0
    bbox: Optional[BoundingBox] = None
    reason: str
    module: str
    metadata: Dict[str, str] = Field(default_factory=dict)


class ModuleScore(BaseModel):
    raw_score: float = Field(ge=0.0, le=1.0)
    weighted_score: float = Field(ge=0.0, le=1.0)
    reasons: List[str]
    findings: List[RegionFlag]


class PageArtifact(BaseModel):
    original_image: str
    processed_image: str
    highlighted_image: str
    ela_image: str
    heatmap_image: str


class AnalysisResponse(BaseModel):
    document_name: str
    document_type: str
    extracted_text: str
    languages: List[str]
    confidence_score: float
    verdict: str
    explanation_summary: str
    module_scores: Dict[str, ModuleScore]
    reasons: List[str]
    suspicious_regions: List[RegionFlag]
    page_artifacts: List[PageArtifact]
