"""
mapper.py – Maps extracted document text to form fields using Ollama (local AI).
No API key required. Runs fully offline on your machine.
"""

import json
import re
import ollama


# ---------------------------------------------------------------------------
# Form field definitions
# ---------------------------------------------------------------------------

FORM_FIELDS = [
    {"key": "full_name",       "label": "Full Name"},
    {"key": "email",           "label": "Email Address"},
    {"key": "phone",           "label": "Phone Number"},
    {"key": "date_of_birth",   "label": "Date of Birth"},
    {"key": "address",         "label": "Street Address"},
    {"key": "city",            "label": "City"},
    {"key": "state",           "label": "State / Province"},
    {"key": "zip_code",        "label": "ZIP / Postal Code"},
    {"key": "country",         "label": "Country"},
    {"key": "nationality",     "label": "Nationality"},
    {"key": "gender",          "label": "Gender"},
    {"key": "occupation",      "label": "Occupation / Job Title"},
    {"key": "employer",        "label": "Employer / Company"},
    {"key": "education",       "label": "Highest Education"},
    {"key": "linkedin",        "label": "LinkedIn URL"},
    {"key": "website",         "label": "Personal Website / Portfolio"},
    {"key": "skills",          "label": "Skills"},
    {"key": "summary",         "label": "Professional Summary"},
]

FIELD_KEYS = [f["key"] for f in FORM_FIELDS]

# Ollama model to use — must be pulled first via: ollama pull llama3.2
OLLAMA_MODEL = "llama3.2"


# ---------------------------------------------------------------------------
# Prompt builder
# ---------------------------------------------------------------------------

def _build_prompt(text: str) -> str:
    fields_list = "\n".join(
        f'  "{f["key"]}": "<{f["label"]}>"' for f in FORM_FIELDS
    )
    return f"""You are an intelligent form-filling assistant.

Below is text extracted from a document (resume, CV, ID card, or similar).
Your job is to extract values for the following form fields and return them as
a valid JSON object.

Rules:
- Return ONLY a raw JSON object — no markdown fences, no explanation, no extra text.
- Every key from the list below MUST appear in the output.
- If a field cannot be found in the document, set its value to an empty string "".
- For the "skills" field, return a comma-separated string of skills.
- Keep values concise and factual; do not invent information.

Required JSON keys:
{{
{fields_list}
}}

Document text:
\"\"\"
{text[:4000]}
\"\"\"

JSON output:"""


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def map_fields_with_claude(extracted_text: str) -> dict:
    """
    Use a local Ollama model to map extracted document text to form fields.
    Requires Ollama to be running: https://ollama.com
    Pull the model once with: ollama pull llama3.2
    """
    prompt = _build_prompt(extracted_text)

    try:
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0},   # deterministic output
        )
        raw = response["message"]["content"].strip()
    except Exception as e:
        raise RuntimeError(
            f"Ollama error: {e}\n"
            "Make sure Ollama is running (ollama serve) and the model is pulled "
            f"(ollama pull {OLLAMA_MODEL})."
        )

    # Strip any accidental markdown fences
    raw = re.sub(r"^```(?:json)?", "", raw, flags=re.IGNORECASE).strip()
    raw = re.sub(r"```$", "", raw).strip()

    # Extract only the JSON object if there's surrounding text
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if match:
        raw = match.group(0)

    try:
        field_values = json.loads(raw)
    except json.JSONDecodeError:
        field_values = {key: "" for key in FIELD_KEYS}

    # Ensure every expected key is present
    for key in FIELD_KEYS:
        if key not in field_values:
            field_values[key] = ""

    # Coerce all values to strings
    return {k: str(v) if v is not None else "" for k, v in field_values.items()}


# ---------------------------------------------------------------------------
# Expose field definitions for the frontend
# ---------------------------------------------------------------------------

def get_form_fields():
    return FORM_FIELDS