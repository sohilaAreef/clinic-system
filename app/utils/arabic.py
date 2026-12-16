import re

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_LETTERS = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ة": "ه", "ى": "ي"})
_DIACRITICS = re.compile("[\u064B-\u065F\u0670\u0640]")  # تشكيل + تطويل
_SPACES = re.compile(r"\s+")


def to_ascii_digits(text):
    return (text or "").translate(_DIGITS)


def clean_spaces(text):
    return _SPACES.sub(" ", text or "").strip()


def strip_diacritics(text):
    return _DIACRITICS.sub("", text or "")


def normalize_arabic(text):
    if not text:
        return ""
    text = to_ascii_digits(text)
    text = strip_diacritics(text)
    text = text.translate(_LETTERS)
    return clean_spaces(text).lower()