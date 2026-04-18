import re
from dataclasses import dataclass
from typing import Iterable, List


AADHAAR_REGEX = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")
PAN_REGEX = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
DATE_REGEX = re.compile(r"\b(?:\d{2}[/-]\d{2}[/-]\d{4}|\d{4}[/-]\d{2}[/-]\d{2}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})\b")
EMAIL_REGEX = re.compile(r"\b[\w.\-]+@[\w\-]+\.[A-Za-z]{2,}\b")


@dataclass
class PatternCheck:
    label: str
    regex: re.Pattern
    example: str


PATTERN_CHECKS = [
    PatternCheck("Aadhaar", AADHAAR_REGEX, "1234 5678 9012"),
    PatternCheck("PAN", PAN_REGEX, "ABCDE1234F"),
    PatternCheck("Date", DATE_REGEX, "12/04/2026"),
    PatternCheck("Email", EMAIL_REGEX, "name@example.org"),
]


def collect_matches(text: str) -> List[str]:
    matches = []
    for item in PATTERN_CHECKS:
        found = item.regex.findall(text)
        if found:
            matches.extend(found)
    return matches


def dominant_date_delimiter(texts: Iterable[str]) -> str:
    joined = " ".join(texts)
    slash = joined.count("/")
    dash = joined.count("-")
    if slash == dash == 0:
        return "mixed"
    return "/" if slash >= dash else "-"
