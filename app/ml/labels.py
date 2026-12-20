import librosa

MIN_MIDI = 36  # C2
MAX_MIDI = 84  # C6
NUM_NOTES = MAX_MIDI - MIN_MIDI + 1

# Extra class for silence, placed after the notes.
SILENCE_CLASS = NUM_NOTES
NUM_CLASSES = NUM_NOTES + 1


def class_to_label(class_idx: int) -> str:
    if class_idx == SILENCE_CLASS:
        return "SILENCE"

    if not (0 <= class_idx < NUM_NOTES):
        raise ValueError(f"Class index {class_idx} outside [0, {NUM_CLASSES - 1}]")

    return librosa.midi_to_note(MIN_MIDI + class_idx)
