# Toothless -- AI Vibe Movie Recommender Bot

A Telegram bot that recommends movies based on **vibes**, not boring genre filters. Describe your mood -- *"something that feels like a rainy Sunday afternoon with a plot twist"* -- and Toothless uses **Google Gemini** + **TMDB** to find the perfect films.

## Features

| Command | What it does |
|---------|-------------|
| `/start` | Welcome message and command list |
| `/vibe <description>` | Describe a mood/vibe and get 5 AI-picked movies |
| `/search <title>` | Classic TMDB title search |
| `/surprise` | One random hidden-gem movie on demand |
| `/daily` | Toggle a daily surprise movie every morning |
| `/help` | Show help |

## Tech Stack

- **Python 3.10+**
- **python-telegram-bot v20+** (async)
- **Google Gemini 2.0 Flash** for vibe to movie translation
- **TMDB API** for movie data
- **APScheduler** (via PTB job queue) for daily surprise

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/yourusername/movie-recommender-bot.git
cd movie-recommender-bot
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

### 2. Get your API keys

| Key | Where to get it |
|-----|----------------|
| `TELEGRAM_BOT_TOKEN` | Talk to [@BotFather](https://t.me/BotFather) on Telegram |
| `TMDB_API_KEY` | [TMDB API Settings](https://www.themoviedb.org/settings/api) (free account) |
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/app/apikey) |

### 3. Create your `.env`

```bash
copy .env.example .env      # Windows
# cp .env.example .env      # macOS / Linux
```

Open `.env` and paste your keys.

### 4. Run the bot

```bash
python src/bot.py
```

You should see `Toothless is online!` -- now open Telegram and send `/start` to your bot.

## Running Tests

```bash
python -m pytest tests/ -v
```

## Project Structure

```
movie-recommender-bot/
|-- src/
|   |-- bot.py              # Entry point -- registers handlers and starts polling
|   |-- config.py           # Loads .env into a Config class
|   |-- handlers/
|   |   |-- start.py        # /start and /help
|   |   |-- recommend.py    # /vibe and /surprise
|   |   |-- search.py       # /search
|   |-- services/
|   |   |-- ai_service.py   # Gemini integration (vibe to movie IDs)
|   |   |-- movie_service.py# TMDB API wrapper
|   |-- models/
|   |   |-- movie.py        # Movie dataclass
|   |-- utils/
|       |-- helpers.py      # Formatting utilities
|-- tests/
|   |-- test_handlers.py
|   |-- test_services.py
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- README.md
|-- LICENSE
```

## Contributing

Pull requests welcome! Open an issue first for major changes.

## License

MIT -- see [LICENSE](LICENSE) for details.
