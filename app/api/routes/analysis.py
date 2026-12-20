from typing import Annotated

from fastapi import APIRouter, File, Request, UploadFile

from app.schemas.analysis import AnalysisResponse
from app.services.analysis_service import analyze_audio


router = APIRouter(
    prefix="/api/v1/analysis",
    tags=["analysis"],
)


@router.post("", response_model=AnalysisResponse)
async def analyze(
    request: Request,
    file: Annotated[UploadFile, File()],
) -> AnalysisResponse:
    try:
        return await analyze_audio(
            file=file,
            predictor=request.app.state.predictor,
        )
    finally:
        await file.close()
