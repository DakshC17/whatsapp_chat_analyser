
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import streamlit as st
import pandas as pd

from src.parser import parse_whatsapp_chat, messages_to_dataframe
from src.ocr import extract_text_from_image


st.set_page_config(
    page_title="WhatsApp Conversation Intelligence",
    page_icon="💬",
    layout="wide",
)

st.title("💬 WhatsApp Conversation Intelligence")
st.caption(
    "Analyse customer conversations, identify communication gaps "
    "and generate actionable management insights."
)

st.divider()

st.subheader("Upload Conversation")

# TXT upload
txt_file = st.file_uploader(
    "Upload WhatsApp exported chat (.txt)",
    type=["txt"],
    key="txt_upload",
)

# Screenshot upload
screenshots = st.file_uploader(
    "Upload WhatsApp chat screenshots (optional)",
    type=["png", "jpg", "jpeg"],
    accept_multiple_files=True,
    key="screenshot_upload",
)

transcript_parts = []

# Read TXT chat
if txt_file:
    chat_text = txt_file.read().decode("utf-8", errors="ignore")
    transcript_parts.append(chat_text)

# OCR screenshots
if screenshots:
    st.subheader("Screenshot OCR")

    for screenshot in screenshots:
        with st.expander(f"Extract text: {screenshot.name}", expanded=True):
            try:
                extracted_text = extract_text_from_image(screenshot)

                st.text_area(
                    "OCR Result",
                    value=extracted_text,
                    height=200,
                    key=f"ocr_{screenshot.name}",
                )

                if extracted_text:
                    transcript_parts.append(
                        f"\n[OCR FROM {screenshot.name}]\n{extracted_text}"
                    )

            except Exception as error:
                st.error(f"OCR failed for {screenshot.name}: {error}")

# Combine all sources
if transcript_parts:
    combined_transcript = "\n\n".join(transcript_parts)

    st.divider()
    st.subheader("Combined Conversation")

    st.text_area(
        "Review extracted transcript",
        value=combined_transcript,
        height=300,
        key="combined_transcript",
    )

    # Parse TXT content if present
    if txt_file:
        messages = parse_whatsapp_chat(chat_text)

        if messages:
            df = messages_to_dataframe(messages)

            st.success(f"Successfully parsed {len(messages)} TXT messages!")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Messages", len(messages))
            col2.metric("Participants", df["sender"].nunique())
            col3.metric("Chat Timestamps", df["timestamp"].nunique())

            st.subheader("Conversation Preview")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
            )

    if screenshots:
        st.success(f"Processed {len(screenshots)} screenshot(s).")

else:
    st.info("Upload a WhatsApp TXT export or chat screenshots to get started.")

    st.markdown("""
    ### What this tool will do

    - Parse WhatsApp conversation exports
    - Extract text from screenshots using OCR
    - Evaluate communication quality using AI
    - Identify unanswered questions and customer concerns
    - Highlight potential risks and follow-up actions
    - Generate a management report
    """)
