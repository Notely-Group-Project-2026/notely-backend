from io import BytesIO

from fastapi import HTTPException, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.core.config import get_settings
from app.ml.inference import NotePredictor
from app.ml.validation import (
    AudioTooLongError,
    AudioValidationError,
    EmptyAudioError,
    UnsupportedAudioError,
    validate_audio,
)
from app.schemas.analysis import AnalysisResponse, NotePrediction

TOP_K = 3

_ERROR_STATUS: dict[type[AudioValidationError], int] = {
    EmptyAudioError: 400,
    UnsupportedAudioError: 415,
    AudioTooLongError: 422,
}


def _predict(content: bytes, predictor: NotePredictor, max_duration: float) -> AnalysisResponse:
    """Blocking validation and inference; run in a worker thread."""
    audio = BytesIO(content)
    validate_audio(audio, max_duration)
    scores = predictor.predict(audio, top_k=TOP_K)
    return AnalysisResponse(
        predictions=[NotePrediction(label=s.label, confidence=s.confidence) for s in scores]
    )


async def analyze_audio(file: UploadFile, predictor: NotePredictor) -> AnalysisResponse:
    settings = get_settings()

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    content = await file.read(max_bytes + 1)

    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail="File exceeds the maximum allowed size.")

    try:
        return await run_in_threadpool(
            _predict, content, predictor, settings.max_audio_duration_seconds
        )
    except AudioValidationError as exc:
        raise HTTPException(status_code=_ERROR_STATUS[type(exc)], detail=str(exc)) from exc
