from telegram import Update
from telegram.ext import ContextTypes


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a welcome message when /start is issued."""
    welcome = (
        "🐉 *Hey there! I'm Toothless, your vibe-based movie recommender!*\n\n"
        "Tell me a mood, a feeling, or a vibe and I'll find movies that match.\n\n"
        "🎬 *Commands*\n"
        "/vibe — Describe a vibe and get movie picks\n"
        "  _Example: /vibe rainy Sunday afternoon with a plot twist_\n\n"
        "/search — Search movies by title\n"
        "  _Example: /search Inception_\n\n"
        "/surprise — Get a random hidden-gem movie right now\n\n"
        "/help — Show this message again"
    )
    await update.message.reply_text(welcome, parse_mode="Markdown")


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Alias for /start."""
    await start_handler(update, context)