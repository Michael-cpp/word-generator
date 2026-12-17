"""Picks hard Russian words for the bot to send.

The words come from wordfreq's frequency data. Every form of a word (идти, иду,
шёл...) is grouped under its dictionary form with pymorphy3, the dictionary forms
are ranked by how common they are, and ranks 5,000-20,000 count as hard: real
words that learners rarely meet yet. The list is built in memory; no word files
are kept.
"""
import random
import re
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

HARD_RANKS = (5_000, 20_000)
SOURCE_FORMS = 200_000  # how many of wordfreq's most common word forms to read

PARTS_OF_SPEECH = {"NOUN": "noun", "INFN": "verb", "VERB": "verb", "ADJF": "adjective"}
# Names, places, organisations, abbreviations, slang, informal, archaic and misspelled words.
SKIP_TAGS = {"Name", "Surn", "Patr", "Geox", "Orgn", "Trad", "Abbr", "Erro", "Dist", "Infr", "Slng", "Arch"}
CYRILLIC = re.compile(r"^[а-яё]+(-[а-яё]+)?$")
# Adjectives in -ский/-цкий are mostly made from place names (азовский, витебский).
# -ческий/-еский adjectives (психиатрический) are kept.
PLACE_ADJECTIVE = re.compile(r"[сц]кий$")
KEPT_ADJECTIVE = re.compile(r"(ческ|еск)ий$")
# Swear words that pymorphy3 does not tag, matched by their roots.
OBSCENE = re.compile(
    r"х[уy][йеёяю]|пизд|^бля|бляд|^(за|вы|на|у|по|пере|до|при|раз|от|под|съ|въ)?ъ?[её]б|"
    r"мудак|мудил|^сук[аиу]|^сучк|жоп|говн|^срать|^сра[лт]|дерьм|^(вы|от|по|пере|за|на)?трах[аин]|"
    r"гандон|пид[оа]р|^педик$|шлюх|залуп|^манда$|^мандав|дроч"
)

_hard_words: dict[str, list[str]] | None = None


def _keep(word: str, part_of_speech: str) -> bool:
    if OBSCENE.search(word):
        return False
    if part_of_speech == "adjective" and PLACE_ADJECTIVE.search(word) and not KEPT_ADJECTIVE.search(word):
        return False
    return True


def _build() -> dict[str, list[str]]:
    import pymorphy3
    from wordfreq import get_frequency_list

    morph = pymorphy3.MorphAnalyzer()
    frequency = defaultdict(float)
    part_of_speech = {}
    seen = 0
    # wordfreq stores words in buckets of equal frequency, 100 buckets per factor of 10.
    for bucket, forms in enumerate(get_frequency_list("ru")):
        if seen >= SOURCE_FORMS:
            break
        weight = 10 ** (-bucket / 100)
        for form in forms:
            seen += 1
            if len(form) < 3 or not CYRILLIC.match(form):
                continue
            parse = morph.parse(form)[0]
            tag = str(parse.tag)
            if parse.tag.POS not in PARTS_OF_SPEECH or not parse.is_known or any(t in tag for t in SKIP_TAGS):
                continue
            word = parse.normal_form
            frequency[word] += weight
            part_of_speech.setdefault(word, PARTS_OF_SPEECH[parse.tag.POS])

    ranked = sorted(frequency, key=frequency.get, reverse=True)
    hard = defaultdict(list)
    for word in ranked[HARD_RANKS[0]:HARD_RANKS[1]]:
        if _keep(word, part_of_speech[word]):
            hard[part_of_speech[word]].append(word)
    return dict(hard)


def load() -> None:
    """Builds the word list. Takes about 20 seconds.

    It runs in a separate process, so the memory the build needs is freed afterwards.
    """
    global _hard_words
    if _hard_words is None:
        with ProcessPoolExecutor(max_workers=1) as pool:
            _hard_words = pool.submit(_build).result()
        print(f"Hard words loaded: { {k: len(v) for k, v in _hard_words.items()} }")


def random_hard_word() -> str:
    """A random hard word. Nouns, verbs and adjectives are equally likely."""
    load()
    return random.choice(_hard_words[random.choice(list(_hard_words))])
