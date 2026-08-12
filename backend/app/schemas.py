from typing import List, Optional
from pydantic import BaseModel


class PredictionItem(BaseModel):
    rank: int
    disease: str
    confidence: float
    accuracy_score: float


class PredictResponseSuccess(BaseModel):
    status: str = "success"
    predictions: List[PredictionItem]
    overall_confidence: float
    gradcam_heatmap: str
    lime_explanation: str
    lime_overlay: str
    inference_time_ms: float
    model_version: str = "SkinVision"


class PredictResponseNotIdentified(BaseModel):
    status: str = "not_identified"
    message: str = "Skin disease not identified."


class ErrorResponse(BaseModel):
    status: str = "error"
    error: str
    details: Optional[str] = None
