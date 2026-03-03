from __future__ import annotations

import logging
import random
from typing import Dict, List, Optional

import requests

from config import Config
from models.movie import Movie

logger = logging.getLogger(__name__)


class MovieService:
    """Thin wrapper around the TMDB REST API."""

    def __init__(self) -> None:
        self.api_key: str = Config.TMDB_API_KEY
        self.base: str = Config.TMDB_BASE_URL
        self._genre_map: Dict[int, str] = {}

    # ── genre map (cached) ───────────────────────────────────

    def _ensure_genre_map(self) -> Dict[int, str]:
        if not self._genre_map:
            url = f"{self.base}/genre/movie/list"
            resp = requests.get(url, params={"api_key": self.api_key}, timeout=10)
            resp.raise_for_status()
            self._genre_map = {g["id"]: g["name"] for g in resp.json().get("genres", [])}
        return self._genre_map

    # ── public methods ───────────────────────────────────────

    def search_movies(self, query: str, page: int = 1) -> List[Movie]:
        """Search TMDB by title string."""
        url = f"{self.base}/search/movie"
        params = {"api_key": self.api_key, "query": query, "page": page}
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        gm = self._ensure_genre_map()
        return [Movie.from_tmdb(m, gm) for m in resp.json().get("results", [])]

    def get_movie(self, movie_id: int) -> Optional[Movie]:
        """Fetch a single movie by TMDB id."""
        url = f"{self.base}/movie/{movie_id}"
        resp = requests.get(url, params={"api_key": self.api_key}, timeout=10)
        if resp.status_code != 200:
            return None
        return Movie.from_tmdb(resp.json())

    def discover_movies(
        self,
        genre_ids: List[int] | None = None,
        min_rating: float = 0,
        max_rating: float = 10,
        sort_by: str = "vote_average.desc",
        page: int = 1,
        min_votes: int = 50,
    ) -> List[Movie]:
        """Use TMDB /discover/movie with filters."""
        params: dict = {
            "api_key": self.api_key,
            "sort_by": sort_by,
            "vote_average.gte": min_rating,
            "vote_average.lte": max_rating,
            "vote_count.gte": min_votes,
            "page": page,
        }
        if genre_ids:
            params["with_genres"] = ",".join(str(g) for g in genre_ids)
        url = f"{self.base}/discover/movie"
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        gm = self._ensure_genre_map()
        return [Movie.from_tmdb(m, gm) for m in resp.json().get("results", [])]

    def get_daily_surprise(self) -> Optional[Movie]:
        """Pick a random highly-rated, obscure indie film for the Daily Surprise."""
        random_page = random.randint(1, 20)
        movies = self.discover_movies(
            min_rating=7.0,
            max_rating=10,
            sort_by="vote_average.desc",
            min_votes=50,
            page=random_page,
        )
        # filter out blockbusters (vote_count < 5000 keeps it obscure-ish)
        obscure = [m for m in movies if m.vote_count < 5000]
        if not obscure:
            obscure = movies
        return random.choice(obscure) if obscure else None

    def get_movies_by_ids(self, ids: List[int]) -> List[Movie]:
        """Fetch multiple movies by their TMDB ids."""
        movies: List[Movie] = []
        for mid in ids:
            m = self.get_movie(mid)
            if m:
                movies.append(m)
        return movies