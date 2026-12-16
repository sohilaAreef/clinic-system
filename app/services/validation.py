import re
from datetime import date

from app.utils.arabic import (
    clean_spaces,
    normalize_arabic,
    strip_diacritics,
    to_ascii_digits,
)

BLOOD_TYPES = ("A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-")
GENDERS = ("male", "female")

MAX_LEN = {
    "full_name": 150,
    "address": 255,
    "allergies": 2000,
    "chronic_diseases": 2000,
    "current_medications": 2000,
    "notes": 4000,
}

_NAME_RE = re.compile(r"^[^\W\d_]+(?:[ .'\-][^\W\d_]+)*\.?$")
_MOBILE_RE = re.compile(r"^01[0125]\d{8}$")
_LANDLINE_RE = re.compile(r"^0[2-9]\d{7,8}$")

# أكواد المحافظات في الرقم القومي المصري (88 = مولود بالخارج)
_GOV_CODES = {
    "01", "02", "03", "04", "11", "12", "13", "14", "15", "16", "17", "18", "19",
    "21", "22", "23", "24", "25", "26", "27", "28", "29", "31", "32", "33", "34",
    "35", "88",
}


def normalize_phone(raw):
    p = to_ascii_digits(raw or "")
    p = re.sub(r"[\s\-().]", "", p)
    if p.startswith("+20"):
        p = "0" + p[3:]
    elif p.startswith("0020"):
        p = "0" + p[4:]
    elif p.startswith("20") and len(p) == 12:
        p = "0" + p[2:]
    elif p.startswith("1") and len(p) == 10:
        p = "0" + p
    return p


def parse_national_id(raw):
    nid = to_ascii_digits(raw or "").strip()
    if not re.fullmatch(r"\d{14}", nid):
        return None
    century = {"2": 1900, "3": 2000}.get(nid[0])
    if century is None:
        return None
    try:
        born = date(century + int(nid[1:3]), int(nid[3:5]), int(nid[5:7]))
    except ValueError:
        return None
    if nid[7:9] not in _GOV_CODES:
        return None
    return {
        "birth_date": born,
        "gender": "male" if int(nid[12]) % 2 == 1 else "female",
    }


def _optional_text(raw, key, label, errors):
    value = (raw.get(key) or "").strip()
    if len(value) > MAX_LEN[key]:
        errors[key] = f"{label} طويل جدًا (الحد الأقصى {MAX_LEN[key]} حرف)."
    return value or None


def validate_patient(raw, today=None):
    """بياخد البيانات زي ما اتكتبت ويرجع (بيانات_نضيفة, أخطاء)."""
    today = today or date.today()
    errors = {}
    clean = {}

    # الاسم
    name = clean_spaces(raw.get("full_name"))
    if not name:
        errors["full_name"] = "اسم المريض مطلوب."
    elif len(name) > MAX_LEN["full_name"]:
        errors["full_name"] = f"الاسم طويل جدًا (الحد الأقصى {MAX_LEN['full_name']} حرف)."
    elif not _NAME_RE.match(strip_diacritics(name)):
        errors["full_name"] = "الاسم يجب أن يحتوي على حروف فقط (بدون أرقام أو رموز)."
    elif len(name.split()) < 2:
        errors["full_name"] = "اكتب الاسم الأول واسم الأب على الأقل."
    clean["full_name"] = name
    clean["search_name"] = normalize_arabic(name)

    # الموبايل
    phone = normalize_phone(raw.get("phone"))
    if not phone:
        errors["phone"] = "رقم الموبايل مطلوب."
    elif not _MOBILE_RE.match(phone):
        errors["phone"] = "رقم الموبايل غير صحيح (مثال: 01012345678)."
    clean["phone"] = phone

    phone2 = normalize_phone(raw.get("phone2"))
    if phone2 and not (_MOBILE_RE.match(phone2) or _LANDLINE_RE.match(phone2)):
        errors["phone2"] = "رقم الهاتف الإضافي غير صحيح."
    if phone2 and phone2 == phone:
        errors["phone2"] = "الرقم الإضافي مطابق للرقم الأساسي."
    clean["phone2"] = phone2 or None

    # النوع
    gender = raw.get("gender")
    if gender not in GENDERS:
        errors["gender"] = "اختر النوع."
        gender = None
    clean["gender"] = gender

    # الرقم القومي
    nid_raw = to_ascii_digits(raw.get("national_id") or "").strip()
    nid_info = None
    if nid_raw:
        nid_info = parse_national_id(nid_raw)
        if nid_info is None:
            errors["national_id"] = "الرقم القومي غير صحيح (يجب أن يكون 14 رقمًا صالحًا)."
        elif nid_info["birth_date"] > today:
            errors["national_id"] = "تاريخ الميلاد المستخرج من الرقم القومي في المستقبل."
            nid_info = None
    clean["national_id"] = nid_raw or None

    # تاريخ الميلاد
    born = raw.get("birth_date")
    if born is not None:
        if born > today:
            errors["birth_date"] = "تاريخ الميلاد لا يمكن أن يكون في المستقبل."
        elif born.year < 1900:
            errors["birth_date"] = "تاريخ الميلاد غير منطقي."

    if nid_info:
        if gender and gender != nid_info["gender"]:
            errors["gender"] = "النوع لا يطابق الرقم القومي."
        if born is None:
            born = nid_info["birth_date"]
        elif "birth_date" not in errors and born != nid_info["birth_date"]:
            errors["birth_date"] = "تاريخ الميلاد لا يطابق الرقم القومي."
    clean["birth_date"] = born

    # فصيلة الدم
    blood = (raw.get("blood_type") or "").strip().upper()
    if blood and blood not in BLOOD_TYPES:
        errors["blood_type"] = "فصيلة الدم غير صحيحة."
    clean["blood_type"] = blood or None

    # الحقول النصية
    clean["address"] = _optional_text(raw, "address", "العنوان", errors)
    clean["allergies"] = _optional_text(raw, "allergies", "الحساسية", errors)
    clean["chronic_diseases"] = _optional_text(raw, "chronic_diseases", "الأمراض المزمنة", errors)
    clean["current_medications"] = _optional_text(raw, "current_medications", "الأدوية الحالية", errors)
    clean["notes"] = _optional_text(raw, "notes", "الملاحظات", errors)

    return clean, errors