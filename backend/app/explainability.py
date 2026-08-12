"""
Explainability: Grad-CAM + LIME
==================================
Grad-CAM targets the last conv layer of the fusion block (self.fusion.fusion[0]),
which is the final spatial feature map before global pooling -- it reflects
the combined attention across all three backbones (EfficientNet, DenseNet,
ConvNeXt).

LIME perturbs superpixels of the input image and fits a local linear model
to explain which regions drove the top prediction.
"""

import base64
import io

import cv2
import numpy as np
import torch
from PIL import Image
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
from lime import lime_image
from skimage.segmentation import mark_boundaries

from app import config
from app.inference import val_transform


def generate_gradcam(model, image_rgb: np.ndarray, input_tensor: torch.Tensor, class_idx: int) -> str:
    """
    Returns a base64-encoded PNG data URI of the Grad-CAM heatmap
    overlaid on the (resized) original image.
    """
    target_layer = model.get_gradcam_target_layer()

    cam = GradCAM(model=model, target_layers=[target_layer])
    targets = [ClassifierOutputTarget(class_idx)]

    grayscale_cam = cam(input_tensor=input_tensor, targets=targets)[0]  # (H, W) in [0,1]

    # Resize original image to match model input size for overlay
    resized_rgb = cv2.resize(image_rgb, (config.IMAGE_SIZE, config.IMAGE_SIZE))
    rgb_float = resized_rgb.astype(np.float32) / 255.0

    overlay = show_cam_on_image(rgb_float, grayscale_cam, use_rgb=True)

    return _numpy_to_base64_png(overlay)


def _predict_fn_factory(model, device: torch.device):
    """
    Builds a predict_fn(images: np.ndarray[N,H,W,3]) -> np.ndarray[N, num_classes]
    for LIME. LIME feeds raw (unnormalized, uint8-like) RGB images.
    """

    @torch.no_grad()
    def predict_fn(images: np.ndarray) -> np.ndarray:
        batch_tensors = []
        for img in images:
            transformed = val_transform(image=img.astype(np.uint8))
            batch_tensors.append(transformed["image"])
        batch = torch.stack(batch_tensors).to(device)

        model.eval()
        logits = model(batch)
        probs = torch.softmax(logits, dim=1)
        return probs.cpu().numpy()

    return predict_fn


def generate_lime_explanation(model, image_rgb: np.ndarray, device: torch.device, class_idx: int) -> dict:
    """
    Runs LIME on the given image and returns:
      - a short natural-language summary string
      - a base64 PNG of the explanation overlay (top contributing superpixels)
    """
    explainer = lime_image.LimeImageExplainer()
    predict_fn = _predict_fn_factory(model, device)

    # Resize to model input size first so segmentation matches what the model sees
    resized_rgb = cv2.resize(image_rgb, (config.IMAGE_SIZE, config.IMAGE_SIZE))

    explanation = explainer.explain_instance(
        resized_rgb,
        predict_fn,
        top_labels=1,
        labels=(class_idx,),
        hide_color=0,
        num_samples=500,  # keep modest for inference-time latency
    )

    temp, mask = explanation.get_image_and_mask(
        class_idx,
        positive_only=True,
        num_features=8,
        hide_rest=False,
    )

    overlay = mark_boundaries(temp / 255.0, mask)
    overlay_uint8 = (overlay * 255).astype(np.uint8)

    num_regions = int(mask.sum() > 0 and len(np.unique(mask)) - 1 or 0)
    summary = (
        f"The model based its prediction primarily on {num_regions if num_regions else 'several'} "
        f"highlighted region(s) of the lesion -- typically its border irregularity, "
        f"color variation, and texture within the marked areas."
    )

    return {
        "summary": summary,
        "overlay_base64": _numpy_to_base64_png(overlay_uint8),
    }


def _numpy_to_base64_png(image_array: np.ndarray) -> str:
    image = Image.fromarray(image_array.astype(np.uint8))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"
