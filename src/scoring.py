RUBRIC = {
    "Requirement Understanding": 20,
    "Communication Clarity and Accuracy": 20,
    "Relevant Product Knowledge": 20,
    "Concern and Question Resolution": 15,
    "Recommendation Explanation": 15,
    "Next Steps and Follow-up": 10,
}


def calculate_score(criteria):
    weighted_score = 0
    observed_weight = 0

    for criterion in criteria:

        name = criterion.get("name")

        if name not in RUBRIC:
            continue

        weight = RUBRIC[name]
        score = criterion.get("score")

        # Skip criteria that cannot be assessed
        if score is None:
            continue

        # Skip invalid scores
        if not isinstance(score, (int, float)) or isinstance(score, bool):
            continue

        if score < 1 or score > 5:
            continue

        weighted_score += score * weight
        observed_weight += weight

    if observed_weight == 0:
        return None, 0

    final_score = weighted_score / observed_weight

    # Coverage is percentage of rubric weight assessed
    coverage = round(
        (observed_weight / sum(RUBRIC.values())) * 100,
        2,
    )

    return round(final_score, 2), coverage
