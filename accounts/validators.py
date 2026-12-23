import re

from django.core.exceptions import ValidationError

# Each entry: (human-readable name, pattern matching one character of that class).
_CHARACTER_CLASSES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("an uppercase letter", re.compile(r"[A-Z]")),
    ("a lowercase letter", re.compile(r"[a-z]")),
    ("a digit", re.compile(r"\d")),
    ("a special character", re.compile(r"[^A-Za-z0-9]")),
)


class PasswordCharacterClassesValidator:
    """Requires an uppercase letter, a lowercase letter, a digit and a special character."""

    def validate(self, password: str, user=None) -> None:
        missing = [name for name, pattern in _CHARACTER_CLASSES if not pattern.search(password)]
        if missing:
            raise ValidationError(
                "Password must contain %(missing)s.",
                code="password_missing_character_classes",
                params={"missing": ", ".join(missing)},
            )

    def get_help_text(self) -> str:
        return (
            "Your password must contain at least one uppercase letter, one lowercase "
            "letter, one digit and one special character."
        )
