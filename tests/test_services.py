"""Tests for service classes (unit-level, mocked HTTP)."""

import unittest
from unittest.mock import patch, MagicMock
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from models.movie import Movie


class TestMovieModel(unittest.TestCase):
    def test_from_tmdb(self):
        data = {
            "id": 550,
            "title": "Fight Club",
            "overview": "An insomniac office worker…",
            "release_date": "1999-10-15",
            "vote_average": 8.4,
            "vote_count": 26000,
            "poster_path": "/pB8BM7pdSp6B6Ih7QZ4DrQ3PmJK.jpg",
            "genre_ids": [18, 53],
        }
        genre_map = {18: "Drama", 53: "Thriller"}
        movie = Movie.from_tmdb(data, genre_map)

        self.assertEqual(movie.id, 550)
        self.assertEqual(movie.title, "Fight Club")
        self.assertEqual(movie.year, "1999")
        self.assertIn("Drama", movie.genre_names)
        self.assertIn("Thriller", movie.genre_names)
        self.assertTrue(movie.poster_url.startswith("https://"))

    def test_format_card(self):
        movie = Movie(
            id=1,
            title="Test",
            overview="A test movie.",
            release_date="2024-06-01",
            vote_average=7.5,
            vote_count=200,
            genre_names=["Comedy"],
        )
        card = movie.format_card()
        self.assertIn("Test", card)
        self.assertIn("7.5", card)
        self.assertIn("Comedy", card)


class TestMovieService(unittest.TestCase):
    @patch("services.movie_service.requests.get")
    def test_search_movies(self, mock_get):
        from services.movie_service import MovieService

        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.raise_for_status = MagicMock()
        mock_resp.json.return_value = {
            "results": [
                {
                    "id": 27205,
                    "title": "Inception",
                    "overview": "Dom Cobb…",
                    "release_date": "2010-07-15",
                    "vote_average": 8.3,
                    "vote_count": 30000,
                    "poster_path": "/qmDpIHrmpJINaRKAfWQfftjCdyi.jpg",
                    "genre_ids": [28, 878],
                }
            ],
            "genres": [{"id": 28, "name": "Action"}, {"id": 878, "name": "Sci-Fi"}],
        }
        mock_get.return_value = mock_resp

        ms = MovieService()
        ms._genre_map = {28: "Action", 878: "Sci-Fi"}
        movies = ms.search_movies("Inception")

        self.assertEqual(len(movies), 1)
        self.assertEqual(movies[0].title, "Inception")


if __name__ == "__main__":
    unittest.main()