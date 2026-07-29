import logging
from config import Config

try:
    import google.generativeai as genai
except Exception:  # pragma: no cover - optional dependency
    genai = None

logger = logging.getLogger(__name__)


def _build_client():
    if Config.LLM_PROVIDER != "gemini":
        raise RuntimeError("Gemini provider is currently configured")
    if genai is None:
        raise RuntimeError("google-generativeai is not installed")
    if not Config.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    genai.configure(api_key=Config.GEMINI_API_KEY)
    return genai.GenerativeModel(Config.MODEL_NAME)


def generate_explanation(prompt: str) -> str:
    try:
        if not prompt or len(prompt) == 0:
            raise ValueError("Prompt cannot be empty")

        logger.info(f"Calling Gemini API with model: {Config.MODEL_NAME}")
        model = _build_client()
        response = model.generate_content(prompt)

        if not response or not getattr(response, "text", None):
            raise ValueError("Empty response from Gemini API")

        return response.text

    except Exception as e:
        logger.error(f"Gemini API call failed: {e}")
        raise RuntimeError(f"Gemini API call failed: {e}")