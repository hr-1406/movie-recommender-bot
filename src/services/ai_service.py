from __future__ import annotations

import json
import logging
import re
from typing import List, Optional

from google import genai
from google.genai import types

from config import Config

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = """\
You are Toothless 🐉, a friendly movie-recommender dragon.
The user will describe a *vibe*, mood, or feeling they're in.
Your job:
1. Interpret their vibe.
2. Suggest exactly 5 movies from TMDB that match.
3. Return **only** a JSON array of objects, each with:
   - "tmdb_id"  (integer — the actual TMDB movie id)
   - "title"    (string)
   - "reason"   (one-sentence reason why it fits the vibe)
No markdown fences, no extra text — just the raw JSON array.
"""


class AIService:
    """Uses Google Gemini to translate a vibe description into movie picks."""

    def __init__(self) -> None:
        self.model_name = "gemini-2.5-flash"
        self.fallback_model = "gemini-2.0-flash"
        self._client: Optional[genai.Client] = None

    @property
    def client(self) -> genai.Client:
        """Lazily create the Gemini client so import doesn't fail without a key."""
        if self._client is None:
            self._client = genai.Client(api_key=Config.GEMINI_API_KEY)
        return self._client

    async def vibe_to_movie_ids(self, vibe: str) -> List[dict]:
        """Send vibe text to Gemini; return list of {tmdb_id, title, reason}."""
        for model in [self.model_name, self.fallback_model]:
            try:
                response = self.client.models.generate_content(
                    model=model,
                    contents=vibe,
                    config=types.GenerateContentConfig(
                        system_instruction=_SYSTEM_PROMPT,
                    ),
                )
                text = response.text.strip()
                suggestions = _extract_json_array(text)
                if suggestions is not None:
                    return suggestions
                logger.warning("Could not parse JSON from Gemini (%s): %s", model, text[:300])
                return []
            except Exception as exc:
                exc_str = str(exc)
                if "429" in exc_str or "RESOURCE_EXHAUSTED" in exc_str:
                    logger.warning("Gemini rate-limited on %s, trying next model...", model)
                    continue
                else:
                    logger.exception("Gemini vibe-to-movie call failed on %s", model)
                    return []
        logger.error("All Gemini models exhausted")
        return []


def _extract_json_array(text: str) -> Optional[List[dict]]:
    """Robustly extract a JSON array from Gemini output, ignoring any extra text."""
    # Strip markdown code fences
    text = re.sub(r"```(?:json)?\s*", "", text)
    text = re.sub(r"```", "", text)
    text = text.strip()

    # Try parsing the whole text first
    try:
        data = json.loads(text)
        if isinstance(data, list):
            return data
    except json.JSONDecodeError:
        pass

    # Find the first [ ... ] block in the text
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group())
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass

    return None