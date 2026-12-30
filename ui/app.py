
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

from src.parser import parse_whatsapp_chat, messages_to_dataframe
from src.ocr import extract_text_from_image
from src.analyzer import analyse_conversation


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
        with st.expander(f"OCR: {screenshot.name}", expanded=True):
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

            st.success(f"Parsed {len(messages)} WhatsApp messages")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Messages", len(messages))
            col2.metric("Participants", df["sender"].nunique())
            col3.metric("Timestamps", df["timestamp"].nunique())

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

    if st.button("🚀 Analyse Conversation", type="primary"):

        if not transcript.strip():
            st.warning("Please upload a conversation first.")

        else:
            with st.spinner(
                "AI is analysing conversation quality, questions and risks..."
            ):
                try:
                    report = analyse_conversation(transcript)

                    st.session_state["analysis_report"] = report

                    st.success("Conversation analysis completed!")

                except Exception as error:
                    st.error(f"Analysis failed: {error}")

# -----------------------------
# DISPLAY AI REPORT
# -----------------------------

if "analysis_report" in st.session_state:

    report = st.session_state["analysis_report"]

    st.divider()
    st.header("📊 Management Analysis Report")

    st.subheader("Conversation Summary")
    st.write(report["conversation_summary"])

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

        if items:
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

        st.dataframe(
            criteria_df,
            use_container_width=True,
            hide_index=True,
        )

        score_map = {
            criterion["name"]: criterion["score"]
            for criterion in criteria
        }

        from src.scoring import calculate_score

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
    # REPORT DOWNLOAD
    # -----------------------------

    st.download_button(
        "⬇️ Download AI Report (JSON)",
        data=pd.Series(report).to_json(indent=2, force_ascii=False),
        file_name="conversation_analysis.json",
        mime="application/json",
    )

else:
    st.info("Upload a conversation and click Analyse Conversation to generate a report.")
