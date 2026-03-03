"""Tests for handler functions (unit-level, mocked Telegram objects)."""

import unittest
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))


class TestStartHandler(unittest.IsolatedAsyncioTestCase):
    async def test_start_sends_welcome(self):
        from handlers.start import start_handler

        update = MagicMock()
        update.message.reply_text = AsyncMock()
        context = MagicMock()

        await start_handler(update, context)

        update.message.reply_text.assert_awaited_once()
        text = update.message.reply_text.call_args[0][0]
        self.assertIn("Toothless", text)


class TestSearchHandler(unittest.IsolatedAsyncioTestCase):
    @patch("handlers.search.movie_service")
    async def test_search_no_query(self, mock_ms):
        from handlers.search import search_handler

        update = MagicMock()
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = []

        await search_handler(update, context)

        update.message.reply_text.assert_awaited_once()
        text = update.message.reply_text.call_args[0][0]
        self.assertIn("looking for", text.lower())

    @patch("handlers.search.movie_service")
    async def test_search_with_query(self, mock_ms):
        from handlers.search import search_handler
        from models.movie import Movie

        mock_ms.search_movies.return_value = [
            Movie(id=1, title="Test Movie", overview="Great", release_date="2024-01-01", vote_average=8.0, vote_count=100)
        ]

        update = MagicMock()
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = ["Test"]

        await search_handler(update, context)

        mock_ms.search_movies.assert_called_once_with("Test")
        text = update.message.reply_text.call_args[0][0]
        self.assertIn("Test Movie", text)


class TestVibeHandler(unittest.IsolatedAsyncioTestCase):
    async def test_vibe_no_args(self):
        from handlers.recommend import vibe_handler

        update = MagicMock()
        update.message.reply_text = AsyncMock()
        context = MagicMock()
        context.args = []

        await vibe_handler(update, context)

        update.message.reply_text.assert_awaited_once()
        text = update.message.reply_text.call_args[0][0]
        self.assertIn("vibe", text.lower())


if __name__ == "__main__":
    unittest.main()