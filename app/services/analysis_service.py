from pathlib import Path

import httpx
from fastapi import HTTPException, UploadFile

from app.core.config import get_settings
from app.schemas.analysis import AnalysisResponse
from app.services.model_client import request_prediction


AUDIO_CONTENT_TYPES = {
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
}


async def analyze_audio(
    file: UploadFile,
    client: httpx.AsyncClient,
) -> AnalysisResponse:
    settings = get_settings()

    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in AUDIO_CONTENT_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Only WAV and MP3 files are allowed.",
        )

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    content = await file.read(max_bytes + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the maximum allowed size.",
        )

    return await request_prediction(
        client=client,
        content=content,
        filename=f"audio{suffix}",
        content_type=AUDIO_CONTENT_TYPES[suffix],
    )