from datetime import date

from app.utils.formatting import age_text, file_number

T = date(2026, 12, 16)


def test_file_number():
    assert file_number(12) == "000012"


def test_age_text():
    assert age_text(None, T) == "—"
    assert age_text(date(1990, 12, 16), T) == "36 سنة"
    assert age_text(date(1990, 12, 17), T) == "35 سنة"
    assert age_text(date(2025, 12, 16), T) == "سنة"
    assert age_text(date(2024, 12, 16), T) == "سنتان"
    assert age_text(date(2020, 1, 1), T) == "6 سنوات"
    assert age_text(date(2026, 6, 16), T) == "6 أشهر"
    assert age_text(date(2026, 12, 10), T) == "أقل من شهر"
