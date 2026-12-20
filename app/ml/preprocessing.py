from pathlib import Path
from typing import BinaryIO

import librosa
import numpy as np

SAMPLE_RATE = 22050
CLIP_DURATION_SECONDS = 1.5


def load_audio(
    source: str | Path | BinaryIO,
    sr: int = SAMPLE_RATE,
    duration: float = CLIP_DURATION_SECONDS,
    normalize: bool = True,
) -> np.ndarray:
    """Load mono audio and fit it to a fixed-length clip (truncate or zero-pad)."""
    y, _ = librosa.load(source, sr=sr, mono=True)
    target_len = int(sr * duration)

    if len(y) > target_len:
        y = y[:target_len]
    if len(y) < target_len:
        y = np.pad(y, (0, target_len - len(y)))

    peak = np.max(np.abs(y))
    if normalize and peak > 1e-4:
        y = y / peak

    return y.astype(np.float32)
