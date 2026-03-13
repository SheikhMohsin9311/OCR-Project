"""
PDF to Text Converter — Batch Mode
Processes ALL PDFs in the same directory as this script.
Handles both regular and scanned/image-based PDFs using OCR.

Setup (run once):
    pip install pypdf pdf2image pytesseract pillow --break-system-packages
    sudo apt install tesseract-ocr poppler-utils
"""

import sys
import os
import glob
import subprocess

# ── Install required libraries if missing ─────────────────────────────────────
def install(package):
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", package, "-q", "--break-system-packages"
    ])

for pkg in ["pypdf", "pdf2image", "pytesseract", "pillow"]:
    try:
        __import__(pkg.replace("-", "_"))
    except ImportError:
        print(f"Installing {pkg}...")
        install(pkg)

# ── Imports ───────────────────────────────────────────────────────────────────
from pypdf import PdfReader
import pytesseract
from pdf2image import convert_from_path

# ── Configuration ─────────────────────────────────────────────────────────────
DPI = 500        # Higher = better OCR quality but slower
LANGUAGE = "eng" # Tesseract language code


def is_scanned_pdf(pdf_path: str, sample_pages: int = 3) -> bool:
    """Returns True if the PDF appears to be image/scanned based."""
    reader = PdfReader(pdf_path)
    pages_to_check = min(sample_pages, len(reader.pages))
    total_text = "".join(reader.pages[i].extract_text() or "" for i in range(pages_to_check))
    return len(total_text.strip()) < 50


def extract_text_direct(pdf_path: str) -> str:
    """Direct text extraction for text-based PDFs."""
    reader = PdfReader(pdf_path)
    total = len(reader.pages)
    print(f"  Extracting text from {total} pages (text-based)...")
    all_text = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        all_text.append(f"--- Page {i + 1} ---\n{text}")
        print(f"  Page {i + 1}/{total}", end="\r")
    print()
    return "\n\n".join(all_text)


def extract_text_ocr(pdf_path: str, dpi: int = 300, lang: str = "eng") -> str:
    """OCR-based extraction for scanned/image PDFs."""
    print(f"  Converting to images at {dpi} DPI...")
    images = convert_from_path(pdf_path, dpi=dpi)
    total = len(images)
    print(f"  Running OCR on {total} pages...")
    all_text = []
    for i, image in enumerate(images):
        image = image.convert("L")  # Grayscale improves OCR accuracy
        text = pytesseract.image_to_string(image, lang=lang, config="--psm 6")
        all_text.append(f"--- Page {i + 1} ---\n{text}")
        print(f"  Page {i + 1}/{total}", end="\r")
    print()
    return "\n\n".join(all_text)


def pdf_to_text(pdf_path: str, output_path: str):
    scanned = is_scanned_pdf(pdf_path)
    if scanned:
        print("  Type: Scanned — using OCR")
        text = extract_text_ocr(pdf_path, dpi=DPI, lang=LANGUAGE)
    else:
        print("  Type: Text-based — using direct extraction")
        text = extract_text_direct(pdf_path)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"  Saved → {output_path}  ({len(text):,} characters)\n")


# ── Batch process all PDFs in the script's directory ──────────────────────────
if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_files = sorted(glob.glob(os.path.join(script_dir, "*.pdf")))

    if not pdf_files:
        print("No PDF files found in the current directory.")
        sys.exit(0)

    print(f"Found {len(pdf_files)} PDF(s) to process:\n")
    for f in pdf_files:
        print(f"  • {os.path.basename(f)}")
    print()

    for i, pdf_path in enumerate(pdf_files, 1):
        name = os.path.splitext(os.path.basename(pdf_path))[0]
        output_path = os.path.join(script_dir, f"{name}_output.txt")
        print(f"[{i}/{len(pdf_files)}] Processing: {os.path.basename(pdf_path)}")
        try:
            pdf_to_text(pdf_path, output_path)
        except Exception as e:
            print(f"  ✗ Error: {e}\n")

    print("All done!")