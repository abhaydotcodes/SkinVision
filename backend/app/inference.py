"""
Inference Pipeline
====================
Preprocessing matches val_transform from training notebook exactly:
Resize(600,600) -> Normalize(imagenet mean/std) -> ToTensorV2
"""

import io
import numpy as np
import torch
import torch.nn.functional as F
import albumentations as A
from albumentations.pytorch import ToTensorV2
from PIL import Image

from app import config

val_transform = A.Compose([
    A.Resize(config.IMAGE_SIZE, config.IMAGE_SIZE),
    A.Normalize(mean=config.NORM_MEAN, std=config.NORM_STD),
    ToTensorV2(),
])


def load_image_from_bytes(image_bytes: bytes) -> np.ndarray:
    """Loads image bytes into an RGB numpy array (H, W, 3)."""
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return np.array(image)


def preprocess(image_rgb: np.ndarray, device: torch.device) -> torch.Tensor:
    """Applies val_transform and returns a batched tensor on the target device."""
    transformed = val_transform(image=image_rgb)
    tensor = transformed["image"].unsqueeze(0).to(device)
    return tensor


def compute_margin(probabilities: np.ndarray) -> float:
    top2 = np.sort(probabilities)[-2:]
    return float(top2[1] - top2[0])


def compute_entropy(probabilities: np.ndarray) -> float:
    epsilon = 1e-12
    return float(-np.sum(probabilities * np.log(probabilities + epsilon)))


def evaluate_confidence(confidence: float, probabilities: np.ndarray) -> dict:
    """
    Mirrors evaluate_prediction_confidence() from the notebook.
    Decides whether the prediction should be treated as
    out-of-distribution (i.e. healthy skin / unsupported condition).
    """
    margin = compute_margin(probabilities)
    entropy = compute_entropy(probabilities)

    if confidence >= config.HIGH_CONFIDENCE:
        confidence_level = "High"
    elif confidence >= config.MODERATE_CONFIDENCE:
        confidence_level = "Moderate"
    else:
        confidence_level = "Low"

    is_ood = (
        confidence < config.MODERATE_CONFIDENCE
        or (margin < config.MIN_MARGIN and entropy > config.MAX_ENTROPY)
    )

    return {
        "confidence_level": confidence_level,
        "margin": margin,
        "entropy": entropy,
        "is_ood": is_ood,
    }


@torch.no_grad()
def predict(model, image_rgb: np.ndarray, device: torch.device) -> dict:
    """
    Runs a forward pass and returns predictions + raw probabilities.
    Does NOT decide OOD status -- call evaluate_confidence() separately.
    """
    tensor = preprocess(image_rgb, device)

    model.eval()
    logits = model(tensor)
    probabilities = F.softmax(logits, dim=1).squeeze()

    confidence, prediction_idx = torch.max(probabilities, dim=0)

    topk_prob, topk_idx = torch.topk(probabilities, k=config.TOP_K)

    top_predictions = [
        {
            "rank": rank + 1,
            "disease": config.IDX_TO_CLASS[idx.item()],
            "confidence": round(prob.item(), 4),
            "accuracy_score": round(prob.item() * 100, 1),
        }
        for rank, (prob, idx) in enumerate(zip(topk_prob, topk_idx))
    ]

    probs_np = probabilities.cpu().numpy().astype(np.float64)

    return {
        "prediction_idx": prediction_idx.item(),
        "prediction": config.IDX_TO_CLASS[prediction_idx.item()],
        "confidence": confidence.item(),
        "top_predictions": top_predictions,
        "probabilities": probs_np,
        "input_tensor": tensor,  # needed by GradCAM/LIME downstream
    }
