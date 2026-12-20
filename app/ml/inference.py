from pathlib import Path
from typing import BinaryIO, NamedTuple

import soundfile as sf
import torch

from app.ml.features import extract_log_cqt
from app.ml.labels import class_to_label
from app.ml.note_cnn import PianoNoteCNN
from app.ml.preprocessing import load_audio
from app.ml.validation import UnsupportedAudioError


class CheckpointError(RuntimeError):
    """Checkpoint is missing, unreadable or incompatible with PianoNoteCNN."""


class ClassScore(NamedTuple):
    label: str
    confidence: float  # softmax probability, not a measured accuracy


class NotePredictor:
    def __init__(self, checkpoint_path: str | Path, device: torch.device | None = None) -> None:
        self.device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = self._load_model(Path(checkpoint_path), self.device)

    @staticmethod
    def _load_model(checkpoint_path: Path, device: torch.device) -> PianoNoteCNN:
        if not checkpoint_path.is_file():
            available = sorted(p.stem for p in checkpoint_path.parent.glob("*.pt"))
            raise CheckpointError(
                f"Model checkpoint not found: {checkpoint_path.resolve()}. "
                f"Available models: {', '.join(available) or 'none'}"
            )

        model = PianoNoteCNN().to(device)
        try:
            state_dict = torch.load(checkpoint_path, map_location=device, weights_only=True)
            model.load_state_dict(state_dict)
        except Exception as exc:  # bad pickle, wrong type, mismatched keys or shapes
            raise CheckpointError(
                f"Checkpoint {checkpoint_path} is not compatible with PianoNoteCNN: {exc}"
            ) from exc

        model.eval()
        return model

    def predict(
        self, source: str | Path | BinaryIO, top_k: int = 3, normalize: bool = True
    ) -> list[ClassScore]:
        """Return the `top_k` most probable classes with softmax scores."""
        try:
            waveform = load_audio(source, normalize=normalize)
        except (sf.LibsndfileError, RuntimeError, EOFError, ValueError) as exc:
            raise UnsupportedAudioError("Audio data could not be decoded.") from exc

        log_cqt = extract_log_cqt(waveform)
        # (batch, channel, freq, time)
        x = torch.from_numpy(log_cqt).unsqueeze(0).unsqueeze(0).to(self.device)

        with torch.inference_mode():
            probs = torch.softmax(self.model(x), dim=1)[0]
            top_probs, top_indices = torch.topk(probs, k=top_k)

        return [
            ClassScore(class_to_label(idx), prob)
            for prob, idx in zip(top_probs.tolist(), top_indices.tolist())
        ]
