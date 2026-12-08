# PROMETHEUS-X LITE — Mini Steel Defect Inspection System

A lightweight Flask + OpenCV prototype that lets users upload a steel surface image, highlights visually unusual regions using basic image processing, and displays an inspection summary.

## Project Structure

- `app.py` — Flask web server (`/` upload page, `/inspect` processing & results)
- `inspector.py` — OpenCV anomaly highlighting logic
- `templates/` — HTML pages (`index.html`, `result.html`)
- `static/css/style.css` — Styling for the web interface
- `generate_samples.py` — Generates `samples/clean_steel.png` and `samples/defective_steel.png` for quick testing
- `requirements.txt` — Python dependencies

## Running in VS Code

1. Open this folder in VS Code.
2. Activate the virtual environment in the VS Code terminal:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
3. Start the Flask app:
   ```powershell
   python app.py
   ```
4. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser and upload an image (you can try the images in `samples/`).

## Limitations

- Uses basic OpenCV local background subtraction and thresholding, not a trained ML model.
- Intended for learning and demonstration only, not industrial quality-control decisions.
