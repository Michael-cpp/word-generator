import json
import os
import requests
from deep_translator import LingueeTranslator
from deep_translator.exceptions import BaseError

from hard_words import random_hard_word

GOOGLE_TRANSLATE_API = "https://translate.googleapis.com/translate_a/single"
USERS_FILE = '/app/data/users.json'

linguee = LingueeTranslator(source="russian", target="english")


def translate_with_google(word: str) -> str:
    response = requests.get(
        GOOGLE_TRANSLATE_API,
        params={"client": "gtx", "sl": "ru", "tl": "en", "dt": "t", "q": word},
        timeout=5
    )
    response.raise_for_status()
    return "".join(part[0] for part in response.json()[0])


def translate_with_linguee(word: str) -> str:
    return linguee.translate(word)


def translate_ru_to_en(word: str) -> str:
    for translate in (translate_with_google, translate_with_linguee):
        try:
            return translate(word)
        except (requests.RequestException, BaseError, ValueError, LookupError, TypeError) as e:
            print(f"{translate.__name__} failed: {e}")
    return None


def get_word_message() -> str:
    ru_word = random_hard_word()
    en_translation = translate_ru_to_en(ru_word)

    return (
        f"📖 {ru_word}\n"
        f"🇬🇧 {en_translation or 'translation unavailable'}"
    )

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    try:
        with open(USERS_FILE, 'r') as f:
            content = f.read().strip()
            return json.loads(content) if content else []
    except json.JSONDecodeError:
        return []

