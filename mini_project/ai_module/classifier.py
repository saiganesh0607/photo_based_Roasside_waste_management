"""
============================================================
ai_module/classifier.py
Roadside Waste Management System — AI Classification Module
============================================================

APPROACH: Classical Computer Vision (No external model file needed)
  - Uses only: opencv-python, numpy, Pillow (all pre-installed)
  - Extracts HSV color histograms, edge density, texture
    roughness, dark-region analysis, and saturation stats.
  - Derives a severity score (1–10) and suggested priority.

CATEGORIES DETECTED
  - Garbage   : High colour variance, brown/green hues, rough texture
  - Pothole   : Grey asphalt tones, depression-like edge pattern
  - Manhole   : Dark circular region, uniform dark mass, low colour

SEVERITY SCORE (1–10)
  - 8–10 → High   priority (immediate action needed)
  - 5–7  → Medium priority (attention within 24 h)
  - 1–4  → Low    priority (routine cleanup)

============================================================
"""

import os
import cv2
import numpy as np
from PIL import Image


# ── Constants ──────────────────────────────────────────────

# Target size for all analysis (resize for consistency + speed)
ANALYSIS_SIZE = (224, 224)

# HSV colour range definitions (H: 0-179 in OpenCV, S/V: 0-255)
HSV_RANGES = {
    # Earthy/organic colours — Garbage indicator
    "brown_dark":  ([8,  40, 20],  [25, 255, 140]),
    "brown_mid":   ([8,  30, 80],  [22, 255, 200]),
    "green_waste": ([35, 40, 30],  [85, 255, 180]),
    "yellow_waste":([20, 60, 100], [35, 255, 255]),
    "mixed_color": ([0,  60,  60], [179, 255, 255]),  # any saturated colour

    # Asphalt/concrete — Pothole/Manhole indicator
    "grey_asphalt":([0,   0,  40], [179,  40, 180]),

    # Very dark region — Manhole indicator
    "very_dark":   ([0,   0,   0], [179, 255,  55]),
}


# ── Utility: Resize & Load ─────────────────────────────────

def _load_bgr(image_path: str):
    """Load image as BGR numpy array, resized to ANALYSIS_SIZE."""
    img = cv2.imread(image_path)
    if img is None:
        # Fallback via Pillow (handles more formats)
        pil = Image.open(image_path).convert("RGB")
        img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    img = cv2.resize(img, ANALYSIS_SIZE)
    return img


# ── Feature 1: HSV Colour Mask Ratios ─────────────────────

def _hsv_ratios(hsv: np.ndarray) -> dict:
    """
    Returns the fraction of pixels matching each HSV range.
    Total pixels = ANALYSIS_SIZE[0] * ANALYSIS_SIZE[1].
    """
    total = hsv.shape[0] * hsv.shape[1]
    ratios = {}
    for name, (lo, hi) in HSV_RANGES.items():
        lower = np.array(lo, dtype=np.uint8)
        upper = np.array(hi, dtype=np.uint8)
        mask  = cv2.inRange(hsv, lower, upper)
        ratios[name] = np.count_nonzero(mask) / total
    return ratios


# ── Feature 2: Edge Density ────────────────────────────────

def _edge_density(gray: np.ndarray) -> float:
    """
    Fraction of pixels that are edges (Canny).
    High edge density + rough pattern → Garbage or Pothole.
    """
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges   = cv2.Canny(blurred, 50, 150)
    return np.count_nonzero(edges) / (gray.shape[0] * gray.shape[1])


# ── Feature 3: Texture Roughness (Laplacian Variance) ─────

def _texture_roughness(gray: np.ndarray) -> float:
    """
    Laplacian variance — higher = rougher/noisier texture.
    Garbage scenes are very rough; manhole is smooth & dark.
    Normalised to [0, 1] range (clamp at 5000).
    """
    lap_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    return min(lap_var / 5000.0, 1.0)


# ── Feature 4: Circular Dark Region (Manhole Shape) ────────

