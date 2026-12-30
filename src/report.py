import re


RUBRIC_NAMES = [
    "Requirement Understanding",
    "Communication Clarity and Accuracy",
    "Relevant Product Knowledge",
    "Concern and Question Resolution",
    "Recommendation Explanation",
    "Next Steps and Follow-up",
]


RUBRIC_SCALE = {
    1: "Very poor",
    2: "Needs significant improvement",
    3: "Acceptable",
    4: "Good",
    5: "Excellent",
}


def _normalize_text(text: str) -> str:
    if not isinstance(text, str):
        return ""
    return re.sub(r"\s+", " ", text.strip().lower())


def evidence_is_supported(evidence: str, transcript: str) -> bool:
    """Check that a quoted evidence string is present in normalized text."""
    quote = _normalize_text(evidence)
    source = _normalize_text(transcript)

    if not quote or not source:
        return False

    quote = quote.strip(" \t\r\n\"'“”")
    if len(quote) < 4:
        return False

    if "..." in quote or "…" in quote:
        parts = [
            part.strip()
            for part in re.split(r"\.\.\.|…", quote)
            if len(part.strip()) >= 4
        ]
        return bool(parts) and all(part in source for part in parts)

    return quote in source


def validate_report_evidence(report: dict, transcript: str) -> dict:
    """Normalize criterion state and remove unsupported evidence."""
    validated = dict(report)
    criteria = validated.get("criteria", [])

    if not isinstance(criteria, list):
        criteria = []

    for criterion in criteria:
        if not isinstance(criterion, dict):
            continue

        raw_status = criterion.get("status", "Assessed")
        score = criterion.get("score")

        if not isinstance(score, int) or isinstance(score, bool):
            score = None
        elif score < 1 or score > 5:
            score = None

        evidence = criterion.get("evidence", [])
        if not isinstance(evidence, list):
            evidence = []

        supported = [
            item for item in evidence
            if isinstance(item, str) and evidence_is_supported(item, transcript)
        ]

        if raw_status == "Not Observable" or score is None:
            criterion["status"] = "Not Observable"
            criterion["score"] = None
            criterion["evidence"] = []
        elif supported:
            criterion["status"] = "Assessed"
            criterion["score"] = score
            criterion["evidence"] = supported
        else:
            criterion["status"] = "Not Observable"
            criterion["score"] = None
            criterion["evidence"] = []
            explanation = criterion.get("explanation", "").strip()
            limitation = "No supported transcript evidence was found for this criterion."
            criterion["explanation"] = f"{explanation} {limitation}".strip()

    validated["criteria"] = criteria
    return validated


def ensure_complete_criteria(report: dict) -> dict:
    """Fill omitted rubric criteria without inventing an observable score."""
    complete = dict(report)
    criteria = complete.get("criteria", [])
    if not isinstance(criteria, list):
        criteria = []

    by_name = {
        item.get("name"): item
        for item in criteria
        if isinstance(item, dict) and item.get("name") in RUBRIC_NAMES
    }

    complete["criteria"] = []

    for name in RUBRIC_NAMES:
        criterion = by_name.get(name)
        if criterion is None:
            complete["criteria"].append({
                "name": name,
                "score": None,
                "explanation": "This criterion was omitted from the model result and could not be assessed fairly.",
                "evidence": [],
                "status": "Not Observable",
            })
            continue

        criterion = dict(criterion)
        if criterion.get("status") not in ("Assessed", "Not Observable"):
            criterion["status"] = "Not Observable"
            criterion["score"] = None
            criterion["evidence"] = []
        complete["criteria"].append(criterion)

    return complete
