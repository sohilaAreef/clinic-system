"""بيضيف مرضى وهميين لاختبار السرعة والبحث. الاستخدام:

    python -m scripts.seed_fake_patients 5000

كل مريض وهمي مكتوب في ملاحظاته [TEST] عشان تقدري تمسحيهم قبل التسليم (من Workbench بـ root):

    DELETE FROM clinic_db.patients WHERE notes = '[TEST]';
"""
import random
import sys
import time

from app.repositories.patient_repository import PatientRepository
from app.services.validation import validate_patient

FIRST = ["محمد", "أحمد", "محمود", "مصطفى", "علي", "حسن", "إبراهيم", "عمر", "يوسف", "خالد",
         "فاطمة", "سارة", "منى", "هدى", "آية", "نور", "ياسمين", "مريم", "إيمان", "رنا"]
FATHER = ["أحمد", "محمد", "عبد الله", "سعيد", "إسماعيل", "حسين", "كمال", "جمال", "فتحي", "رمضان"]
FAMILY = ["علي", "حسن", "السيد", "عبد الرحمن", "الشريف", "النجار", "عثمان", "سالم", "منصور", "زكي"]
ALLERGIES = [None, None, None, None, "البنسلين", "الأسبرين", "الغبار", "المأكولات البحرية"]


def make_patient(i):
    gender = random.choice(["male", "female"])
    pool = FIRST[:10] if gender == "male" else FIRST[10:]
    raw = {
        "full_name": f"{random.choice(pool)} {random.choice(FATHER)} {random.choice(FAMILY)}",
        "phone": "01" + random.choice("0125") + "".join(random.choices("0123456789", k=8)),
        "gender": gender,
        "allergies": random.choice(ALLERGIES) or "",
        "notes": "[TEST]",
    }
    clean, errors = validate_patient(raw)
    assert not errors, errors
    return clean


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    repo = PatientRepository()
    start = time.time()
    done = 0
    while done < count:
        n = min(500, count - done)
        repo.insert_many([make_patient(i) for i in range(n)])
        done += n
        print(f"{done}/{count} ...", flush=True)
    print(f"تم إضافة {count} مريض وهمي في {time.time() - start:.1f} ثانية.")


if __name__ == "__main__":
    main()