def _circular_dark_score(gray: np.ndarray, dark_ratio: float) -> float:
    """
    Detects large circular dark contours typical of manhole covers.
    Returns a score 0–1 (higher = more manhole-like).
    """
    if dark_ratio < 0.08:
        return 0.0

    # Threshold: keep very dark pixels
    _, thresh = cv2.threshold(gray, 60, 255, cv2.THRESH_BINARY_INV)

    # Morphological close to fill gaps
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0

    best_score = 0.0
    img_area   = gray.shape[0] * gray.shape[1]

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < img_area * 0.04:          # ignore tiny blobs
            continue
        perimeter = cv2.arcLength(cnt, True)
        if perimeter == 0:
            continue
        # Circularity = 4π·Area / Perimeter²  (1.0 = perfect circle)
        circularity = (4 * np.pi * area) / (perimeter ** 2)
        # Also favour contours that cover a significant fraction of the image
        coverage    = area / img_area
        score       = circularity * min(coverage * 5, 1.0)
        best_score  = max(best_score, score)

    return min(best_score, 1.0)


# ── Feature 5: Colour Saturation Stats ────────────────────

def _saturation_stats(hsv: np.ndarray) -> dict:
    """
    Returns mean and std of the Saturation channel.
    Low saturation → grey/concrete (road-related).
    High saturation → organic waste, vegetation, mixed garbage.
    """
    s_channel = hsv[:, :, 1].astype(np.float32)
    return {
        "mean": float(np.mean(s_channel)),
        "std":  float(np.std(s_channel)),
    }


# ── Feature 6: Brightness Uniformity ──────────────────────

def _brightness_uniformity(gray: np.ndarray) -> float:
    """
    Returns the coefficient of variation of pixel brightness.
    Low CoV (< 0.25) → uniform surface (manhole, clean road).
    High CoV (> 0.45) → cluttered/garbage scene.
    """
    mean_v = np.mean(gray)
    std_v  = np.std(gray)
    if mean_v == 0:
        return 0.0
    return float(std_v / mean_v)   # coefficient of variation


# ── Main Classifier ────────────────────────────────────────

