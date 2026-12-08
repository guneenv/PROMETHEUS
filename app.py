"""Flask web application for PROMETHEUS-X LITE: Mini Steel Defect Inspection System."""

import base64
from datetime import datetime
import json
import mimetypes
import os
import uuid
from flask import (
    Flask,
    Response,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from werkzeug.utils import secure_filename

from inspector import inspect_steel_surface

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
RESULT_FOLDER = os.path.join(BASE_DIR, "static", "results")
REPORT_FOLDER = os.path.join(BASE_DIR, "static", "reports")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}

app = Flask(__name__)
app.secret_key = "prometheus-x-lite-dev-key"
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB limit

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)
os.makedirs(REPORT_FOLDER, exist_ok=True)


def is_allowed_file(filename: str) -> bool:
    """Return True if the filename has a supported image extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def encode_image_data_uri(image_path: str) -> str:
    """Encode an image file as a base64 data URI for standalone HTML reports."""
    mime_type, _ = mimetypes.guess_type(image_path)
    mime_type = mime_type or "image/png"
    with open(image_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode("ascii")
    return f"data:{mime_type};base64,{encoded}"


@app.route("/", methods=["GET"])
def index():
    """Render the steel image upload page."""
    return render_template("index.html")


@app.route("/inspect", methods=["POST"])
def inspect():
    """Handle image upload, run OpenCV inspection, and display results."""
    if "steel_image" not in request.files:
        flash("Please choose a steel surface image to upload.")
        return redirect(url_for("index"))

    file = request.files["steel_image"]
    if not file or file.filename == "":
        flash("No file selected. Please upload an image.")
        return redirect(url_for("index"))

    if not is_allowed_file(file.filename):
        flash("Unsupported file format. Please upload PNG, JPG, JPEG, BMP, or WEBP.")
        return redirect(url_for("index"))

    original_name = secure_filename(file.filename)
    report_id = uuid.uuid4().hex[:8]
    saved_filename = f"{report_id}_{original_name}"

    upload_path = os.path.join(UPLOAD_FOLDER, saved_filename)
    result_filename = f"result_{saved_filename}"
    result_path = os.path.join(RESULT_FOLDER, result_filename)

    file.save(upload_path)

    try:
        inspection = inspect_steel_surface(upload_path, result_path)
    except ValueError:
        flash("Could not process the uploaded image. Please try another file.")
        return redirect(url_for("index"))

    inspected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report_data = {
        "report_id": report_id.upper(),
        "inspected_at": inspected_at,
        "original_filename": original_name,
        "upload_path": upload_path,
        "result_path": result_path,
        **inspection,
    }
    report_json_path = os.path.join(REPORT_FOLDER, f"{report_id}.json")
    with open(report_json_path, "w", encoding="utf-8") as report_file:
        json.dump(report_data, report_file, indent=2)

    return render_template(
        "result.html",
        report_id=report_id,
        report_code=report_data["report_id"],
        inspected_at=inspected_at,
        original_image=url_for("static", filename=f"uploads/{saved_filename}"),
        result_image=url_for("static", filename=f"results/{result_filename}"),
        original_filename=original_name,
        detected=inspection["detected"],
        message=inspection["message"],
        region_count=inspection["region_count"],
        regions=inspection["regions"],
        type_counts=inspection["type_counts"],
        primary_defect=inspection["primary_defect"],
        affected_pct=inspection["affected_pct"],
        image_dimensions=inspection["image_dimensions"],
    )


@app.route("/report/<report_id>", methods=["GET"])
def generate_report(report_id: str):
    """Render or download a standalone HTML inspection report."""
    safe_id = secure_filename(report_id).lower()
    report_json_path = os.path.join(REPORT_FOLDER, f"{safe_id}.json")
    if not os.path.exists(report_json_path):
        abort(404)

    with open(report_json_path, "r", encoding="utf-8") as report_file:
        report_data = json.load(report_file)

    if not os.path.exists(report_data["upload_path"]) or not os.path.exists(report_data["result_path"]):
        abort(404)

    html = render_template(
        "report.html",
        report=report_data,
        original_data_uri=encode_image_data_uri(report_data["upload_path"]),
        result_data_uri=encode_image_data_uri(report_data["result_path"]),
    )

    if request.args.get("download") == "1":
        return Response(
            html,
            mimetype="text/html",
            headers={
                "Content-Disposition": f"attachment; filename=prometheus_report_{safe_id}.html"
            },
        )
    return html


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
