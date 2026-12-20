from typing import BinaryIO

import soundfile as sf

SUPPORTED_FORMATS = frozenset({"WAV", "MP3"})


class AudioValidationError(ValueError):
    """Base class for rejected audio input."""


class EmptyAudioError(AudioValidationError):
    pass


class UnsupportedAudioError(AudioValidationError):
    pass


class AudioTooLongError(AudioValidationError):
    pass


def validate_audio(source: BinaryIO, max_duration_seconds: float) -> None:
    """Reject anything that is not non-empty WAV/MP3 audio within the duration limit.

    The format is detected from the content, not from the file name. The stream is
    rewound afterwards so the caller can read it again.
    """
    try:
        info = sf.info(source)
    except (sf.LibsndfileError, RuntimeError) as exc:
        raise UnsupportedAudioError("File is not a readable WAV or MP3 audio file.") from exc
    finally:
        source.seek(0)

    if info.format not in SUPPORTED_FORMATS:
        raise UnsupportedAudioError(
            f"Unsupported audio format {info.format}. Supported: WAV, MP3."
        )
    if info.frames == 0:
        raise EmptyAudioError("Audio file contains no samples.")
    if info.duration > max_duration_seconds:
        raise AudioTooLongError(
            f"Audio is {info.duration:.2f} s long; the maximum is {max_duration_seconds:g} s."
        )