def classify_image(image_path: str) -> dict:
    """
    Classify an uploaded roadside image using computer vision.

    Parameters
    ----------
    image_path : str
        Local filesystem path to the uploaded image.

    Returns
    -------
    dict:
        category    : str   — 'Garbage', 'Pothole', 'Manhole', or 'Other'
        confidence  : str   — e.g. '82%'
        severity    : int   — 1–10 urgency score
        priority    : str   — 'High', 'Medium', or 'Low'
        connected   : bool  — True (model is active)
        note        : str   — human-readable explanation
        features    : dict  — raw feature values (for debug/display)
    """

    # ── Guard: file existence ──────────────────────────────
    if not os.path.isfile(image_path):
        return {
            "category":   None,
            "confidence": None,
            "severity":   None,
            "priority":   None,
            "connected":  False,
            "note":       "Image file not found. AI classification skipped.",
            "features":   {}
        }

    # ── Load image ─────────────────────────────────────────
    try:
        bgr  = _load_bgr(image_path)
    except Exception as e:
        return {
            "category":   None,
            "confidence": None,
            "severity":   None,
            "priority":   None,
            "connected":  False,
            "note":       f"Could not read image: {str(e)}",
            "features":   {}
        }

    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    hsv  = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)

    # ── Extract all features ───────────────────────────────
    ratios      = _hsv_ratios(hsv)
    edge_den    = _edge_density(gray)
    roughness   = _texture_roughness(gray)
    sat_stats   = _saturation_stats(hsv)
    bright_cov  = _brightness_uniformity(gray)
    dark_ratio  = ratios["very_dark"]
    circ_score  = _circular_dark_score(gray, dark_ratio)

    features = {
        "dark_ratio":       round(dark_ratio, 3),
        "grey_ratio":       round(ratios["grey_asphalt"], 3),
        "brown_ratio":      round(ratios["brown_dark"] + ratios["brown_mid"], 3),
        "green_ratio":      round(ratios["green_waste"], 3),
        "color_ratio":      round(ratios["mixed_color"], 3),
        "edge_density":     round(edge_den, 3),
        "texture_rough":    round(roughness, 3),
        "sat_mean":         round(sat_stats["mean"], 1),
        "sat_std":          round(sat_stats["std"], 1),
        "brightness_cov":   round(bright_cov, 3),
        "circular_score":   round(circ_score, 3),
    }

    # ── Score each category ────────────────────────────────
    # Each score is 0–1; higher = more likely this category.

    # --- MANHOLE score ---
    # Key signals: dark circular mass, low saturation, uniform dark region
    manhole_score = (
        circ_score        * 0.40 +   # strongest: circular dark shape
        dark_ratio        * 0.30 +   # very dark region present
        (1 - bright_cov)  * 0.15 +   # uniform surface
        (1 - roughness)   * 0.15     # smooth texture
    )

    # --- POTHOLE score ---
    # Key signals: grey asphalt colours, medium edges, irregular depression
    pothole_score = (
        ratios["grey_asphalt"] * 0.35 +   # grey asphalt tones
        edge_den               * 0.25 +   # broken road edges
        bright_cov             * 0.20 +   # brightness varies at pothole edge
        (1 - circ_score)       * 0.10 +   # NOT a perfect circle
        (1 - dark_ratio)       * 0.10     # not purely very-dark
    )

    # --- GARBAGE score ---
    # Key signals: colour variety, earthy/organic hues, rough texture
    organic_colours = (
        ratios["brown_dark"] + ratios["brown_mid"] +
        ratios["green_waste"] + ratios["yellow_waste"]
    )
    garbage_score = (
        organic_colours          * 0.30 +   # earthy/organic hues
        roughness                * 0.25 +   # rough chaotic texture
        (sat_stats["std"] / 128) * 0.20 +   # high saturation variance
        edge_den                 * 0.15 +   # lots of edges in clutter
        (1 - circ_score)         * 0.10     # not circular
    )
    # Cap scores at 1.0
    manhole_score = min(manhole_score, 1.0)
    pothole_score = min(pothole_score, 1.0)
    garbage_score = min(garbage_score, 1.0)

    # ── Pick winning category ──────────────────────────────
    scores = {
        "Manhole": manhole_score,
        "Pothole": pothole_score,
        "Garbage": garbage_score,
    }
    category   = max(scores, key=scores.get)
    best_score = scores[category]

    # Confidence = winning score relative to total (normalised probability)
    total_score = sum(scores.values()) or 1.0
    confidence_pct = int((best_score / total_score) * 100)
    # Clamp to realistic range 50–95%
    confidence_pct = max(50, min(95, confidence_pct))

    # ── Compute Severity Score (1–10) ─────────────────────
    # Base severity by category
    base_severity = {
        "Manhole": 8,   # Open manhole = immediate physical danger
        "Pothole": 6,   # Road damage = safety hazard
        "Garbage": 4,   # Health/environmental issue
    }[category]

    # Modifiers
    severity_modifier = 0

    if category == "Manhole":
        # Larger/darker manhole = worse
        if dark_ratio > 0.30:   severity_modifier += 1
        if circ_score > 0.60:   severity_modifier += 1

    elif category == "Pothole":
        # Wider depression (more grey coverage) = worse
        if ratios["grey_asphalt"] > 0.45: severity_modifier += 1
        if edge_den > 0.18:               severity_modifier += 1
        if bright_cov > 0.50:             severity_modifier += 1

    elif category == "Garbage":
        # More colourful/sprawling garbage = worse
        if organic_colours > 0.35:        severity_modifier += 1
        if roughness > 0.60:              severity_modifier += 1
        if edge_den > 0.20:               severity_modifier += 1

    # Low confidence reduces severity by 1
    if confidence_pct < 60:
        severity_modifier -= 1

    severity = max(1, min(10, base_severity + severity_modifier))

    # ── Map Severity to Priority ───────────────────────────
    if severity >= 8:
        priority = "High"
    elif severity >= 5:
        priority = "Medium"
    else:
        priority = "Low"

    # ── Build explanation note ─────────────────────────────
    rationale = {
        "Manhole": (
            f"Detected a large dark circular region covering "
            f"{dark_ratio*100:.0f}% of the frame. "
            f"Circularity score: {circ_score:.2f}. "
            "Open or damaged manhole cover detected."
        ),
        "Pothole": (
            f"Detected grey asphalt tones ({ratios['grey_asphalt']*100:.0f}% coverage) "
            f"with irregular edge density ({edge_den:.3f}). "
            "Surface depression pattern consistent with pothole."
        ),
        "Garbage": (
            f"Detected mixed organic colours ({organic_colours*100:.0f}% coverage), "
            f"texture roughness {roughness:.2f}, edge density {edge_den:.3f}. "
            "Cluttered/waste material pattern consistent with dumped garbage."
        ),
    }[category]

    note = (
        f"AI Analysis: {category} detected with {confidence_pct}% confidence. "
        f"Severity Score: {severity}/10. Suggested Priority: {priority}. "
        f"Method: Computer Vision (HSV + Edge + Texture). {rationale}"
    )

    return {
        "category":   category,
        "confidence": f"{confidence_pct}%",
        "severity":   severity,
        "priority":   priority,
        "connected":  True,
        "note":       note,
        "features":   features,
    }
