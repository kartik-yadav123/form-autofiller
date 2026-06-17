# Intelligent Form Auto-Filler

Upload a PDF, DOCX, or image document and let Claude extract and map your information to a form automatically.

---

## Features

- **Document Upload** — PDF, DOCX, PNG, JPG, JPEG (up to 16 MB)
- **Text Extraction** — pdfplumber for PDFs, python-docx for Word files, Tesseract OCR for images
- **AI Field Mapping** — Claude API maps extracted text to 18 form fields
- **Editable Form** — Review and correct any auto-populated value before submitting
- **Submission Preview** — Final data displayed in a clean confirmation view

---

## Project Structure

```
form-autofiller/
├── app.py              # Flask application & routes
├── extractor.py        # PDF / DOCX / image text extraction
├── mapper.py           # Claude API field mapping
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html      # Single-page UI
├── static/
│   ├── css/style.css
│   └── js/app.js
├── sample_docs/
│   ├── sample_resume.pdf
│   └── sample_profile.docx
└── uploads/            # Temporary upload directory (auto-created)
```

---

## Prerequisites

| Requirement | Notes |
|---|---|
| Python 3.9+ | `python3 --version` |
| Tesseract OCR | See installation below |

### Install Tesseract

**Ubuntu / Debian**
```bash
sudo apt-get install tesseract-ocr
```

**macOS**
```bash
brew install tesseract
```

**Windows**
Download the installer from https://github.com/UB-Mannheim/tesseract/wiki

---

## Setup

```bash
# 1. Clone / download the project
cd form-autofiller

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

Open http://localhost:5000 in your browser.

---

## Usage

1. **Upload** — Drag and drop a document, or click "Browse files". Try the "Resume PDF" or "Profile DOCX" sample buttons.
2. **Extract** — Click "Extract & Fill Form". The app sends your document to the backend for text extraction and Claude AI for field mapping.
3. **Review** — Check the auto-populated form. Highlighted fields (purple border) were filled automatically; edit any value you need to correct.
4. **Submit** — Click "Submit Form" to see the final data confirmation.

---
Install Tesseract
Ubuntu / Debian
bashsudo apt-get install tesseract-ocr
macOS
bashbrew install tesseract
Windows

Download the installer from https://github.com/UB-Mannheim/tesseract/wiki
Install Ollama & LLaMA 3.2
Step 1 — Download and install Ollama from https://ollama.com/download
Step 2 — Pull the LLaMA 3.2 model (one-time, ~2 GB download):
bashollama pull llama3.2

Setup
bash# 1. Download and extract the project
cd form-autofiller

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
Open http://localhost:5000 in your browser.

Note: Ollama must be running in the background before starting the app. If you installed the Ollama desktop app, it starts automatically with your system.


## Usage

Upload — Drag and drop a document, or click "Browse files". Try the "Resume PDF" or "Profile DOCX" sample buttons.
Extract — Click "Extract & Fill Form". The app extracts text and runs it through LLaMA 3.2 locally.
Review — Check the auto-populated form. Highlighted fields (purple border) were filled automatically; edit any value you need to correct.
Submit — Click "Submit Form" to see the final data confirmation.




## Supported Form Fields

| Field | Field |
|---|---|
| Full Name | City |
| Email Address | State / Province |
| Phone Number | ZIP / Postal Code |
| Date of Birth | Country |
| Gender | Nationality |
| Street Address | Occupation / Job Title |
| Employer / Company | Highest Education |
| LinkedIn URL | Personal Website |
| Skills | Professional Summary |

---

## Dependencies

| Package | Purpose |
|---|---|
| Flask | Web framework |
| pdfplumber | PDF text extraction |
| python-docx | DOCX text extraction |
| pytesseract | OCR for images |
| Pillow | Image pre-processing |
| requests | Claude API calls |
| werkzeug | File upload security |
