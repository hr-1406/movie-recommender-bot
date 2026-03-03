from __future__ import annotations

from typing import List

from models.movie import Movie


def format_movie_list(movies: List[Movie], header: str = "") -> str:
    """Format a list of Movie objects into a single Telegram message."""
    if not movies:
        return "🙁 No movies found."
    parts: list[str] = []
    if header:
        parts.append(header)
        parts.append("")
    for i, movie in enumerate(movies, start=1):
        parts.append(f"*{i}.* {movie.format_card()}")
        parts.append("")  # blank line separator
    return "\n".join(parts)


def truncate(text: str, max_len: int = 300) -> str:
    """Truncate text with an ellipsis if it exceeds *max_len*."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"