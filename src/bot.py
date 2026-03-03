"""
Toothless 🐉 — AI Vibe Movie Recommender Telegram Bot
Run this file to start the bot locally.
"""

from __future__ import annotations

import logging
import sys
import os

# Ensure the src directory is on the path so local imports work
sys.path.insert(0, os.path.dirname(__file__))

from telegram.ext import ApplicationBuilder, CommandHandler

from config import Config
from handlers.start import start_handler, help_handler
from handlers.recommend import vibe_handler, surprise_handler
from handlers.search import search_handler
from services.movie_service import MovieService

# ── Logging ───────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(name)-20s | %(levelname)-7s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("toothless")

# ── Daily Surprise scheduler ─────────────────────────────────

_subscribed_chats: set[int] = set()


async def subscribe_handler(update, context):
    """Toggle Daily Surprise subscription for this chat."""
    chat_id = update.effective_chat.id
    if chat_id in _subscribed_chats:
        _subscribed_chats.discard(chat_id)
        await update.message.reply_text("🐉 Daily Surprise *disabled*. Use /daily to re-enable.", parse_mode="Markdown")
    else:
        _subscribed_chats.add(chat_id)
        await update.message.reply_text(
            f"🐉 Daily Surprise *enabled*! You'll get a hidden-gem movie every day at "
            f"{Config.DAILY_SURPRISE_HOUR:02d}:{Config.DAILY_SURPRISE_MINUTE:02d}.",
            parse_mode="Markdown",
        )


async def _send_daily_surprise(context) -> None:
    """Callback fired by the job queue once a day."""
    ms = MovieService()
    movie = ms.get_daily_surprise()
    if not movie:
        return
    text = f"🌅 *Toothless's Daily Surprise:*\n\n{movie.format_card()}"
    for chat_id in list(_subscribed_chats):
        try:
            await context.bot.send_message(chat_id=chat_id, text=text, parse_mode="Markdown")
        except Exception:
            logger.warning("Could not send daily surprise to %s", chat_id)


# ── Main ──────────────────────────────────────────────────────

def main() -> None:
    if not Config.TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not set. Add it to your .env file.")
        sys.exit(1)
    if not Config.TMDB_API_KEY:
        logger.error("TMDB_API_KEY is not set. Add it to your .env file.")
        sys.exit(1)
    if not Config.GEMINI_API_KEY:
        logger.warning("GEMINI_API_KEY is not set. /vibe will not work.")

    app = ApplicationBuilder().token(Config.TELEGRAM_BOT_TOKEN).build()

    # Register commands
    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(CommandHandler("help", help_handler))
    app.add_handler(CommandHandler("vibe", vibe_handler))
    app.add_handler(CommandHandler("surprise", surprise_handler))
    app.add_handler(CommandHandler("search", search_handler))
    app.add_handler(CommandHandler("daily", subscribe_handler))

    # Schedule Daily Surprise job
    job_queue = app.job_queue
    if job_queue is not None:
        from datetime import time as dt_time
        job_queue.run_daily(
            _send_daily_surprise,
            time=dt_time(hour=Config.DAILY_SURPRISE_HOUR, minute=Config.DAILY_SURPRISE_MINUTE),
            name="daily_surprise",
        )

    logger.info("🐉 Toothless is online! Press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()