import os
import json

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field

from src.report import ensure_complete_criteria, validate_report_evidence

load_dotenv()


# -----------------------------
# Evaluation Rubric
# -----------------------------

RUBRIC = {
    "Requirement Understanding": 20,
    "Communication Clarity and Accuracy": 20,
    "Relevant Product Knowledge": 20,
    "Concern and Question Resolution": 15,
    "Recommendation Explanation": 15,
    "Next Steps and Follow-up": 10,
}


# -----------------------------
# Structured Analysis Output
# -----------------------------

class Criterion(BaseModel):
    name: str
    score: int | None = Field(default=None, ge=1, le=5)
    explanation: str
    evidence: list[str] = Field(default_factory=list)
    status: str = "Assessed"


class ConversationReport(BaseModel):
    conversation_summary: str
    customer_needs: list[str]
    answered_questions: list[str]
    unanswered_questions: list[str]
    communication_gaps: list[str]
    customer_concerns: list[str]
    potential_risks: list[str]
    follow_up_actions: list[str]
    criteria: list[Criterion]


# -----------------------------
# Normalize AI Response
# -----------------------------

def normalize_string_list(items):

    normalized = []

    if not isinstance(items, list):
        return normalized

    for item in items:

        if isinstance(item, str):
            normalized.append(item)

        elif isinstance(item, dict):

            question = item.get("question", "")
            answer = item.get("answer", "")
            explanation = item.get("explanation", "")

            if question and answer:
                normalized.append(
                    f"Question: {question}\nAnswer: {answer}"
                )

            elif question:
                normalized.append(f"Question: {question}")

            elif explanation:
                normalized.append(explanation)

            else:
                normalized.append(json.dumps(item))

    return normalized


# -----------------------------
# AI Conversation Analysis
# -----------------------------

def analyse_conversation(transcript: str) -> dict:

    api_key = os.getenv("GROQ_API_KEY")

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY missing. Please configure your .env file."
        )

    client = Groq(api_key=api_key)

    system_prompt = """
You are an expert customer conversation quality analyst.

Analyse customer consultation conversations for management.

Evaluate these six criteria:
1. Requirement Understanding (20%)
2. Communication Clarity and Accuracy (20%)
3. Relevant Product Knowledge (20%)
4. Concern and Question Resolution (15%)
5. Recommendation Explanation (15%)
6. Next Steps and Follow-up (10%)

FAIR EVALUATION RULES:

- Evaluate only what is observable in the transcript.
- Do not invent conversation evidence.
- Do not penalize a team member for missing information
  that cannot reasonably be assessed.
- If a criterion cannot be assessed due to insufficient context,
  return score as null and status as "Not Observable".
- Explain why the criterion is not observable.
- Do not give a low score merely because evidence is missing.
- If a criterion can be partially assessed, score only the
  observable behavior and explain the limitation.
- Use short exact transcript quotes where possible.
- Understand imperfect OCR contextually, but flag uncertain
  speaker attribution or unclear text.
- Do not assume unclear messages were sent by a particular person.
- Do not assume missing information is a communication failure.

QUESTION ANALYSIS:

- Identify customer questions and whether they were answered.
- If a question is clearly answered, do not mark it unanswered.
- If an answer is partial, explain what remains unresolved.
- If the transcript ends before a response could reasonably occur,
  do not automatically penalize the team member.

RISK ANALYSIS:

- Identify potential risks, misleading claims and unsupported promises.
- Do not treat astrology, gemstone or medical claims as verified facts.
- Flag questionable claims for human review instead of declaring them false.
- Do not flag routine polite conversation as a risk.
- Do not create risks without specific transcript evidence.
- If no genuine risk is identified, return an empty list.
- Distinguish minor improvement opportunities from serious issues.
- Do not recommend urgent management intervention for minor gaps.

SCORING:

- 1 = Very poor
- 2 = Needs significant improvement
- 3 = Acceptable
- 4 = Good
- 5 = Excellent
- Use the rubric criteria and their relative importance.
- Explain every score with evidence or a clear observation.
- Return null score for Not Observable criteria.
- Include all six rubric criteria.

OUTPUT FORMAT:

- Return valid JSON only.
- All report list fields must contain strings, not objects.
- answered_questions must contain strings with both question
  and answer when available.
- Every criterion must contain:
  name, score, explanation, evidence, status.
- status must be "Assessed" or "Not Observable".
- score must be an integer from 1 to 5, or null.
"""


    user_prompt = f"""
Analyse this customer conversation.

TRANSCRIPT:
{transcript}

Return JSON using exactly this structure:

{{
    "conversation_summary": "Short summary",
    "customer_needs": [],
    "answered_questions": [],
    "unanswered_questions": [],
    "communication_gaps": [],
    "customer_concerns": [],
    "potential_risks": [],
    "follow_up_actions": [],
    "criteria": [
        {{
            "name": "Requirement Understanding",
            "score": 4,
            "explanation": "Reason for score based on transcript",
            "evidence": ["Exact transcript evidence"],
            "status": "Assessed"
        }},
        {{
            "name": "Communication Clarity and Accuracy",
            "score": 4,
            "explanation": "Reason for score based on transcript",
            "evidence": ["Exact transcript evidence"],
            "status": "Assessed"
        }},
        {{
            "name": "Relevant Product Knowledge",
            "score": null,
            "explanation": "Insufficient context to assess product knowledge",
            "evidence": [],
            "status": "Not Observable"
        }},
        {{
            "name": "Concern and Question Resolution",
            "score": 4,
            "explanation": "Reason for score based on transcript",
            "evidence": ["Exact transcript evidence"],
            "status": "Assessed"
        }},
        {{
            "name": "Recommendation Explanation",
            "score": 4,
            "explanation": "Reason for score based on transcript",
            "evidence": ["Exact transcript evidence"],
            "status": "Assessed"
        }},
        {{
            "name": "Next Steps and Follow-up",
            "score": 4,
            "explanation": "Reason for score based on transcript",
            "evidence": ["Exact transcript evidence"],
            "status": "Assessed"
        }}
    ]
}}

IMPORTANT:
- Include all six criteria.
- Use null only when a criterion is genuinely not observable.
- All list entries must be strings.
- Do not invent questions, risks, concerns or gaps.
- Return JSON only.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )

    result = json.loads(
        response.choices[0].message.content
    )

    list_fields = [
        "customer_needs",
        "answered_questions",
        "unanswered_questions",
        "communication_gaps",
        "customer_concerns",
        "potential_risks",
        "follow_up_actions",
    ]

    for field in list_fields:
        result[field] = normalize_string_list(
            result.get(field, [])
        )

    report = ConversationReport(**ensure_complete_criteria(result))

    return validate_report_evidence(report.model_dump(), transcript)
