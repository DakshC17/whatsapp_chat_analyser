import sys
from pathlib import Path
import json
import os

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

from src.parser import parse_whatsapp_chat, messages_to_dataframe
from src.ocr import extract_text_with_metadata
from src.analyzer import analyse_conversation
from src.scoring import calculate_score, RUBRIC
from src.report import RUBRIC_SCALE


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="WhatsApp Conversation Intelligence",
    page_icon="💬",
    layout="wide",
)

st.title("💬 WhatsApp Conversation Intelligence")

st.caption(
    "AI-powered customer conversation analysis, quality assessment "
    "and actionable management insights."
)

st.divider()


# -----------------------------
# AI CONFIGURATION
# -----------------------------

with st.sidebar:
    st.subheader("AI Configuration")
    configured_key = os.getenv("GROQ_API_KEY", "")

    if configured_key:
        st.success("Groq API key configured")
    else:
        groq_key = st.text_input(
            "Groq API key",
            type="password",
            help="The key is used only for this session and is not stored in the project.",
        )
        if groq_key:
            os.environ["GROQ_API_KEY"] = groq_key

st.divider()


# -----------------------------
# UPLOAD CONVERSATION
# -----------------------------

st.subheader("Upload Conversation")

txt_file = st.file_uploader(
    "Upload WhatsApp exported chat (.txt)",
    type=["txt"],
    key="txt_upload",
)

screenshots = st.file_uploader(
    "Upload WhatsApp chat screenshots (optional)",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=True,
    key="screenshot_upload",
)

transcript_parts = []
chat_text = ""


# -----------------------------
# TXT UPLOAD
# -----------------------------

if txt_file:
    chat_text = txt_file.read().decode("utf-8", errors="ignore")
    transcript_parts.append(chat_text)


# -----------------------------
# SCREENSHOT OCR
# -----------------------------

if screenshots:

    st.subheader("Screenshot OCR")
    st.caption(
        "Screenshots are combined in upload order. If chronology matters, "
        "review the screenshot labels and extracted transcript order before analysis."
    )

    for screenshot_index, screenshot in enumerate(screenshots, start=1):

        with st.expander(
            f"OCR: {screenshot.name}",
            expanded=True,
        ):

            try:
                ocr_result = extract_text_with_metadata(screenshot)
                extracted_text = ocr_result["text"]

                confidence = ocr_result["average_confidence"]
                uncertain_words = ocr_result["uncertain_words"]

                if confidence is not None:
                    st.caption(f"OCR average confidence: {confidence}%")
                if uncertain_words:
                    st.warning(
                        "Low-confidence words: " + ", ".join(uncertain_words[:20])
                        + ". Review speaker attribution and unclear text carefully."
                    )

                st.text_area(
                    "Extracted Text",
                    value=extracted_text,
                    height=200,
                    key=f"ocr_{screenshot_index}_{screenshot.name}",
                )

                corrected_text = st.session_state.get(
                    f"ocr_{screenshot_index}_{screenshot.name}",
                    extracted_text,
                )

                if corrected_text:

                    transcript_parts.append(
                        f"\n[SCREENSHOT: {screenshot.name}]\n"
                        f"{corrected_text}"
                    )

            except Exception as error:
                st.error(f"OCR failed: {error}")


# -----------------------------
# TRANSCRIPT REVIEW
# -----------------------------

