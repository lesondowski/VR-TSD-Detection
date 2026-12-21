
from typing import Literal

from pydantic import BaseModel


class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float


class Detection(BaseModel):
    class_id: int
    class_name: str
    confidence: float
    bbox: BoundingBox


class ImageSize(BaseModel):
    height: int
    width: int


class PredictionImages(BaseModel):
    original: str
    annotated: str


class PredictionData(BaseModel):
    images: PredictionImages
    image_size: ImageSize
    total_detections: int
    class_counts: dict[str, int]
    detections: list[Detection]


class PredictionResponse(BaseModel):
    status: Literal["success", "failed"]
    success: bool
    message: str
    data: PredictionData | None = None
