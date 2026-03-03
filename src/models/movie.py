from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Movie:
    """Represents a movie fetched from TMDB."""

    id: int
    title: str
    overview: str
    release_date: str = ""
    vote_average: float = 0.0
    vote_count: int = 0
    poster_path: Optional[str] = None
    genre_names: List[str] = field(default_factory=list)

    # ── Helpers ───────────────────────────────────────────────

    @property
    def year(self) -> str:
        return self.release_date[:4] if self.release_date else "N/A"

    @property
    def poster_url(self) -> Optional[str]:
        if self.poster_path:
            return f"https://image.tmdb.org/t/p/w500{self.poster_path}"
        return None

    def format_card(self) -> str:
        """Return a nicely formatted Telegram message card."""
        stars = f"{'⭐' * round(self.vote_average / 2)}"
        genres = ", ".join(self.genre_names) if self.genre_names else "—"
        lines = [
            f"🎬 *{self.title}* ({self.year})",
            f"📊 {self.vote_average}/10 {stars}  ({self.vote_count} votes)",
            f"🎭 {genres}",
            "",
            self.overview or "_No overview available._",
        ]
        return "\n".join(lines)

    # ── Factory ───────────────────────────────────────────────

    @classmethod
    def from_tmdb(cls, data: dict, genre_map: dict | None = None) -> Movie:
        """Build a Movie from a raw TMDB JSON dict."""
        genre_names: List[str] = []
        if genre_map and "genre_ids" in data:
            genre_names = [genre_map[gid] for gid in data.get("genre_ids", []) if gid in genre_map]
        elif "genres" in data:
            genre_names = [g["name"] for g in data.get("genres", [])]

        return cls(
            id=data["id"],
            title=data.get("title", "Unknown"),
            overview=data.get("overview", ""),
            release_date=data.get("release_date", ""),
            vote_average=data.get("vote_average", 0),
            vote_count=data.get("vote_count", 0),
            poster_path=data.get("poster_path"),
            genre_names=genre_names,
        )