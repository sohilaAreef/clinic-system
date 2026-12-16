from app.utils.arabic import normalize_arabic, to_ascii_digits


def test_hamza_forms_unified():
    assert normalize_arabic("أحمد") == normalize_arabic("احمد") == normalize_arabic("إحمد")
    assert normalize_arabic("آمنة") == normalize_arabic("امنه")


def test_taa_marbuta_and_alef_maqsura():
    assert normalize_arabic("فاطمة") == normalize_arabic("فاطمه")
    assert normalize_arabic("مصطفى") == normalize_arabic("مصطفي")


def test_diacritics_and_tatweel_removed():
    assert normalize_arabic("مُحَمَّد") == normalize_arabic("محمد")
    assert normalize_arabic("مـحـمـد") == "محمد"


def test_spaces_and_digits():
    assert normalize_arabic("  محمد    علي ") == "محمد علي"
    assert to_ascii_digits("٠١٠١٢٣") == "010123"


def test_empty_values():
    assert normalize_arabic("") == ""
    assert normalize_arabic(None) == ""
