"""Generate synthetic steel surface sample images for testing PROMETHEUS-X LITE."""

import os
import cv2
import numpy as np


def create_brushed_steel(width: int = 640, height: int = 420) -> np.ndarray:
    """Create a realistic brushed-steel texture image."""
    rng = np.random.default_rng(42)
    base = np.full((height, width), 145, dtype=np.float32)

    # Horizontal brushed-metal streaks
    streaks = rng.normal(0, 8, size=(height, 1)).astype(np.float32)
    base += streaks
    fine_noise = rng.normal(0, 4, size=(height, width)).astype(np.float32)
    steel = np.clip(base + fine_noise, 0, 255).astype(np.uint8)
    return cv2.cvtColor(steel, cv2.COLOR_GRAY2BGR)


def main() -> None:
    samples_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples")
    os.makedirs(samples_dir, exist_ok=True)

    # 1. Clean steel sample
    clean = create_brushed_steel()
    cv2.imwrite(os.path.join(samples_dir, "clean_steel.png"), clean)

    # 2. Defective steel sample (scratch + dark pit/inclusion)
    defective = create_brushed_steel()
    cv2.line(defective, (120, 110), (410, 230), (45, 45, 45), 4)
    cv2.circle(defective, (490, 300), 22, (55, 50, 48), -1)
    cv2.GaussianBlur(defective, (3, 3), 0, dst=defective)
    cv2.imwrite(os.path.join(samples_dir, "defective_steel.png"), defective)

    print("Sample images created in:", samples_dir)


if __name__ == "__main__":
    main()
