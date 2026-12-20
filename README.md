# notely-backend
Backend server of the application. It also hosts the single-note recognition model.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS/WSL: source .venv/bin/activate
pip install -r requirements.txt
```

> **Action required before the first run.** The model weights are not stored in Git, so you must
> supply them yourself:
> 1. Put a trained weights file (e.g. `stage1_best.pt`) in the `model/` folder.
> 2. Create `.env` and set `MODEL_NAME` to that file's name, without the folder
>    (e.g. `MODEL_NAME=stage1_best`). The default is `stage1_best`, so this is only needed
>    if your file is named differently.
>
> Without a matching file the backend refuses to start.

The model file is chosen by name with `MODEL_NAME` (the `.pt` extension is optional). The model is
loaded once at startup; a missing or incompatible file aborts the start with an error listing the
available models. Switching models requires a restart.

Optional settings in `.env`: `MODEL_NAME`, `MODEL_DIR`, `MAX_UPLOAD_SIZE_MB` (default 10),
`MAX_AUDIO_DURATION_SECONDS` (default 10; the model analyses only the first 1.5 s).

## Run

```bash
python server.py
```

Swagger UI: http://localhost:8000/docs

### Docker (backend + frontend)

Requires the `notely-frontend` repository in a folder next to this one (`../notely-frontend`) and
the weights in `model/` (see Setup). Settings are read from `.env` if it exists.

```bash
docker compose up --build
```

Frontend: http://localhost:3000, backend: http://localhost:8000. The weights are mounted
read-only from `./model` and are not part of the image, so changing `MODEL_NAME` only needs
`docker compose restart backend`. The image uses CPU-only PyTorch.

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
