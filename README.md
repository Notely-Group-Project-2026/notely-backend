# notely-backend
Backend server of the application. It also hosts the single-note recognition model.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS/WSL: source .venv/bin/activate
pip install -r requirements.txt
```

Place the trained weights at `model/stage1_best.pt` (ignored by Git). The model is loaded once
at startup; a missing or incompatible checkpoint aborts the start with a clear error.

Optional settings in `.env`: `MODEL_CHECKPOINT_PATH`, `MAX_UPLOAD_SIZE_MB` (default 10),
`MAX_AUDIO_DURATION_SECONDS` (default 10; the model analyses only the first 1.5 s).

## Run

```bash
python server.py
```

Swagger UI: http://localhost:8000/docs

```bash
curl -F "file=@note.wav" http://localhost:8000/api/v1/analysis
```

`predictions` is a ranking of alternative interpretations of one sound (notes or `SILENCE`), and
`confidence` is the model's softmax score, not a measured accuracy.

| Status | Cause |
|---|---|
| 400 | Empty file or no samples |
| 413 | File larger than `MAX_UPLOAD_SIZE_MB` |
| 415 | Not WAV/MP3 (detected from content), corrupted or undecodable |
| 422 | Recording longer than `MAX_AUDIO_DURATION_SECONDS` |
