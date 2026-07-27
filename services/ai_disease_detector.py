"""
Crop disease detection.

Two modes, auto-selected:
  1. TRAINED MODEL MODE - if a Keras/TensorFlow model file is present at
     MODEL_PATH (e.g. exported from Teachable Machine or a fine-tuned
     MobileNet/YOLOv8 classifier on PlantVillage), it is loaded and used.
  2. HEURISTIC MODE (default, no training data required) - OpenCV colour
     and texture analysis on the leaf image. This is what actually runs
     out of the box so the demo works without a GPU or a dataset, and it
     is what the AI/ML row in your tech-stack slide (OpenCV + TensorFlow)
     maps to in this build.

Swap in a real trained model later by dropping a .h5/.keras file at
MODEL_PATH - no other code changes needed, detect() will pick it up.
"""
import os
import json
import cv2
import numpy as np

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "ml_models")
MODEL_PATH = os.path.join(MODEL_DIR, "disease_model.h5")
LABELS_PATH = os.path.join(MODEL_DIR, "labels.json")

# Default labels used by the heuristic. If ml_models/labels.json exists
# (written by train_model.py after training on a real dataset), that list
# is used instead so the trained model's class order is always respected.
LABELS = [
    "healthy",
    "early_blight",
    "late_blight",
    "powdery_mildew",
    "leaf_spot",
    "bacterial_blight",
    "rust",
    "nutrient_deficiency",
]

_model = None
_model_load_attempted = False
_trained_labels = None


def _load_labels():
    global _trained_labels
    if _trained_labels is not None:
        return _trained_labels
    if os.path.exists(LABELS_PATH):
        with open(LABELS_PATH) as f:
            _trained_labels = json.load(f)
    else:
        _trained_labels = LABELS
    return _trained_labels


def _try_load_trained_model():
    """Lazily attempt to load a real TF model if one has been placed on disk."""
    global _model, _model_load_attempted
    if _model_load_attempted:
        return _model
    _model_load_attempted = True
    if os.path.exists(MODEL_PATH):
        try:
            import tensorflow as tf  # imported lazily so the app runs without TF installed
            _model = tf.keras.models.load_model(MODEL_PATH)
        except Exception as e:  # pragma: no cover
            print(f"[ai_disease_detector] Found model file but failed to load it: {e}")
            _model = None
    return _model


def _predict_with_trained_model(model, image_bgr):
    labels = _load_labels()
    img = cv2.resize(image_bgr, (224, 224))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype("float32") / 255.0
    img = np.expand_dims(img, axis=0)
    preds = model.predict(img, verbose=0)[0]
    idx = int(np.argmax(preds))
    label = labels[idx] if idx < len(labels) else "unknown"
    confidence = float(preds[idx])
    return label, confidence


def _predict_with_heuristic(image_bgr):
    """
    Colour/texture heuristic:
    - Segments the leaf from background using HSV green mask.
    - Measures proportion of yellow/brown/dark-spot pixels within the leaf.
    - Measures edge density (texture) as a proxy for lesions/mildew fuzz.
    Purely rule-based - no training data needed, tuned for demo reliability.
    """
    img = cv2.resize(image_bgr, (400, 400))
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    green_mask = cv2.inRange(hsv, (25, 40, 40), (95, 255, 255))
    yellow_mask = cv2.inRange(hsv, (15, 60, 60), (34, 255, 255))
    brown_mask = cv2.inRange(hsv, (5, 50, 20), (20, 255, 180))
    dark_mask = cv2.inRange(hsv, (0, 0, 0), (180, 255, 55))
    white_fuzz_mask = cv2.inRange(hsv, (0, 0, 180), (180, 60, 255))

    leaf_mask = cv2.bitwise_or(green_mask, cv2.bitwise_or(yellow_mask, brown_mask))
    leaf_pixels = max(int(np.sum(leaf_mask > 0)), 1)

    yellow_ratio = float(np.sum(yellow_mask > 0)) / leaf_pixels
    brown_ratio = float(np.sum(brown_mask > 0)) / leaf_pixels
    dark_ratio = float(np.sum(dark_mask > 0)) / leaf_pixels
    fuzz_ratio = float(np.sum(cv2.bitwise_and(white_fuzz_mask, leaf_mask) > 0)) / leaf_pixels
    green_ratio = float(np.sum(green_mask > 0)) / leaf_pixels

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 60, 150)
    edge_density = float(np.sum(edges > 0)) / (400 * 400)

    scores = {
        "healthy": green_ratio - (yellow_ratio + brown_ratio + dark_ratio + fuzz_ratio),
        "powdery_mildew": fuzz_ratio * 3.0,
        "late_blight": (dark_ratio * 2.0 + brown_ratio) * (1 + edge_density),
        "early_blight": (brown_ratio * 1.8 + dark_ratio * 0.5) * (1 + edge_density * 0.5),
        "leaf_spot": dark_ratio * 1.5 + edge_density,
        "bacterial_blight": yellow_ratio * 1.2 + dark_ratio * 0.8,
        "rust": brown_ratio * 1.3 + yellow_ratio * 0.4,
        "nutrient_deficiency": yellow_ratio * 1.8,
    }

    label = max(scores, key=scores.get)
    raw = scores[label]
    total = sum(max(v, 0) for v in scores.values()) or 1e-6
    confidence = max(0.55, min(0.97, (max(raw, 0) / total) + 0.35))

    return label, confidence


def _severity_from_confidence(label, confidence):
    if label == "healthy":
        return "none"
    if confidence >= 0.80:
        return "high"
    if confidence >= 0.65:
        return "medium"
    return "low"


def detect(image_path):
    """
    Main entry point. Returns:
        {"label": str, "confidence": float, "severity": str, "mode": "trained_model"|"heuristic"}
    """
    image_bgr = cv2.imread(image_path)
    if image_bgr is None:
        raise ValueError("Could not read image file - unsupported format or corrupt upload")

    model = _try_load_trained_model()
    if model is not None:
        label, confidence = _predict_with_trained_model(model, image_bgr)
        mode = "trained_model"
    else:
        label, confidence = _predict_with_heuristic(image_bgr)
        mode = "heuristic"

    severity = _severity_from_confidence(label, confidence)
    return {
        "label": label,
        "confidence": round(confidence, 3),
        "severity": severity,
        "mode": mode,
    }
