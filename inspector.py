"""OpenCV-based steel surface anomaly detection and heuristic classification."""

import math
from typing import Dict, List
import cv2
import numpy as np


def classify_defect_region(
    contour: np.ndarray,
    gray: np.ndarray,
    background: np.ndarray,
    x: int,
    y: int,
    w: int,
    h: int,
    area: int,
    image_area: int,
) -> str:
    """Classify a candidate anomaly contour using shape and local contrast heuristics."""
    short_side = max(1, min(w, h))
    long_side = max(w, h)
    aspect_ratio = long_side / short_side

    perimeter = cv2.arcLength(contour, True)
    circularity = (4.0 * math.pi * area) / max(1.0, perimeter * perimeter)

    hull = cv2.convexHull(contour)
    hull_area = max(1.0, cv2.contourArea(hull))
    solidity = area / hull_area

    # Compare region brightness against local background
    mask = np.zeros(gray.shape, dtype=np.uint8)
    cv2.drawContours(mask, [contour], -1, 255, -1)
    mean_fg = cv2.mean(gray, mask=mask)[0]
    mean_bg = cv2.mean(background, mask=mask)[0]
    is_darker = mean_fg < (mean_bg - 8)

    area_ratio = area / max(1, image_area)

    if aspect_ratio >= 2.8 or (circularity < 0.28 and long_side > 40):
        return "Linear Scratch"
    if area_ratio >= 0.015 or solidity < 0.55:
        return "Surface Patch / Stain"
    if is_darker and aspect_ratio < 2.2:
        return "Pit / Inclusion"
    return "Surface Irregularity"


def inspect_steel_surface(image_path: str, output_path: str) -> Dict[str, object]:
    """Analyze a steel surface image, highlight anomalies, and classify defect types."""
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

    # Threshold local deviations
    _, thresh = cv2.threshold(diff, 22, 255, cv2.THRESH_BINARY)

    # Clean up small speckles and connect nearby defect pixels
    morph_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, morph_kernel, iterations=2)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, morph_kernel, iterations=1)

    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    min_area = max(80, int(image_area * 0.0005))
    max_area = int(image_area * 0.65)

    annotated = image.copy()
    overlay = image.copy()
    regions: List[Dict[str, object]] = []
    type_counts: Dict[str, int] = {}
    total_anomaly_area = 0

    for contour in contours:
        area = int(cv2.contourArea(contour))
        if area < min_area or area > max_area:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        defect_type = classify_defect_region(
            contour, gray, background, x, y, w, h, area, image_area
        )

        region_id = len(regions) + 1
        area_pct = round((area / image_area) * 100.0, 2)
        total_anomaly_area += area
        type_counts[defect_type] = type_counts.get(defect_type, 0) + 1

        regions.append(
            {
                "id": region_id,
                "defect_type": defect_type,
                "x": x,
                "y": y,
                "w": w,
                "h": h,
                "area": area,
                "area_pct": area_pct,
            }
        )

        # Highlight contour interior lightly and draw a clear bounding box
        cv2.drawContours(overlay, [contour], -1, (0, 69, 255), -1)
        cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cv2.putText(
            annotated,
            f"#{region_id} {defect_type}",
            (x, max(18, y - 6)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (0, 0, 255),
            1,
            cv2.LINE_AA,
        )

    result_image = cv2.addWeighted(overlay, 0.25, annotated, 0.75, 0)
    cv2.imwrite(output_path, result_image)

    detected = len(regions) > 0
    message = (
        "Potential anomaly detected"
        if detected
        else "No obvious anomaly detected"
    )
    affected_pct = round((total_anomaly_area / image_area) * 100.0, 2)
    primary_defect = (
        max(type_counts.items(), key=lambda item: item[1])[0]
        if type_counts
        else "None"
    )

    return {
        "detected": detected,
        "message": message,
        "region_count": len(regions),
        "regions": regions,
        "type_counts": type_counts,
        "primary_defect": primary_defect,
        "affected_pct": affected_pct,
        "image_dimensions": f"{width} x {height} px",
    }
