```
     _    ___      _            _     _              _     ____        _
    / \  |_ _|    / \   ___ ___(_)___| |_ __ _ _ __ | |_  | __ )  ___ | |_
   / _ \  | |    / _ \ / __/ __| / __| __/ _` | '_ \| __| |  _ \ / _ \| __|
  / ___ \ | |   / ___ \\__ \__ \ \__ \ || (_| | | | | |_  | |_) | (_) | |_
 /_/   \_\___|  /_/   \_\___/___/_|___/\__\__,_|_| |_|\__| |____/ \___/ \__|
```

<p align="center">
  <strong>Telegram bot powered by OpenAI with conversation memory, streaming responses, and multiple AI personas</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/build-passing-brightgreen?style=flat-square" alt="Build Status">
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="License">
  <img src="https://img.shields.io/badge/python-3.11+-yellow?style=flat-square&logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/aiogram-3.x-blue?style=flat-square" alt="aiogram">
  <img src="https://img.shields.io/badge/OpenAI-GPT--4o-412991?style=flat-square&logo=openai&logoColor=white" alt="OpenAI">
</p>

---

## Features

- **Streaming Responses** — Real-time token-by-token output directly in Telegram
- **Conversation History** — SQLite-backed persistent message storage per user
- **Context Window Management** — Automatic trimming and summarization to stay within token limits
- **Rate Limiting** — Per-user request throttling to prevent abuse
- **Multiple AI Personas** — Switch between 5 built-in personas or create your own
- **FSM-based State Management** — Persona selection flow using aiogram finite state machines
- **Docker Ready** — Production Dockerfile included

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Bot Framework | [aiogram 3.x](https://docs.aiogram.dev/) |
| AI Backend | [OpenAI API](https://platform.openai.com/) (GPT-4o) |
| Database | SQLite via [aiosqlite](https://github.com/omnilib/aiosqlite) |
| Language | Python 3.11+ |
| Containerization | Docker |

## Project Structure

```
ai-assistant-bot/
├── src/ai_assistant_bot/
│   ├── handlers/          # Telegram command & message handlers
│   │   ├── start.py       # /start, /help, /stats, /clear, /context
│   │   ├── chat.py        # Main chat handler with streaming
│   │   └── persona.py     # Persona selection FSM
│   ├── services/          # Business logic layer
│   │   ├── database.py    # SQLite operations
│   │   ├── openai_service.py  # OpenAI API client
│   │   ├── rate_limiter.py    # Per-user rate limiting
│   │   └── context_manager.py # Context window management
│   ├── models/            # Data models
│   │   ├── user.py        # User model
│   │   ├── message.py     # Message model with roles
│   │   └── persona.py     # Persona definitions & FSM states
│   ├── middlewares/       # aiogram middlewares
│   │   ├── rate_limit.py  # Rate limit middleware
│   │   └── logging_middleware.py  # Request logging
│   ├── bot.py             # Bot initialization & startup
│   └── config.py          # Configuration management
├── tests/                 # Test suite
├── Dockerfile
├── Makefile
├── requirements.txt
└── .env.example
```

## Installation

### Prerequisites

- Python 3.11 or higher
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- OpenAI API Key (from [platform.openai.com](https://platform.openai.com/))

### Setup

```bash
git clone https://github.com/N3XT3R1337/ai-assistant-bot.git
cd ai-assistant-bot

python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

make install
```

### Configuration

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
TELEGRAM_BOT_TOKEN=your-telegram-bot-token
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4o
```

### Run

```bash
make run
```

### Docker

```bash
make docker-build
make docker-run
```

## Usage

### Basic Chat

Send any message to the bot and it will respond using GPT-4o with streaming output.

### Commands

| Command | Description |
|---------|-------------|
| `/start` | Initialize the bot and see welcome message |
| `/help` | List all available commands |
| `/persona` | Switch between AI personas |
| `/stats` | View your usage statistics |
| `/context` | Check context window utilization |
| `/clear` | Reset your conversation history |

### Persona Modes

The bot supports multiple AI personas that change its behavior:

```
🤖 Default   — General-purpose helpful assistant
💻 Coder     — Expert software engineer
✍️ Writer    — Creative storyteller
📊 Analyst   — Data analysis specialist
🎓 Tutor     — Patient teacher
✨ Custom    — Define your own persona
```

Switch personas with `/persona` and select from the inline keyboard, or choose "Custom" to define your own system prompt.

### Example Conversation

```
User: /persona
Bot:  Choose a Persona 🎭
      [💻 Code Expert] [✍️ Creative Writer]
      [📊 Data Analyst] [🎓 Patient Tutor]
      [✨ Custom Persona]

User: [selects 💻 Code Expert]
Bot:  💻 Persona Changed
      Now using: Code Expert
      Expert programmer and software engineer

User: How do I implement a binary search in Python?
Bot:  def binary_search(arr, target):
          left, right = 0, len(arr) - 1
          while left <= right:
              mid = (left + right) // 2
              if arr[mid] == target:
                  return mid
              elif arr[mid] < target:
                  left = mid + 1
              else:
                  right = mid - 1
          return -1
      ...
```

## Testing

```bash
make test
```

Run with coverage:

```bash
make test-cov
```

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/N3XT3R1337">panaceya</a>
</p>
