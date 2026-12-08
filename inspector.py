"""OpenCV-based basic steel surface anomaly highlighter for PROMETHEUS-X LITE."""

from typing import Dict, List, Tuple
import cv2
import numpy as np


def inspect_steel_surface(image_path: str, output_path: str) -> Dict[str, object]:
    """Analyze a steel surface image and highlight visually unusual regions.

    Uses basic OpenCV filtering, local background subtraction, adaptive
    thresholding, and contour detection to flag areas that differ from their
    surrounding surface texture.
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not read image at: {image_path}")

    height, width = image.shape[:2]
    image_area = height * width

    # Convert to grayscale and smooth out fine surface grain
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Estimate local surface background using a large blur, then take absolute difference
    kernel_size = max(31, (min(width, height) // 10) | 1)
    background = cv2.GaussianBlur(blurred, (kernel_size, kernel_size), 0)
    diff = cv2.absdiff(blurred, background)

    # Enhance contrast of local deviations and threshold suspicious regions
    _, thresh = cv2.threshold(diff, 22, 255, cv2.THRESH_BINARY)

    # Clean up small speckles and connect nearby defect pixels
    morph_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, morph_kernel, iterations=2)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, morph_kernel, iterations=1)

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Filter contours by area so normal tiny texture noise is ignored
    min_area = max(80, int(image_area * 0.0005))
    max_area = int(image_area * 0.65)

    annotated = image.copy()
    overlay = image.copy()
    regions: List[Tuple[int, int, int, int, int]] = []

    for contour in contours:
        area = int(cv2.contourArea(contour))
        if area < min_area or area > max_area:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        regions.append((x, y, w, h, area))

        # Highlight contour interior lightly and draw a clear bounding box
        cv2.drawContours(overlay, [contour], -1, (0, 69, 255), -1)
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cv2.putText(
            annotated,
            f"Anomaly #{len(regions)}",
            (x, max(18, y - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 255),
            1,
            cv2.LINE_AA,
        )

    # Blend semi-transparent highlight overlay onto annotated image
    result_image = cv2.addWeighted(overlay, 0.25, annotated, 0.75, 0)
    cv2.imwrite(output_path, result_image)

    detected = len(regions) > 0
    message = (
        "Potential anomaly detected"
        if detected
        else "No obvious anomaly detected"
    )

    return {
        "detected": detected,
        "message": message,
        "region_count": len(regions),
        "regions": regions,
    }
