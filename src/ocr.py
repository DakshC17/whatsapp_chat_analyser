import cv2
import numpy as np
import pytesseract

from PIL import Image


def _prepare_image(uploaded_image):
    image = Image.open(uploaded_image).convert("RGB")
    image_array = np.array(image)
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)

    height, width = gray.shape
    if width < 1200:
        gray = cv2.resize(
            gray,
            None,
            fx=2,
            fy=2,
            interpolation=cv2.INTER_CUBIC,
        )

    return cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8),
    ).apply(gray)


def extract_text_from_image(uploaded_image) -> str:
    gray = _prepare_image(uploaded_image)

    config = (
        "--oem 3 --psm 6 "
        "-c preserve_interword_spaces=1"
    )

    text = pytesseract.image_to_string(
        gray,
        lang="eng",
        config=config,
    )

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return "\n".join(lines)


def extract_text_with_metadata(uploaded_image) -> dict:
    """Extract OCR text plus confidence and uncertain-word metadata."""
    gray = _prepare_image(uploaded_image)

    config = (
        "--oem 3 --psm 6 "
        "-c preserve_interword_spaces=1"
    )

    text = pytesseract.image_to_string(
        gray,
        lang="eng",
        config=config,
    )
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    data = pytesseract.image_to_data(
        gray,
        lang="eng",
        config=config,
        output_type=pytesseract.Output.DICT,
    )

    confidences = []
    uncertain_words = []

    for index, word in enumerate(data.get("text", [])):
        word = str(word).strip()
        if not word:
            continue

        try:
            confidence = float(data["conf"][index])
        except (IndexError, TypeError, ValueError):
            continue

        if confidence >= 0:
            confidences.append(confidence)

        if 0 <= confidence < 70:
            uncertain_words.append(word)

    average_confidence = (
        round(sum(confidences) / len(confidences), 1)
        if confidences else None
    )

    return {
        "text": "\n".join(lines),
        "average_confidence": average_confidence,
        "uncertain_words": sorted(set(uncertain_words)),
    }
