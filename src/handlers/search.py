from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

from services.movie_service import MovieService
from utils.helpers import format_movie_list

logger = logging.getLogger(__name__)

movie_service = MovieService()


async def search_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /search <query> — search TMDB by title."""
    query = " ".join(context.args) if context.args else ""
    if not query:
        await update.message.reply_text(
            "🔍 What movie are you looking for? Example:\n/search Inception"
        )
        return

    movies = movie_service.search_movies(query)
    # show top 5
    movies = movies[:5]
    text = format_movie_list(movies, header=f"🔍 *Search results for \"{query}\":*")
    await update.message.reply_text(text, parse_mode="Markdown")