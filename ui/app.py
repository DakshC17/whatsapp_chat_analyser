
import streamlit as st

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.parser import parse_whatsapp_chat, messages_to_dataframe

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

uploaded_file = st.file_uploader(
    "Upload WhatsApp exported chat (.txt)",
    type=["txt"],
)

if uploaded_file:
    chat_text = uploaded_file.read().decode("utf-8", errors="ignore")

    messages = parse_whatsapp_chat(chat_text)

    if messages:
        df = messages_to_dataframe(messages)

        st.success(f"Successfully parsed {len(messages)} messages!")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Messages", len(messages))

        with col2:
            st.metric("Participants", df["sender"].nunique())

        with col3:
            st.metric("Chat Duration", f"{df['timestamp'].nunique()} timestamps")

        st.subheader("Conversation Preview")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        st.subheader("Raw Transcript")

        st.text_area(
            "Extracted chat",
            chat_text,
            height=250,
        )

    else:
        st.warning(
            "No WhatsApp messages detected. "
            "Please upload a standard WhatsApp TXT export."
        )

else:
    st.info("Upload a WhatsApp TXT export to get started.")

    st.markdown("""
    ### What this tool will do

    - Parse WhatsApp conversation exports
    - Extract chat text from screenshots
    - Evaluate communication quality using AI
    - Identify unanswered questions and customer concerns
    - Highlight potential risks and follow-up actions
    - Generate a management report
    """)
