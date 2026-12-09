# AI Module — Integration Guide

## Overview

This folder contains the AI image classification integration for the Roadside Waste Management System.

The `classifier.py` file provides a `classify_image()` function that is called automatically when a citizen uploads a photo. The rest of the application is fully integrated — you only need to connect the model.

---

## Current State

**AI model: NOT connected**

The module returns a clearly labeled "not connected" response. No fake predictions are shown to the user.

---

## How to Connect the YOLO Model

### Step 1 — Prepare the model

Train a YOLO model on a dataset containing three classes:
- `Garbage`
- `Pothole`
- `Manhole`

Or use a pre-trained model with these labels. Export as `best.pt` (PyTorch format).

### Step 2 — Place the model file

```
ai_module/
├── classifier.py
├── README.md
└── best.pt          ← Place your model here
```

### Step 3 — Install dependencies

```bash
pip install ultralytics opencv-python
```

### Step 4 — Enable inference in classifier.py

In `classifier.py`, uncomment:
1. The `from ultralytics import YOLO` import block at the top
2. The `_load_model()` function
3. The YOLO inference block inside `classify_image()`
4. Comment out the stub response at the bottom

### Step 5 — Test

```python
from ai_module.classifier import classify_image
result = classify_image('path/to/test_image.jpg')
print(result)
# Expected: {"category": "Garbage", "confidence": "87%", "connected": True, "note": "..."}
```

---

## Output Format

```python
{
    "category":   "Garbage",   # or "Pothole", "Manhole", "Unknown", None
    "confidence": "87%",        # or None if not detected
    "connected":  True,         # False when model is not loaded
    "note":       "AI classification result."
}
```

---

## Dataset Recommendations

- [TACO Dataset](http://tacodataset.org/) — Trash Annotations in Context
- Roboflow has several road/pothole datasets
- Custom dataset: photograph roadside waste in your area and annotate

---

## Notes

- The AI result is stored in the `ai_category` column of the complaints table
- The system does not auto-set the complaint category based on AI — it shows the result as a suggestion only
- Officers can override the AI suggestion manually
