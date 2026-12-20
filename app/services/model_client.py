import httpx
from fastapi import HTTPException

from app.schemas.analysis import AnalysisResponse


async def request_prediction(
    client: httpx.AsyncClient,
    content: bytes,
    filename: str,
    content_type: str,
) -> AnalysisResponse:
    try:
        response = await client.post(
            "/predict",
            files={
                "file": (filename, content, content_type),
            },
        )
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=504,
            detail="ML service request timed out.",
        ) from exc
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=503,
            detail="ML service is unavailable.",
        ) from exc

    input_errors = {
        400: "Invalid audio file.",
        413: "File exceeds the ML service size limit.",
        415: "Unsupported audio format.",
        422: "ML service cannot process this recording.",
    }

    if response.status_code in input_errors:
        raise HTTPException(
            status_code=response.status_code,
            detail=input_errors[response.status_code],
        )

    if not 200 <= response.status_code < 300:
        raise HTTPException(
            status_code=502,
            detail="ML service returned an error.",
        )

    try:
        return AnalysisResponse.model_validate(response.json())
    except ValueError as exc:
        raise HTTPException(
            status_code=502,
            detail="ML service returned an invalid response.",
        ) from exc