if transcript_parts:

    combined_transcript = "\n\n".join(transcript_parts)

    st.divider()
    st.subheader("Conversation Transcript")

    transcript = st.text_area(
        "Review or correct the extracted transcript before analysis",
        value=combined_transcript,
        height=300,
        key="combined_transcript",
    )

    # -----------------------------
    # PARSED TXT PREVIEW
    # -----------------------------

    if txt_file:

        messages = parse_whatsapp_chat(chat_text)

        if messages:

            df = messages_to_dataframe(messages)

            st.success(
                f"Parsed {len(messages)} WhatsApp messages"
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Messages",
                len(messages),
            )

            col2.metric(
                "Participants",
                df["sender"].nunique(),
            )

            col3.metric(
                "Timestamps",
                df["timestamp"].nunique(),
            )

            with st.expander("View Parsed Conversation"):

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True,
                )

    # -----------------------------
    # AI ANALYSIS
    # -----------------------------

    st.divider()

    if st.button(
        "🚀 Analyse Conversation",
        type="primary",
    ):

        if not transcript.strip():

            st.warning(
                "Please upload a conversation first."
            )

        else:

            with st.spinner(
                "AI is analysing conversation quality, questions and risks..."
            ):

                try:

                    report = analyse_conversation(transcript)

                    st.session_state["analysis_report"] = report

                    st.success(
                        "Conversation analysis completed!"
                    )

                except Exception as error:

                    st.error(
                        f"Analysis failed: {error}"
                    )


# -----------------------------
# DISPLAY AI REPORT
# -----------------------------

