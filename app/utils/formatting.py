from datetime import date, datetime

GENDER_LABELS = {"male": "ذكر", "female": "أنثى"}


def file_number(patient_id):
    return f"{int(patient_id):06d}"


def gender_label(gender):
    return GENDER_LABELS.get(gender, "—")


def _plural(n, one, two, few, many):
    if n == 1:
        return one
    if n == 2:
        return two
    if 3 <= n <= 10:
        return f"{n} {few}"
    return f"{n} {many}"


def age_parts(born, today=None):
    today = today or date.today()
    months = (today.year - born.year) * 12 + (today.month - born.month)
    if today.day < born.day:
        months -= 1
    months = max(months, 0)
    return months // 12, months % 12


def age_text(born, today=None):
    if not born:
        return "—"
    years, months = age_parts(born, today)
    if years >= 1:
        return _plural(years, "سنة", "سنتان", "سنوات", "سنة")
    if months == 0:
        return "أقل من شهر"
    return _plural(months, "شهر", "شهران", "أشهر", "شهرًا")


def format_date(value):
    if not value:
        return "—"
    return value.strftime("%d/%m/%Y")


def format_datetime(value):
    if not value:
        return "—"
    if isinstance(value, datetime):
        return value.strftime("%d/%m/%Y  %I:%M %p").replace("AM", "ص").replace("PM", "م")
    return format_date(value)


def or_dash(value):
    value = (value or "").strip() if isinstance(value, str) else value
    return value if value else "—"