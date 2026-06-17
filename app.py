"""
Intelligent Form Auto-Filler Application
Flask backend with PDF, DOCX, and OCR support
"""

import os
import json
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename

from extractor import extract_text
from mapper import map_fields_with_claude

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
ALLOWED_EXTENSIONS = {"pdf", "docx", "png", "jpg", "jpeg"}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def allowed_file(filename: str) -> bool:
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    """
    Accepts a document upload, extracts text, maps it to form fields via
    Claude, and returns the populated field values as JSON.
    """
    if "document" not in request.files:
        return jsonify({"error": "No file part in request"}), 400

    file = request.files["document"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({
            "error": (
                "Unsupported file type. "
                "Please upload a PDF, DOCX, PNG, JPG, or JPEG file."
            )
        }), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(filepath)

    try:
        # Step 1 – extract raw text from the document
        extracted_text = extract_text(filepath)

        if not extracted_text.strip():
            return jsonify({
                "error": (
                    "Could not extract any text from the document. "
                    "Please ensure the file contains readable content."
                )
            }), 422

        # Step 2 – map extracted text to form fields via Claude API
        field_values = map_fields_with_claude(extracted_text)

        return jsonify({
            "success": True,
            "extracted_text": extracted_text[:2000],   # preview (truncated)
            "field_values": field_values,
        })

    except Exception as exc:
        return jsonify({"error": f"Processing failed: {str(exc)}"}), 500

    finally:
        # Clean up the uploaded file after processing
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route("/submit", methods=["POST"])
def submit():
    """
    Receives the final (possibly user-edited) form data and returns it as
    a confirmation payload.  No database or persistence is involved.
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "No data received"}), 400

    return jsonify({
        "success": True,
        "message": "Form submitted successfully!",
        "submitted_data": data,
    })


@app.route("/sample/<filename>")
def sample_file(filename):
    """Serve pre-built sample documents for demonstration."""
    return send_from_directory(
        os.path.join(os.path.dirname(__file__), "sample_docs"), filename
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5000)
