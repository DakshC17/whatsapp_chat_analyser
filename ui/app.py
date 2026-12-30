import sys
from pathlib import Path
import json

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

from src.parser import parse_whatsapp_chat, messages_to_dataframe
from src.ocr import extract_text_from_image
from src.analyzer import analyse_conversation
from src.scoring import calculate_score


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

    for screenshot in screenshots:

        with st.expander(
            f"OCR: {screenshot.name}",
            expanded=True,
        ):

            try:
                extracted_text = extract_text_from_image(screenshot)

                st.text_area(
                    "Extracted Text",
                    value=extracted_text,
                    height=200,
                    key=f"ocr_{screenshot.name}",
                )

                if extracted_text:

                    transcript_parts.append(
                        f"\n[SCREENSHOT: {screenshot.name}]\n"
                        f"{extracted_text}"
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

    st.subheader("Management Overview")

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

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Quality Score",
        f"{score}/5" if score is not None else "N/A",
    )

    col2.metric(
        "Unanswered Questions",
        len(unanswered),
    )

    col3.metric(
        "Communication Gaps",
        len(gaps),
    )

    col4.metric(
        "Potential Risks",
        len(risks),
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

    criteria = report.get("criteria", [])

    if criteria:

        criteria_df = pd.DataFrame(criteria)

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

    st.download_button(
        "⬇️ Download AI Report (JSON)",
        data=json.dumps(
            report,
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