import re
import unicodedata


def normalize_text(text: str) -> str:
    """
    Normalize text for English and Amharic NLP processing.

    Preserves Unicode letters, numbers, and meaningful punctuation.
    """
    if not isinstance(text, str):
        return ""

    text = unicodedata.normalize("NFKC", text)
    text = text.casefold()

    # Normalize repeated whitespace.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def tokenize(text: str) -> list[str]:
    """
    Split normalized text into Unicode-aware word tokens.

    Supports English and Ethiopic characters.
    """
    normalized = normalize_text(text)

    if not normalized:
        return []

    return re.findall(
        r"[^\W_]+(?:['’][^\W_]+)*",
        normalized,
        flags=re.UNICODE,
    )


def remove_extra_whitespace(text: str) -> str:
    """Remove leading, trailing, and repeated whitespace."""
    if not isinstance(text, str):
        return ""

    return re.sub(r"\s+", " ", text).strip()


def remove_control_characters(text: str) -> str:
    """Remove Unicode control and formatting characters."""
    if not isinstance(text, str):
        return ""

    return "".join(
        character
        for character in text
        if unicodedata.category(character) not in {"Cc", "Cf"}
        or character in "\n\t"
    )
