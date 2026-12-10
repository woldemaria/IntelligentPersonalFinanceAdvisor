from google import genai

from app.core.config import settings


class GeminiService:
    """Thin wrapper around the Google Gemini API."""

    def __init__(self) -> None:
        api_key = settings.GEMINI_API_KEY.get_secret_value()
        self.client = genai.Client(api_key=api_key) if api_key else None
        self.model = settings.GEMINI_MODEL

    def generate_response(
        self,
        prompt: str,
        system_instruction: str | None = None,
    ) -> str:
        """Generate a text response from Gemini."""

        if not self.client:
            raise RuntimeError("GEMINI_API_KEY is not configured.")

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config={"system_instruction": system_instruction}
            if system_instruction
            else None,
        )

        text = getattr(response, "text", None)

        if not text:
            raise RuntimeError("Gemini returned an empty response.")

        return text


gemini_service = GeminiService()
