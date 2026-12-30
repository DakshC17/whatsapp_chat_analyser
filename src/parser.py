
import re
import pandas as pd


# Common WhatsApp export formats:
# 12/25/26, 10:30 AM - John: Hello
# 25/12/26, 22:30 - John: Hello
# 2026-12-25, 10:30 - John: Hello

MESSAGE_PATTERN = re.compile(
    r"^(\d{1,4}[/-]\d{1,2}[/-]\d{1,4},?\s+\d{1,2}:\d{2}(?:\s?[APap][Mm])?)\s+-\s+([^:]+):\s?(.*)$"
)


def parse_whatsapp_chat(text: str) -> list[dict]:
    messages = []
    current_message = None

    for line in text.splitlines():
        match = MESSAGE_PATTERN.match(line)

        if match:
            if current_message:
                messages.append(current_message)

            current_message = {
                "timestamp": match.group(1),
                "sender": match.group(2).strip(),
                "message": match.group(3).strip(),
            }

        elif current_message:
            # Preserve multiline messages
            current_message["message"] += "\n" + line

    if current_message:
        messages.append(current_message)

    return messages


def messages_to_dataframe(messages: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(messages)
