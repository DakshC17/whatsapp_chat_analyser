# WhatsApp Conversation Intelligence

A Streamlit-based demo for uploading WhatsApp exports or screenshots and assessing the quality of customer support conversations. The application extracts transcript text, allows human review and correction, evaluates observable behavior against a weighted rubric, and produces an evidence-based management report.

## Assignment Coverage

The demo addresses the following requirements:

- Accepts WhatsApp exported `.txt` conversations and PNG/JPG/JPEG screenshots.
- Extracts and displays conversation text for inspection and correction.
- Supports common WhatsApp timestamp formats and preserves export message order.
- Allows combined text and screenshot conversations to be reviewed before analysis.
- Evaluates requirement understanding, communication, product knowledge, concern resolution, recommendations and follow-up behavior.
- Uses a 1–5 scale with weighted criteria and assessment coverage.
- Returns exact supporting evidence when the evidence exists in the transcript.
- Marks insufficiently evidenced criteria as **Not Observable** instead of applying a negative score by default.
- Reports unanswered questions, communication gaps, customer concerns, risks and recommended follow-up actions.
- Provides a JSON report containing the complete analysis and scoring metadata.

## Key Features

### Conversation Input

- `.txt` export upload.
- Multiple screenshot upload.
- Editable combined transcript.
- Parsed-message preview for supported text exports.
- Message, participant and timestamp counts.

### Screenshot OCR

- Grayscale conversion and contrast enhancement.
- OpenCV preprocessing and Tesseract OCR.
- Average OCR confidence percentage.
- Low-confidence word identification.
- OCR text displayed in a separate editable field for every screenshot.
- Screenshot labels and upload-order warnings.

### AI Evaluation

The Groq-hosted language model is instructed to:

- Analyze only observable transcript behavior.
- Avoid unsupported or invented claims.
- Return exact transcript quotes as evidence.
- Distinguish partial answers from complete answers.
- Avoid penalizing missing context that cannot reasonably be assessed.
- Identify potential risks and unsupported promises for human review.
- Return all six rubric criteria in structured JSON.

### Report Card

The UI displays:

- Overall weighted quality score out of 5.
- Assessment coverage percentage.
- Unanswered-question count.
- Communication-gap count.
- Potential-risk count.
- Conversation summary and customer needs.
- Answered and unanswered questions.
- Communication gaps and customer concerns.
- Potential risks and recommended follow-up actions.
- A 1–5 score chart for observable criteria.
- Assessment limitations and the reason each criterion is not observable.
- JSON download, including rubric weights and scale definitions.

## Evaluation Rubric

| Criterion | Weight | Strong Performance | Weak or Insufficient Performance |
|---|---:|---|---|
| Requirement Understanding | 20% | Understands the customer's stated requirements and asks relevant clarification questions | Makes assumptions or misses important requirements |
| Communication Clarity and Accuracy | 20% | Communicates clearly, accurately and professionally | Uses unclear, misleading or inaccurate language |
| Relevant Product Knowledge | 20% | Gives relevant, specific and appropriately qualified information | Makes unsupported claims or provides no observable product explanation |
| Concern and Question Resolution | 15% | Addresses the customer's questions and concerns directly | Leaves questions unresolved or gives incomplete answers |
| Recommendation Explanation | 15% | Clearly explains why a recommendation fits the customer's needs | Gives recommendations without reasoning or makes unsupported recommendations |
| Next Steps and Follow-up | 10% | Gives clear, relevant and achievable next steps | Fails to explain follow-up actions or follow-up is vague |

### 1–5 Score Scale

| Score | Meaning |
|---:|---|
| 1 | Very poor |
| 2 | Needs significant improvement |
| 3 | Acceptable |
| 4 | Good |
| 5 | Excellent |

A criterion marked **Not Observable** has a `null` score and is excluded from the weighted score. It is not treated as a score of 1 or as a negative performance judgment.

### Weighted Score Formula

Only assessed criteria contribute to the score:

```text
weighted score = sum(observed score × criterion weight) / sum(observed weights)
```

Assessment coverage is the percentage of rubric weight that was observable. Results with low coverage are prominently labeled as preliminary.

## Project Structure

```text.
├── ui/
│   └── app.py                  # Streamlit interface and report presentation
├── src/
│   ├── analyzer.py             # Groq structured conversation analysis
│   ├── ocr.py                  # Screenshot preprocessing and OCR metadata
│   ├── parser.py               # WhatsApp exported-text parsing
│   ├── report.py               # Evidence validation and criterion normalization
│   └── scoring.py              # Weighted score and coverage calculation
├── tests/
│   ├── test_parser.py
│   ├── test_report.py
│   └── test_scoring.py
├── sample_data/
│   ├── sample_chat.txt
│   ├── sample_good_conversation.txt
│   └── missing_data_whatsapp.txt
├── pyproject.toml
├── README.md
└── .env.example
```

## Requirements

- Python 3.13 or later
- Groq API key
- Tesseract OCR executable available on `PATH`
- Internet access for Groq API analysis

Python dependencies are defined in `pyproject.toml`:

- Streamlit
- Groq
- Pydantic
- Pandas
- Pillow
- OpenCV
- pytesseract
- python-dotenv

## Installation

### 1. Clone or open the project

```bash
cd whatsapp_chat_analyser
```

