from datetime import date

import pytest

from app.services.validation import normalize_phone, parse_national_id, validate_patient
from tests.fakes import sample

TODAY = date(2026, 12, 16)


def run(**over):
    return validate_patient(sample(**over), today=TODAY)


def test_valid_patient_has_no_errors():
    clean, errors = run()
    assert errors == {}
    assert clean["search_name"] == "محمد احمد علي"
    assert clean["phone"] == "01012345678"


@pytest.mark.parametrize("name", ["", "   ", "محمد", "محمد 3", "محمد @ علي", "x" * 200])
def test_bad_names(name):
    _, errors = run(full_name=name)
    assert "full_name" in errors


def test_name_with_diacritics_and_english_ok():
    assert run(full_name="مُحَمَّد أحمد")[1] == {}
    assert run(full_name="John O'Brien")[1] == {}


@pytest.mark.parametrize("raw,expected", [
    ("01012345678", "01012345678"),
    ("+20 101 234 5678", "01012345678"),
    ("0020-101-234-5678", "01012345678"),
    ("201012345678", "01012345678"),
    ("1012345678", "01012345678"),
    ("٠١٠١٢٣٤٥٦٧٨", "01012345678"),
])
def test_phone_normalization(raw, expected):
    assert normalize_phone(raw) == expected
    assert run(phone=raw)[1] == {}


@pytest.mark.parametrize("phone", ["", "123", "01312345678", "0101234567", "abc"])
def test_bad_phone(phone):
    assert "phone" in run(phone=phone)[1]


def test_phone2_landline_ok_and_same_as_main_rejected():
    assert run(phone2="0225551234")[1] == {}
    assert "phone2" in run(phone2="01012345678")[1]
    assert "phone2" in run(phone2="55")[1]


def test_gender_required():
    assert "gender" in run(gender=None)[1]


def test_future_birth_date_rejected():
    assert "birth_date" in run(birth_date=date(2027, 1, 1))[1]
    assert "birth_date" in run(birth_date=date(1800, 1, 1))[1]


def test_national_id_parse():
    info = parse_national_id("29001011234571")
    assert info == {"birth_date": date(1990, 1, 1), "gender": "male"}
    assert parse_national_id("30501011234562")["gender"] == "female"
    assert parse_national_id("30501011234562")["birth_date"] == date(2005, 1, 1)
    assert parse_national_id("12345") is None
    assert parse_national_id("29013321234567") is None   # شهر 13
    assert parse_national_id("29001019934567") is None   # محافظة غلط
    assert parse_national_id("49001011234567") is None   # قرن غلط


def test_national_id_autofills_birth_date():
    clean, errors = run(national_id="29001011234571", gender="male")
    assert errors == {}
    assert clean["birth_date"] == date(1990, 1, 1)


def test_national_id_mismatch_with_gender_or_birth_date():
    assert "gender" in run(national_id="29001011234571", gender="female")[1]
    assert "birth_date" in run(national_id="29001011234571", birth_date=date(1991, 1, 1))[1]


def test_national_id_invalid():
    assert "national_id" in run(national_id="123")[1]
    assert "national_id" in run(national_id="39912311234567")[1]


def test_blood_type():
    assert run(blood_type="o+")[0]["blood_type"] == "O+"
    assert "blood_type" in run(blood_type="Z+")[1]


def test_long_text_rejected_and_empty_becomes_none():
    assert "notes" in run(notes="x" * 5000)[1]
    clean, _ = run(address="   ")
    assert clean["address"] is None
