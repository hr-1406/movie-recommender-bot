from __future__ import annotations

import logging
from typing import List

from telegram import Update
from telegram.ext import ContextTypes

from models.movie import Movie
from services.ai_service import AIService
from services.movie_service import MovieService
from utils.helpers import format_movie_list

logger = logging.getLogger(__name__)

ai_service = AIService()
movie_service = MovieService()


async def vibe_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /vibe <description> — AI-powered vibe recommendations."""
    vibe_text = " ".join(context.args) if context.args else ""
    if not vibe_text:
        await update.message.reply_text(
            "🐉 Tell me your vibe! Example:\n"
            "/vibe a rainy Sunday afternoon with a plot twist"
        )
        return

    await update.message.reply_text("🐉 Sniffing out movies that match your vibe… hang tight!")

    suggestions = await ai_service.vibe_to_movie_ids(vibe_text)
    if not suggestions:
        await update.message.reply_text(
            "😔 I couldn't find movies for that vibe right now. "
            "This can happen if the AI service is rate-limited. "
            "Wait a minute and try again!"
        )
        return

    # Fetch full details from TMDB for each suggestion
    tmdb_ids = [s["tmdb_id"] for s in suggestions if "tmdb_id" in s]
    movies: List[Movie] = movie_service.get_movies_by_ids(tmdb_ids)

    if not movies:
        # Fall back to just showing what Gemini suggested
        lines = ["🐉 *Toothless's picks for your vibe:*\n"]
        for i, s in enumerate(suggestions, 1):
            lines.append(f"*{i}.* {s.get('title', '?')} — _{s.get('reason', '')}_")
        await update.message.reply_text("\n".join(lines), parse_mode="Markdown")
        return

    # Attach Gemini's reason to each movie card
    reason_map = {s["tmdb_id"]: s.get("reason", "") for s in suggestions}
    parts = ["🐉 *Toothless's picks for your vibe:*\n"]
    for i, m in enumerate(movies, 1):
        reason = reason_map.get(m.id, "")
        parts.append(f"*{i}.* {m.format_card()}")
        if reason:
            parts.append(f"   💡 _{reason}_")
        parts.append("")

    await update.message.reply_text("\n".join(parts), parse_mode="Markdown")


async def surprise_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /surprise — one random hidden-gem indie film."""
    await update.message.reply_text("🐉 Digging through the treasure hoard for a hidden gem…")

    movie = movie_service.get_daily_surprise()
    if not movie:
        await update.message.reply_text("😔 Couldn't find a surprise right now. Try again later!")
        return

    text = f"🎁 *Toothless's Surprise Pick:*\n\n{movie.format_card()}"
    await update.message.reply_text(text, parse_mode="Markdown")