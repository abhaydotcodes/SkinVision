"""
SkinVision Configuration
==========================
Class order MUST match training: sorted(os.listdir(TRAIN_DIR))
Extracted from your dataset folder screenshot (already alphabetical).
"""

import os
import torch

# ==========================================================
# Model Config
# ==========================================================
IMAGE_SIZE = 600
NUM_CLASSES = 23
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Path to trained checkpoint (best_model.pth) -- mount/copy this in before deploy
CHECKPOINT_PATH = os.environ.get("MODEL_CHECKPOINT_PATH", "models/best_model.pth")

# ImageNet normalization (matches train_transform / val_transform in notebook)
NORM_MEAN = (0.485, 0.456, 0.406)
NORM_STD = (0.229, 0.224, 0.225)

# ==========================================================
# Class Names (index == position in this list == training label)
# ==========================================================
CLASS_NAMES = [
    "Acne and Rosacea Photos",
    "Actinic Keratosis Basal Cell Carcinoma and other Malignant Lesions",
    "Atopic Dermatitis Photos",
    "Bullous Disease Photos",
    "Cellulitis Impetigo and other Bacterial Infections",
    "Eczema Photos",
    "Exanthems and Drug Eruptions",
    "Hair Loss Photos Alopecia and other Hair Diseases",
    "Herpes HPV and other STDs Photos",
    "Light Diseases and Disorders of Pigmentation",
    "Lupus and other Connective Tissue diseases",
    "Melanoma Skin Cancer Nevi and Moles",
    "Nail Fungus and other Nail Disease",
    "Poison Ivy Photos and other Contact Dermatitis",
    "Psoriasis pictures Lichen Planus and related diseases",
    "Scabies Lyme Disease and other Infestations and Bites",
    "Seborrheic Keratoses and other Benign Tumors",
    "Systemic Disease",
    "Tinea Ringworm Candidiasis and other Fungal Infections",
    "Urticaria Hives",
    "Vascular Tumors",
    "Vasculitis Photos",
    "Warts Molluscum and other Viral Infections",
]

assert len(CLASS_NAMES) == NUM_CLASSES, (
    f"CLASS_NAMES has {len(CLASS_NAMES)} entries, expected {NUM_CLASSES}. "
    "Double check against your train folder listing (sorted alphabetically)."
)

IDX_TO_CLASS = {i: name for i, name in enumerate(CLASS_NAMES)}
CLASS_TO_IDX = {name: i for i, name in enumerate(CLASS_NAMES)}

# ==========================================================
# Inference / Out-of-Distribution (OOD) Thresholds
# ==========================================================
# These mirror InferenceCFG in your notebook. HIGH/MODERATE confidence
# and MIN_MARGIN came directly from your notebook. MAX_ENTROPY was left
# as None (untuned) in the notebook -- we set a sensible default here
# (70% of max possible entropy for 23 uniform classes = 0.7 * ln(23)).
# Recalibrate this against your validation set predictions if you have
# ground-truth OOD examples to test against.
HIGH_CONFIDENCE = 0.75
MODERATE_CONFIDENCE = 0.55
MIN_MARGIN = 0.15
MAX_ENTROPY = 2.2  # ln(23) ≈ 3.135 is the ceiling for uniform distribution

TOP_K = 3

OOD_MESSAGE = "Skin disease not identified."
