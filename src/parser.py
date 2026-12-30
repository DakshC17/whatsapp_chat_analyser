import re
import pandas as pd


# Supported forms include:
# 12/25/26, 10:30 AM - John: Hello
# [12/29/26, 10:14:02 AM] John: Hello
# 25/12/26, 22:30 - John: Hello
# 2026-12-25 10:30 - John: Hello
# 2026-12-25, 10:30:15 - John: Hello
DATE = r"(?:\d{1,4}[/-]\d{1,2}[/-]\d{1,4}|\d{4}-\d{1,2}-\d{1,2})"
TIME = r"\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AaPp][Mm])?(?:\s+[A-Z]{2,5})?"

MESSAGE_PATTERN = re.compile(
    rf"^\[?(?P<timestamp>{DATE}(?:,|\s+)\s*{TIME})\]?"
    r"\s*(?:[-–—]\s*)?(?P<sender>[^:]+):\s?(?P<message>.*)$"
)


def parse_whatsapp_chat(text: str) -> list[dict]:
    """Parse common WhatsApp text exports while preserving message order.

    Unknown/system lines are appended to the preceding message when they occur
    in a multiline message, rather than being discarded.
    """
    messages = []
    current_message = None

    for line in text.splitlines():
        match = MESSAGE_PATTERN.match(line.strip())

        if match:
            if current_message:
                messages.append(current_message)

            current_message = {
                "timestamp": match.group("timestamp").strip(),
                "sender": match.group("sender").strip(),
                "message": match.group("message").strip(),
            }

        elif current_message:
            current_message["message"] += "\n" + line

    if current_message:
        messages.append(current_message)

    return messages


def messages_to_dataframe(messages: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(messages)