if "analysis_report" in st.session_state:

    report = st.session_state["analysis_report"]

    st.divider()
    st.header("📊 Management Analysis Report")


    # -----------------------------
    # MANAGEMENT OVERVIEW
    # -----------------------------

    criteria = report.get("criteria", [])

    score, coverage = calculate_score(criteria)

    unanswered = report.get("unanswered_questions", [])
    gaps = report.get("communication_gaps", [])
    risks = report.get("potential_risks", [])
    followups = report.get("follow_up_actions", [])

    # Ensure report fields are lists

    if not isinstance(unanswered, list):
        unanswered = []

    if not isinstance(gaps, list):
        gaps = []

    if not isinstance(risks, list):
        risks = []

    if not isinstance(followups, list):
        followups = []


    # -----------------------------
    # MANAGEMENT METRICS
    # -----------------------------

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Quality Score",
        f"{score}/5" if score is not None else "N/A",
    )

    col2.metric(
        "Assessment Coverage",
        f"{coverage}%",
    )

    col3.metric(
        "Unanswered Questions",
        len(unanswered),
    )

    col4.metric(
        "Communication Gaps",
        len(gaps),
    )

    col5.metric(
        "Potential Risks",
        len(risks),
    )

    if coverage < 70:
        st.warning(
            f"This report has only {coverage}% assessment coverage. "
            "Treat the weighted score as preliminary until more transcript evidence is available."
        )


    # -----------------------------
    # MANAGEMENT ATTENTION
    # -----------------------------

    # Management alert based on weighted conversation quality score

    if score is None:

        st.info(
            "ℹ️ Insufficient Data — Not enough observable information "
            "to reliably assess this conversation."
        )

    elif score < 3.0:

        st.error(
            f"🔴 Immediate Attention Required — Quality Score: {score}/5"
        )

    elif score < 4.5:

        st.warning(
            f"🟡 Minor Follow-up Needed — Quality Score: {score}/5"
        )

    else:

        st.success(
            f"🟢 Conversation Handled Well — Quality Score: {score}/5"
        )


    # -----------------------------
    # MANAGEMENT TABLE
    # -----------------------------

    overview_df = pd.DataFrame([
        {
            "Area": "Unanswered Questions",
            "Count": len(unanswered),
            "Management Action": "Ensure customer queries are addressed",
        },
        {
            "Area": "Communication Gaps",
            "Count": len(gaps),
            "Management Action": "Review communication quality",
        },
        {
            "Area": "Potential Risks",
            "Count": len(risks),
            "Management Action": "Verify claims and review potential concerns",
        },
        {
            "Area": "Recommended Follow-ups",
            "Count": len(followups),
            "Management Action": "Ensure recommended follow-ups are completed",
        },
    ])

    st.dataframe(
        overview_df,
        use_container_width=True,
        hide_index=True,
    )


    # -----------------------------
    # CONVERSATION SUMMARY
    # -----------------------------

    st.subheader("Conversation Summary")

    st.write(
        report.get(
            "conversation_summary",
            "No summary available.",
        )
    )


    # -----------------------------
    # REPORT SECTIONS
    # -----------------------------

    report_sections = {
        "Customer Needs": "customer_needs",
        "Answered Questions": "answered_questions",
        "Unanswered Questions": "unanswered_questions",
        "Communication Gaps": "communication_gaps",
        "Customer Concerns": "customer_concerns",
        "Potential Risks": "potential_risks",
        "Recommended Follow-ups": "follow_up_actions",
    }

    for section_title, section_key in report_sections.items():

        st.subheader(section_title)

        items = report.get(section_key, [])

        if isinstance(items, list) and items:

            for item in items:
                st.markdown(f"- {item}")

        else:

            st.write("None identified.")


    # -----------------------------
    # QUALITY RUBRIC
    # -----------------------------

    st.divider()
    st.subheader("Conversation Quality Assessment")

    with st.expander("View 1–5 Scoring Scale", expanded=False):
        for score_value in range(1, 6):
            st.markdown(
                f"**{score_value} — {RUBRIC_SCALE[score_value]}**"
            )

        st.caption(
            "Not Observable means there is insufficient transcript evidence; "
            "it is excluded from the weighted score and is not a poor rating."
        )

    criteria = report.get("criteria", [])

    if criteria:

        criteria_df = pd.DataFrame(criteria)
        criteria_df["weight"] = criteria_df["name"].map(
            lambda name: f"{RUBRIC.get(name, 0)}%"
        )

        # Show missing scores clearly as Not Observable

        criteria_df["score"] = criteria_df["score"].apply(
            lambda value: "Not Observable"
            if value is None
            else value
        )

        st.dataframe(
            criteria_df,
            use_container_width=True,
            hide_index=True,
        )


        # -----------------------------
        # RUBRIC SCORE CHART
        # -----------------------------

        st.subheader("Quality Scores by Criterion")

        # Exclude Not Observable criteria from the chart

        chart_data = [
            c for c in criteria
            if c.get("score") is not None
        ]

        if chart_data:

            chart_df = pd.DataFrame({
                "Criterion": [
                    c["name"] for c in chart_data
                ],
                "Score": [
                    c["score"] for c in chart_data
                ],
            })

            st.bar_chart(
                chart_df.set_index("Criterion"),
                height=350,
            )

        else:

            st.info(
                "No criteria could be scored because the conversation "
                "contains insufficient observable information."
            )

        st.caption(
            "Scores are rated out of 5. Not Observable criteria "
            "are excluded from weighted scoring."
        )


        # -----------------------------
        # WEIGHTED SCORE & COVERAGE
        # -----------------------------

        score, coverage = calculate_score(criteria)

        col1, col2 = st.columns(2)

        col1.metric(
            "Weighted Quality Score",
            f"{score}/5" if score is not None else "N/A",
        )

        col2.metric(
            "Assessment Coverage",
            f"{coverage}%",
        )


        # -----------------------------
        # ASSESSMENT LIMITATIONS
        # -----------------------------

        not_observable = [
            c for c in criteria
            if c.get("score") is None
            or c.get("status") == "Not Observable"
        ]

        if not_observable:

            st.subheader("Assessment Limitations")

            st.warning(
                "Some criteria could not be fairly assessed "
                "because the transcript did not provide enough evidence."
            )

            for criterion in not_observable:

                st.markdown(
                    f"**{criterion.get('name', 'Unknown Criterion')}**"
                )

                st.write(
                    criterion.get(
                        "explanation",
                        "Insufficient context to assess this criterion.",
                    )
                )


    # -----------------------------
    # REPORT DOWNLOAD
    # -----------------------------

    st.divider()

    score, coverage = calculate_score(report.get("criteria", []))
    download_payload = {
        **report,
        "weighted_quality_score": score,
        "assessment_coverage_percent": coverage,
        "rubric_weights_percent": RUBRIC,
        "rubric_scale": RUBRIC_SCALE,
    }

    st.download_button(
        "⬇️ Download AI Report (JSON)",
        data=json.dumps(
            download_payload,
            indent=2,
            ensure_ascii=False,
        ),
        file_name="conversation_analysis.json",
        mime="application/json",
    )

else:

    st.info(
        "Upload a conversation and click Analyse Conversation "
        "to generate a report."
    )