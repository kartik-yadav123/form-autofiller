"""
extractor.py – Text extraction from PDF, DOCX, and image files.

Each extractor returns a plain-text string.
"""

import os
from pathlib import Path

# PDF extraction
import pdfplumber

# DOCX extraction
from docx import Document as DocxDocument

# OCR for images
from PIL import Image
import pytesseract


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def extract_text(filepath: str) -> str:
    """
    Dispatch to the correct extractor based on file extension and return the
    extracted text as a single string.
    """
    ext = Path(filepath).suffix.lower().lstrip(".")

    extractors = {
        "pdf": _extract_pdf,
        "docx": _extract_docx,
        "png": _extract_image,
        "jpg": _extract_image,
        "jpeg": _extract_image,
    }

    if ext not in extractors:
        raise ValueError(f"Unsupported file type: .{ext}")

    return extractors[ext](filepath)


# ---------------------------------------------------------------------------
# Private extractors
# ---------------------------------------------------------------------------

def _extract_pdf(filepath: str) -> str:
    """Extract text from all pages of a PDF using pdfplumber."""
    pages_text = []
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                pages_text.append(text)
    return "\n".join(pages_text)


def _extract_docx(filepath: str) -> str:
    """Extract text from all paragraphs and tables in a DOCX file."""
    doc = DocxDocument(filepath)
    parts = []

    # Paragraphs
    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)

    # Tables
    for table in doc.tables:
        for row in table.rows:
            row_text = " | ".join(
                cell.text.strip() for cell in row.cells if cell.text.strip()
            )
            if row_text:
                parts.append(row_text)

    return "\n".join(parts)


def _extract_image(filepath: str) -> str:
    """
    Run Tesseract OCR on an image file and return the extracted text.
    The image is pre-processed to improve OCR accuracy.
    """
    image = Image.open(filepath)

    # Convert to RGB to handle RGBA / palette images
    if image.mode not in ("RGB", "L"):
        image = image.convert("RGB")

    # Scale up small images – Tesseract works better at ~300 DPI equivalent
    width, height = image.size
    if width < 1000:
        scale = 1000 / width
        image = image.resize(
            (int(width * scale), int(height * scale)), Image.LANCZOS
        )

    # Convert to greyscale for OCR
    image = image.convert("L")

    text = pytesseract.image_to_string(image, lang="eng")
    return text
