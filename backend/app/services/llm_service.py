import httpx
from app.config import settings
import logging

logger = logging.getLogger(__name__)

async def generate_answer(system_prompt: str, user_prompt: str) -> str:
    if settings.LLM_PROVIDER == "ollama":
        url = f"{settings.OLLAMA_BASE_URL}/api/generate"
        payload = {
            "model": settings.OLLAMA_MODEL,
            "prompt": user_prompt,
            "system": system_prompt,
            "stream": False
        }
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                return response.json().get("response", "")
        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            return "Error: Could not generate response from the LLM."
    else:
        # Fallback for now if not ollama
        return "LLM Provider not implemented or unavailable."
