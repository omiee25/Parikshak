from typing import Dict, Tuple

from app.config import MODULE_WEIGHTS
from app.schemas import ModuleScore


def fuse_scores(module_scores: Dict[str, ModuleScore]) -> Tuple[float, Dict[str, ModuleScore]]:
    total = 0.0
    for module_name, module_score in module_scores.items():
        weight = MODULE_WEIGHTS.get(module_name, 0.0)
        module_score.weighted_score = round(module_score.raw_score * weight, 4)
        total += module_score.weighted_score
    return min(1.0, total), module_scores
