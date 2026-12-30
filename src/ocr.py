
import cv2
import numpy as np
import pytesseract

from PIL import Image


def extract_text_from_image(uploaded_image) -> str:
    # Load screenshot
    image = Image.open(uploaded_image).convert("RGB")
    image_array = np.array(image)

    # Convert to grayscale
    gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)

    # Upscale for better text recognition
    height, width = gray.shape
    if width < 1200:
        scale = 2
        gray = cv2.resize(
            gray,
            None,
            fx=scale,
            fy=scale,
            interpolation=cv2.INTER_CUBIC,
        )

    # Improve contrast while preserving text details
    gray = cv2.createCLAHE(
        clipLimit=2.0,
        tileGridSize=(8, 8),
    ).apply(gray)

    # OCR with WhatsApp-style text layout
    config = (
        "--oem 3 --psm 6 "
        "-c preserve_interword_spaces=1"
    )

    text = pytesseract.image_to_string(
        gray,
        lang="eng",
        config=config,
    )

    # Clean OCR output without removing currency symbols
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # Keep detected timestamps and message lines in order
    cleaned_text = "\n".join(lines)

    return cleaned_text
