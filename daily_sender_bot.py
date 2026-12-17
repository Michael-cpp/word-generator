from telegram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from utils import get_word_message, load_users
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

import os
import asyncio

BOT_TOKEN = os.getenv('BOT_TOKEN')
bot = Bot(token=BOT_TOKEN)

async def send_daily_word():
    word = get_word_message()
    if not word:
        print("No word to send.")
        return

    users = load_users()
    print(f"Loaded users: {users}")

    # Create the same inline keyboard as in the interactive bot
    keyboard = [[InlineKeyboardButton("Generate Another", callback_data='generate')]]
    markup = InlineKeyboardMarkup(keyboard)

    for chat_id in users:
        try:
            await bot.send_message(chat_id=chat_id, text=word, reply_markup=markup)
            print(f"Sent word to {chat_id}")
        except Exception as e:
            print(f"Failed to send to {chat_id}: {e}")

async def main():
    print("Starting daily word scheduler...")
    # The word list is built on the first send, not now, so this bot and the
    # interactive bot don't both build it at the same time after a restart.

    # Initialize scheduler
    scheduler = AsyncIOScheduler()
    scheduler.add_job(send_daily_word, 'cron', hour=9)
    scheduler.start()

    # Run the event loop
    await asyncio.Event().wait()  # This keeps the loop running indefinitely

if __name__ == '__main__':
    asyncio.run(main())