### 2. Create a virtual environment

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -e .
```

### 4. Install Tesseract OCR

Fedora/RHEL:

```bash
sudo dnf install tesseract
```

Ubuntu/Debian:

```bash
sudo apt update
sudo apt install tesseract-ocr
```

Windows:

Install Tesseract OCR and add its installation directory to `PATH`, commonly:

```text
C:\Program Files\Tesseract-OCR
```

Verify installation:

```bash
tesseract --version
```

### 5. Configure Groq

Create `.env` from the example:

```bash
cp .env.example .env
```

Then add:

```dotenv
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

The model setting is optional. If omitted, `openai/gpt-oss-120b` is used.

As an alternative, enter the API key in the application's sidebar for a session. The key is not written to the project by the UI.

## Running the Demo

```bash
streamlit run ui/app.py
```

Open the local URL printed by Streamlit, usually:

```text
http://localhost:8501
```

## Using the Application

1. Upload a WhatsApp `.txt` export under **Upload Conversation**.
2. Optionally upload one or more PNG/JPG/JPEG screenshots.
3. Review OCR confidence and low-confidence words for each screenshot.
4. Correct OCR text or the combined transcript if necessary.
5. Review the parsed conversation preview for text exports.
6. Click **Analyse Conversation**.
7. Inspect the management summary, quality report and criterion evidence.
8. Download the final report using **Download AI Report (JSON)**.

## Supported Export Formats

The parser handles common forms including:

```text
12/25/26, 10:30 AM - Customer: Hello
25/12/26, 22:30 - Customer: Hello
[12/29/26, 10:14:02 AM] Customer: Hello
2026-12-25, 10:30 - Customer: Hello
2026-12-25, 10:30:15 - Customer: Hello
```

The parser preserves multiline message content following a recognized timestamped message.

The following should be reviewed manually:

- Android/iOS export variants not matching the common patterns.
- Square-bracket exports with unusual spacing or locale names.
- System messages and encryption notices.
- Exported media placeholders.
- Messages with no timestamp or sender metadata.
- Screenshots with multiple chat columns or heavily stylized text.

## Screenshot OCR Behavior

The OCR process:

1. Converts the screenshot to RGB and then grayscale.
2. Upscales images narrower than 1200 pixels.
3. Applies contrast enhancement.
4. Runs Tesseract with WhatsApp-style block layout settings.
5. Reports average confidence and low-confidence words.

OCR output is intended to be a draft. User correction is required where:

- Speaker attribution is uncertain.
- Handwritten or stylized text is present.
- The image is blurry or low resolution.
- WhatsApp bubbles overlap or are partially cropped.
- Currency symbols or product names may be misread.

Multiple screenshots are combined in upload order. If chronology is important, verify and reorder or manually edit the combined transcript before analysis.

## Evidence Validation

After the model creates a report, the application validates criterion evidence against the submitted transcript.

Evidence is accepted only when it appears as normalized text in the transcript or when separated parts of an ellipsis-style quote are present. Unsupported evidence is removed.

If a criterion is missing, marked as not observable, has an invalid score, or has no supported evidence, it is normalized to:

```json
{
  "score": null,
  "status": "Not Observable",
  "evidence": []
}
```

This prevents unsupported model claims from becoming scored criteria.

## JSON Report

The downloaded JSON includes:

- Conversation summary.
- Customer needs.
- Answered and unanswered questions.
- Communication gaps.
- Customer concerns.
- Potential risks.
- Recommended follow-up actions.
- Six rubric criteria.
- Criterion scores, evidence, explanations and statuses.
- Weighted quality score.
- Assessment coverage percentage.
- Rubric weights.
- Rubric scale meanings.

## Testing

Run the automated unit tests:

```bash
python -m unittest discover -s tests -v
```

The tests cover:

- Common and bracketed WhatsApp timestamp formats.
- Multiline chat messages.
- Supported and unsupported evidence matching.
- Missing or null rubric scores.
- Omitted criteria.
- Weighted scoring and assessment coverage.
- Invalid boolean scores.

## Sample Files

The project includes sample conversations for testing:

- `sample_data/sample_chat.txt` — a short consultation conversation.
- `sample_data/sample_good_conversation.txt` — a stronger conversation example.
- `sample_data/missing_data_whatsapp.txt` — a deliberately insufficient-context example.

Use the missing-context sample to verify that the app does not turn absence of evidence into a poor score.

## Limitations

- AI analysis quality depends on the selected model and transcript completeness.
- OCR does not guarantee correct sender attribution or message chronology.
- Export parsing may require new patterns for locale-specific or unusual formats.
- Evidence validation is text-based and does not semantically verify every claim.
- The demo does not support direct WhatsApp account login or private chat extraction.
- Scores are management-assistance outputs and require human review.
- Partial or incomplete conversations can receive low coverage and should not receive a definitive performance judgment.

## Security and Privacy

- Do not upload conversations containing information you are not authorized to analyze.
- API keys should be stored locally in `.env` or entered for the current browser session.
- Do not commit `.env` or screenshots containing sensitive personal information.
- Review downloaded JSON reports before sharing them.

## Troubleshooting

### `GROQ_API_KEY missing`

Set `GROQ_API_KEY` in `.env`, restart Streamlit, or enter the key in the sidebar.

### OCR fails or no text is detected

- Verify `tesseract --version` works.
- Increase screenshot resolution.
- Crop the screenshot to the message area.
- Improve image brightness and contrast.
- Correct or remove OCR errors in the transcript editor.

### Messages are not parsed

Use the parsed-conversation preview to identify unsupported lines. Then manually normalize the export format or edit the combined transcript before analysis.

### Port 8501 is already in use

Start Streamlit on another port:

```bash
streamlit run ui/app.py --server.port 8502
```
