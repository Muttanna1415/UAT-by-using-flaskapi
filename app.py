from flask import (
    Flask, request, render_template, redirect,
    url_for, flash, send_file, session
)
from pathlib import Path
import tempfile
import io

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from docx import Document

from parser import Dpdf_text_parser
from chroma_interface import insert2chroma, query2chroma

app = Flask(__name__)
app.secret_key = "dev-secret"

UPLOAD_DIR = Path(tempfile.gettempdir()) / "uat_uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------------------------------
# QUERY TEMPLATES
# -----------------------------------------------------
QUERY_TEMPLATES = {
    "SIGNUP": "Generate UAT test cases for user signup and registration.",
    "OTP": "Generate UAT test cases for OTP verification.",
    "PAYMENT": "Generate UAT test cases for payment processing.",
    "ORDER": "Generate UAT test cases for order placement.",
    "DASHBOARD": "Generate UAT test cases for dashboard access."
}

# -----------------------------------------------------
# AI-LIKE STEP GENERATOR  ✅ FIXED INDENTATION
# -----------------------------------------------------
def ai_generate_steps(text):
    return [
        "Launch the application",
        "Navigate to the relevant module",
        "Enter valid and invalid inputs as per requirement",
        "Submit the request",
        "Verify system response",
        "Validate error handling and messages"
    ]

# -----------------------------------------------------
# TEST CASE GENERATOR
# -----------------------------------------------------
def generate_test_cases(texts, module):
    cases = []
    for i, text in enumerate(texts, start=1):
        cases.append({
            "id": f"TC_{module}_{i:03}",
            "description": text[:150] + ("..." if len(text) > 150 else ""),
            "steps": ai_generate_steps(text),
            "expected": "System should meet the defined business requirement"
        })
    return cases

# -----------------------------------------------------
# HOME
# -----------------------------------------------------
@app.route("/", methods=["GET"])
def index():
    return render_template(
        "index.html",
        attach_result=None,
        test_cases=None,
        project=""
    )

# -----------------------------------------------------
# MAIN FLOW
# -----------------------------------------------------
@app.route("/run", methods=["POST"])
def run():
    file = request.files.get("pdf_file")
    project = request.form.get("project", "").strip()
    doc_no = request.form.get("doc_no", "").strip()
    template_key = request.form.get("query_template", "SIGNUP")

    if not file or not file.filename:
        flash("Please upload a PDF", "error")
        return redirect(url_for("index"))

    save_path = UPLOAD_DIR / file.filename
    file.save(save_path)

    try:
        text = Dpdf_text_parser(save_path)
    except Exception as e:
        flash(f"PDF extraction failed: {e}", "error")
        return redirect(url_for("index"))

    doc_id = f"{project}::{doc_no or save_path.stem}"

    insert2chroma(text, project or "default", doc_id)

    query_text = QUERY_TEMPLATES.get(template_key)
    matches = query2chroma(query_text, project=project or None, top_k=5)

    texts = [m["text"] for m in matches]
    test_cases = generate_test_cases(texts, template_key)

    session["test_cases"] = test_cases

    return render_template(
        "index.html",
        attach_result={"saved_id": doc_id},
        test_cases=test_cases,
        project=project
    )

# -----------------------------------------------------
# PDF DOWNLOAD
# -----------------------------------------------------
@app.route("/download/pdf")
def download_pdf():
    cases = session.get("test_cases")
    if not cases:
        return redirect(url_for("index"))

    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 40

    for tc in cases:
        if y < 120:
            pdf.showPage()
            y = h - 40

        pdf.drawString(40, y, tc["id"])
        y -= 14
        pdf.drawString(40, y, tc["description"])
        y -= 14

        for s in tc["steps"]:
            pdf.drawString(60, y, f"- {s}")
            y -= 14

        pdf.drawString(40, y, f"Expected: {tc['expected']}")
        y -= 28

    pdf.save()
    buf.seek(0)

    return send_file(
        buf,
        as_attachment=True,
        download_name="UAT_Test_Cases.pdf",
        mimetype="application/pdf"
    )

# -----------------------------------------------------
# WORD DOWNLOAD
# -----------------------------------------------------
@app.route("/download/word")
def download_word():
    cases = session.get("test_cases")
    if not cases:
        return redirect(url_for("index"))

    doc = Document()
    doc.add_heading("UAT Test Cases", 1)

    for tc in cases:
        doc.add_heading(tc["id"], 2)
        doc.add_paragraph(tc["description"])
        for s in tc["steps"]:
            doc.add_paragraph(s, style="List Bullet")
        doc.add_paragraph(f"Expected: {tc['expected']}")

    out = io.BytesIO()
    doc.save(out)
    out.seek(0)

    return send_file(
        out,
        as_attachment=True,
        download_name="UAT_Test_Cases.docx",
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

# -----------------------------------------------------
# RUN
# -----------------------------------------------------
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
