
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
        name = criterion["name"]

        if name not in RUBRIC:
            continue

        weight = RUBRIC[name]
        score = criterion["score"]

        weighted_score += score * weight
        observed_weight += weight

    if observed_weight == 0:
        return None, 0

    final_score = weighted_score / observed_weight

    return round(final_score, 2), observed_weight
