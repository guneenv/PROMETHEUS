"""Flask web application for PROMETHEUS-X LITE: Mini Steel Defect Inspection System."""

import os
import uuid
from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from inspector import inspect_steel_surface

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
RESULT_FOLDER = os.path.join(BASE_DIR, "static", "results")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}

app = Flask(__name__)
app.secret_key = "prometheus-x-lite-dev-key"
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB limit

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULT_FOLDER, exist_ok=True)


def is_allowed_file(filename: str) -> bool:
    """Return True if the filename has a supported image extension."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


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
    unique_id = uuid.uuid4().hex[:8]
    saved_filename = f"{unique_id}_{original_name}"

    upload_path = os.path.join(UPLOAD_FOLDER, saved_filename)
    result_filename = f"result_{saved_filename}"
    result_path = os.path.join(RESULT_FOLDER, result_filename)

    file.save(upload_path)

    try:
        inspection = inspect_steel_surface(upload_path, result_path)
    except ValueError:
        flash("Could not process the uploaded image. Please try another file.")
        return redirect(url_for("index"))

    return render_template(
        "result.html",
        original_image=url_for("static", filename=f"uploads/{saved_filename}"),
        result_image=url_for("static", filename=f"results/{result_filename}"),
        original_filename=original_name,
        detected=inspection["detected"],
        message=inspection["message"],
        region_count=inspection["region_count"],
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
