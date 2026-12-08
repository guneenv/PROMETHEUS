# PROMETHEUS-X LITE

**Mini Steel Defect Inspection System**

PROMETHEUS-X LITE is a lightweight computer-vision web prototype for steel surface inspection. Users can upload an image of a steel surface, analyze it with OpenCV local background subtraction, classify candidate anomalies by shape and contrast heuristics, and export a standalone inspection report.

> **Disclaimer:** This prototype uses classical OpenCV image processing rather than a trained machine-learning model. It is intended for learning and demonstration only, not real industrial quality-control decisions.

---

## Features

1. **Steel Surface Upload**
   - Supports `PNG`, `JPG`, `JPEG`, `BMP`, and `WEBP` images (up to 10 MB).
   - Warm-minimalist editorial web interface built with HTML and CSS.

2. **OpenCV Anomaly Highlighting**
   - Converts the uploaded image to grayscale and smooths fine surface grain with Gaussian blur.
   - Performs local background subtraction and binary thresholding to isolate areas that differ from their surroundings.
   - Applies morphological filtering and area-based contour filtering to reduce noise.

3. **Heuristic Defect-Type Classification**
   - Classifies each flagged contour into one of four categories using aspect ratio, circularity, solidity, area share, and local brightness contrast:
     - **Linear Scratch**
     - **Pit / Inclusion**
     - **Surface Patch / Stain**
     - **Surface Irregularity**
   - Displays a summary metrics strip (Candidate Regions, Primary Defect Type, Affected Surface %, Image Resolution) and a per-region breakdown table.

4. **Inspection Report Generation**
   - **Download Report (`.html`)**: Generates a self-contained HTML report with embedded base64 original and processed images, timestamp, report ID, and defect breakdown table.
   - **Print / Save PDF**: Print-friendly layout via `@media print` styling.

---

## Technology Stack

| Component | Technology |
| --- | --- |
| Frontend | HTML, CSS, minimal JavaScript |
| Backend | Python, Flask |
| Image Processing | OpenCV (`opencv-python`), NumPy |

---

## Project Structure

```text
FOUR CODE/
├── app.py                  # Flask server (/ upload, /inspect analysis, /report/<id> export)
├── inspector.py            # OpenCV anomaly detection & heuristic defect classification
├── generate_samples.py     # Generates synthetic clean & defective steel test images
├── requirements.txt        # Python dependencies (flask, opencv-python, numpy)
├── samples/
│   ├── clean_steel.png
│   └── defective_steel.png
├── static/
│   └── css/
│       └── style.css       # Warm-minimalist editorial & print stylesheet
└── templates/
    ├── index.html          # Specimen upload page
    ├── result.html         # Inspection results & defect breakdown page
    └── report.html         # Standalone downloadable HTML report template
```

---

## System Workflow

```text
User
  │
  ▼
HTML Upload Page (/)
  │
  ▼
Flask Backend (/inspect)
  │
  ▼
OpenCV Processing & Defect Classification (inspector.py)
  │
  ├──► Inspection Result Page (result.html)
  │
  └──► Standalone Report (/report/<report_id>)
```

---

## Running in VS Code

1. Open the `FOUR CODE` folder in VS Code.
2. Open the integrated terminal (`Ctrl+`` `) and activate or use the virtual environment:
   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```
3. Open **http://127.0.0.1:5000** in your browser.
4. Upload an image (you can test immediately with `samples/clean_steel.png` or `samples/defective_steel.png`).

---

## Limitations & Future Enhancements

### Limitations
- Uses classical thresholding and shape heuristics, not a trained ML/DL model.
- Lighting gradients or normal brushed textures may be flagged as anomalies.

### Future Enhancements
- Train or integrate a dedicated steel-defect detection model (e.g., YOLO / U-Net).
- Add confidence scores and human-in-the-loop review status.
- Store inspection history in a database.
