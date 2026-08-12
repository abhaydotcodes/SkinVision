"""
SkinVision Backend API
=========================
POST /predict  -> runs inference; if the image is confidently classified
                   into one of the 23 trained conditions, returns top-3
                   predictions + Grad-CAM heatmap + LIME explanation.
                   If the image is out-of-distribution (healthy skin or
                   an unsupported condition), returns ONLY:
                   {"status": "not_identified", "message": "Skin disease not identified."}
                   -- no predictions, scores, or heatmaps are included.
"""

import time
import logging

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app import config
from app.architecture import load_model
from app.inference import load_image_from_bytes, predict, evaluate_confidence
from app.explainability import generate_gradcam, generate_lime_explanation
from app.schemas import PredictResponseSuccess, PredictResponseNotIdentified, ErrorResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("skinvision")

app = FastAPI(title="SkinVision API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to your Vercel domain before going live
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL = None
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


@app.on_event("startup")
def startup_event():
    global MODEL
    logger.info(f"Loading model from {config.CHECKPOINT_PATH} on {config.DEVICE} ...")
    MODEL = load_model(config.CHECKPOINT_PATH, config.DEVICE, config.NUM_CLASSES)
    logger.info("Model loaded successfully.")


@app.get("/health")
def health():
    return {"status": "ok", "device": str(config.DEVICE), "model_loaded": MODEL is not None}


@app.get("/model/info")
def model_info():
    return {
        "model_version": "SkinVision",
        "num_classes": config.NUM_CLASSES,
        "class_names": config.CLASS_NAMES,
        "input_size": config.IMAGE_SIZE,
    }


@app.post(
    "/predict",
    response_model=None,  # mixed response shapes (success / not_identified)
)
async def predict_endpoint(image: UploadFile = File(...)):
    start_time = time.time()

    # ---------------- Validation ----------------
    if image.content_type not in ALLOWED_CONTENT_TYPES:
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(
                error="Invalid image format",
                details="Supported formats: JPG, PNG, WEBP",
            ).model_dump(),
        )

    image_bytes = await image.read()
    if len(image_bytes) > MAX_FILE_SIZE_BYTES:
        return JSONResponse(
            status_code=413,
            content=ErrorResponse(
                error="File too large",
                details="Maximum file size is 10 MB",
            ).model_dump(),
        )

    try:
        image_rgb = load_image_from_bytes(image_bytes)
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content=ErrorResponse(
                error="Could not read image",
                details=str(e),
            ).model_dump(),
        )

    # ---------------- Inference ----------------
    try:
        result = predict(MODEL, image_rgb, config.DEVICE)
    except Exception as e:
        logger.exception("Inference failed")
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                error="Inference failed",
                details=str(e),
            ).model_dump(),
        )

    confidence_eval = evaluate_confidence(result["confidence"], result["probabilities"])

    # ---------------- Out-of-distribution: healthy skin / unsupported ----------------
    # Per product requirement: NO predictions, scores, heatmaps, or LIME
    # reasoning are returned in this case -- only the identification message.
    if confidence_eval["is_ood"]:
        return PredictResponseNotIdentified()

    # ---------------- Explainability (only computed for confident, in-distribution predictions) ----------------
    try:
        gradcam_b64 = generate_gradcam(
            MODEL, image_rgb, result["input_tensor"], result["prediction_idx"]
        )
    except Exception:
        logger.exception("Grad-CAM generation failed")
        gradcam_b64 = ""

    try:
        lime_result = generate_lime_explanation(
            MODEL, image_rgb, config.DEVICE, result["prediction_idx"]
        )
    except Exception:
        logger.exception("LIME generation failed")
        lime_result = {"summary": "Explanation unavailable for this image.", "overlay_base64": ""}

    elapsed_ms = (time.time() - start_time) * 1000

    return PredictResponseSuccess(
        predictions=result["top_predictions"],
        overall_confidence=round(result["confidence"], 4),
        gradcam_heatmap=gradcam_b64,
        lime_explanation=lime_result["summary"],
        lime_overlay=lime_result["overlay_base64"],
        inference_time_ms=round(elapsed_ms, 1),
    )
