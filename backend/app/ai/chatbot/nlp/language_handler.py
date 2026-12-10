import re
import unicodedata
from typing import Literal


Language = Literal["en", "am", "auto"]

SUPPORTED_LANGUAGES = ("en", "am", "auto")


def normalize_text(text: str) -> str:
    """
    Normalize text for language detection and NLP processing.

    Preserves Ethiopic characters, English letters, numbers,
    and meaningful whitespace.
    """
    if not isinstance(text, str):
        return ""

    normalized = unicodedata.normalize("NFKC", text)
    normalized = re.sub(r"\s+", " ", normalized)

    return normalized.strip()


def detect_language(text: str) -> Literal["en", "am"]:
    """
    Detect whether a message is written primarily in English or Amharic.

    Ethiopic Unicode characters are used as the Amharic indicator.
    This is a lightweight script-based detector, not a general
    multilingual language identification model.
    """
    normalized = normalize_text(text)

    if not normalized:
        return "en"

    ethiopic_characters = sum(
        1
        for character in normalized
        if "\u1200" <= character <= "\u137F"
    )

    latin_characters = sum(
        1
        for character in normalized
        if ("a" <= character.casefold() <= "z")
    )

    if ethiopic_characters > 0:
        return "am"

    if latin_characters > 0:
        return "en"

    return "en"


def normalize_language(
    requested_language: str | None,
    text: str = "",
) -> Literal["en", "am"]:
    """
    Resolve the requested language to English or Amharic.

    Explicit 'en' or 'am' preferences take precedence.
    'auto', missing, or unsupported values use text detection.
    """
    if isinstance(requested_language, str):
        requested = requested_language.strip().lower()

        if requested == "en":
            return "en"

        if requested == "am":
            return "am"

    return detect_language(text)


def get_language_name(language: str) -> str:
    """Return the human-readable name of a supported language."""
    names = {
        "en": "English",
        "am": "Amharic",
        "auto": "Automatic language detection",
    }

    return names.get(language, "English")


def is_supported_language(language: str | None) -> bool:
    """Check whether a language preference is supported."""
    return (
        isinstance(language, str)
        and language.strip().lower() in SUPPORTED_LANGUAGES
    )
