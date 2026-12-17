# Word Generator Bot 📚

A Telegram bot for English speakers learning Russian: it sends hard Russian words with their English translation. The bot operates in two modes: interactive word generation and daily scheduled word delivery.

## Features

- 🎯 **Interactive Mode**: Generate words on-demand with a simple button click
- ⏰ **Daily Delivery**: Automatic daily word delivery to subscribed users
- 📖 **Hard words**: Advanced nouns, verbs and adjectives, each with its English translation
- 👥 **User Management**: Automatic user registration and management
- 🐳 **Docker Support**: Easy deployment with Docker Compose

## Project Structure

```
word-generator/
├── data/
│   └── users.json         # Chat IDs allowed to use the bot (server only)
├── daily_sender_bot.py    # Scheduled daily word delivery bot
├── interactive_bot.py     # Interactive word generation bot
├── hard_words.py         # Builds the list of hard words
├── utils.py              # Translation and user list
├── broadcast.py          # One-off message to all users
├── docker-compose.yml    # Docker deployment configuration
└── README.md             # This file
```

## Components

### Interactive Bot (`interactive_bot.py`)
- Provides on-demand word generation via Telegram inline buttons
- Only answers chats listed in `data/users.json`

### Daily Sender Bot (`daily_sender_bot.py`)
- Sends one random word daily to all registered users
- Scheduled to run at 9 AM (configurable)

### Utilities (`utils.py`)
- `get_word_message()`: Picks a hard word and translates it (Google Translate, with Linguee as a fallback)
- `load_users()`: Reads the chat IDs from `data/users.json`

### Hard words (`hard_words.py`)
The words are not stored in files. When a bot starts, it builds the list in memory from
[wordfreq](https://github.com/rspeer/wordfreq)'s Russian frequency data:

1. Every word form (идти, иду, шёл…) is grouped under its dictionary form with pymorphy3.
2. Dictionary forms are ranked by how common they are. Ranks 5,000–20,000 count as hard:
   real words that learners rarely meet yet.
3. Names, places, abbreviations, slang, swear words and adjectives made from place names
   (азовский) are left out.

Each word picked is a noun, a verb or an adjective with equal chance. Building the list
takes about 20 seconds and runs in a separate process, so its memory is freed afterwards.
The interactive bot builds it at start-up; the daily bot builds it before its first send.

Word frequencies come from wordfreq, whose data is licensed
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

### Broadcast (`broadcast.py`)
Sends a one-off message to all users in `data/users.json`. Run it inside the bot container on the server:

```bash
sudo docker exec -w /app word_bot_interactive python broadcast.py "Message text" --dry-run   # preview
sudo docker exec -w /app word_bot_interactive python broadcast.py "Message text" --to 12345  # test on one chat
sudo docker exec -w /app word_bot_interactive python broadcast.py "Message text"             # send to everyone
```

## Setup & Installation

### Prerequisites
- Docker and Docker Compose
- Telegram Bot Token (obtain from [@BotFather](https://t.me/botfather))

### Environment Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd word-generator
   ```

2. **Create environment file:**
   ```bash
   echo "BOT_TOKEN=your_telegram_bot_token_here" > .env
   ```

3. **Run with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

## Usage

### Starting the Bot
1. Find your bot on Telegram using the username you set with BotFather
2. Send `/start` command to begin
3. Click the "Generate" button to get your first word
4. You'll automatically receive daily words at 9 AM

### Example Word Format
```
📖 оправдываться
🇬🇧 make excuses
```

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

If you encounter any issues or have suggestions, please open an issue in the GitHub repository.

---

**Happy Learning! 🎓📚**
