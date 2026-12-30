# WhatsApp Conversation Intelligence

A Streamlit demo that analyses exported WhatsApp conversations or screenshots and produces an evidence-based quality report.

## Features

- Upload `.txt` WhatsApp exports.
- Upload multiple PNG/JPG/JPEG screenshots.
- Extract and edit OCR text before analysis.
- Review OCR confidence and low-confidence words.
- Parse common WhatsApp 12-hour, 24-hour, bracketed and ISO-style exports.
- Assess six customer-service criteria with weighted 1–5 scores.
- Mark insufficiently evidenced criteria as **Not Observable**.
- Verify that criterion evidence appears in the submitted transcript.
- Show unanswered questions, communication gaps, risks and follow-up actions.
- Download the structured report as JSON.

## Supported export formats

The parser supports common formats including:

- `12/25/26, 10:30 AM - Customer: Hello`
- `25/12/26, 22:30 - Customer: Hello`
- `[12/29/26, 10:14:02 AM] Customer: Hello`
- `2026-12-25, 10:30 - Customer: Hello`
- Multiline messages following a recognized timestamped message

System-generated or unusual export lines may not receive sender/timestamp metadata. Review the parsed preview before analysis.

## OCR limitations

OCR quality depends on screenshot resolution, image contrast and language. The UI shows average confidence and low-confidence words but does not prove correct sender attribution. Correct OCR text in the combined transcript before analysis.

Multiple screenshots are combined in upload order. If chronology matters, review the screenshot labels and transcript order before analysis.

## Scoring

- 1 — Very poor
- 2 — Needs significant improvement
- 3 — Acceptable
- 4 — Good
- 5 — Excellent

A missing or unsupported score is shown as **Not Observable** and excluded from the weighted score. Assessment coverage indicates how much of the rubric was observable.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

Set `GROQ_API_KEY` in `.env`. Optionally set `GROQ_MODEL`.

Tesseract OCR must be installed on the system and available on `PATH`.

## Run

```bash
streamlit run ui/app.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```
