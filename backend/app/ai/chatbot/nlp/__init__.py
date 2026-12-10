"""
Natural Language Processing components for the Intelligent Finance Advisor.

Central exports for intent detection, financial entity extraction,
language handling, scenario classification, and text preprocessing.
"""

from app.ai.chatbot.nlp.entity_extraction import (
    extract_amounts,
    extract_currency,
    extract_dates,
    extract_entities,
    extract_percentages,
    extract_period,
)
from app.ai.chatbot.nlp.intent_detection import detect_intent
from app.ai.chatbot.nlp.language_handler import (
    detect_language,
    get_language_name,
    is_supported_language,
    normalize_language,
)
from app.ai.chatbot.nlp.scenario_classifier import (
    classify_scenario,
    get_scenario_details,
)
from app.ai.chatbot.nlp.text_preprocessing import (
    normalize_text as normalize_nlp_text,
    remove_control_characters,
    remove_extra_whitespace,
    tokenize,
)

__all__ = [
    "detect_intent",
    "extract_amounts",
    "extract_currency",
    "extract_dates",
    "extract_entities",
    "extract_percentages",
    "extract_period",
    "detect_language",
    "get_language_name",
    "is_supported_language",
    "normalize_language",
    "classify_scenario",
    "get_scenario_details",
    "normalize_nlp_text",
    "remove_control_characters",
    "remove_extra_whitespace",
    "tokenize",
]
