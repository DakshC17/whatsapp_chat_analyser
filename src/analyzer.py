
import os
import json

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field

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
    score: int = Field(ge=1, le=5)
    explanation: str
    evidence: list[str] = []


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
# AI Conversation Analysis
# -----------------------------

def analyse_conversation(transcript: str) -> dict:

    api_key = os.getenv("GROQ_API_KEY")
    model = os.getenv(
        "GROQ_MODEL",
        "llama-3.3-70b-versatile"
    )

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY missing. Please configure your .env file."
        )

    client = Groq(api_key=api_key)

    system_prompt = """
You are an expert customer conversation quality analyst.

Analyse customer consultation conversations for management.

Evaluate these criteria:
1. Requirement Understanding (20%)
2. Communication Clarity and Accuracy (20%)
3. Relevant Product Knowledge (20%)
4. Concern and Question Resolution (15%)
5. Recommendation Explanation (15%)
6. Next Steps and Follow-up (10%)

Instructions:
- Understand imperfect OCR text contextually.
- Identify customer questions and whether they were answered.
- Detect unresolved questions, concerns and communication gaps.
- Identify potential risks, misleading claims and unsupported promises.
- Suggest practical follow-up actions.
- Do not invent conversation evidence.
- Use short exact transcript quotes where possible.
- Do not treat astrology, gemstone or medical claims as verified facts.
- Flag questionable claims for human review instead of declaring them false.
- Score each criterion from 1 to 5.
- Return valid JSON only.
"""

    user_prompt = f"""
Analyse this customer conversation.

TRANSCRIPT:
{transcript}

Return JSON using this structure:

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
            "score": 1,
            "explanation": "Reason for score",
            "evidence": ["Transcript evidence"]
        }}
    ]
}}

Include all six rubric criteria.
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

    report = ConversationReport(**result)

    return report.model_dump()
