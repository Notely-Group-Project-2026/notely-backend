from typing import Literal

from pydantic import BaseModel, Field


class NotePrediction(BaseModel):
    label: str
    confidence: float = Field(ge=0, le=1)


class AnalysisResponse(BaseModel):
    analysis_mode: Literal["single_note"] = "single_note"
    predictions: list[NotePrediction] = Field(min_length=1)