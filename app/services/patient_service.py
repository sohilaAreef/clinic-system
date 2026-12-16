import math
from dataclasses import dataclass

from app.errors import (
    ArchivedPatient,
    DuplicateNationalId,
    PatientNotFound,
    PossibleDuplicate,
    ValidationFailed,
)
from app.repositories.patient_repository import PatientRepository
from app.services.validation import validate_patient
from app.utils.formatting import file_number


@dataclass
class PageResult:
    rows: list
    total: int
    page: int
    pages: int


class PatientService:
    def __init__(self, repo=None):
        self.repo = repo or PatientRepository()

    # ---- القراءة ----
    def get(self, patient_id):
        patient = self.repo.get(patient_id)
        if not patient:
            raise PatientNotFound("ملف المريض غير موجود.")
        return patient

    def search(self, query="", status="active", page=1, page_size=25):
        _, total = self.repo.search(query, status, 1, 0)
        pages = max(1, math.ceil(total / page_size))
        page = min(max(1, page), pages)
        rows, total = self.repo.search(query, status, page_size, (page - 1) * page_size)
        return PageResult(rows, total, page, pages)

    def stats(self):
        return self.repo.stats()

    # ---- الكتابة ----
    def save(self, raw, patient_id=None, ignore_phone_duplicates=False):
        """بتضيف مريض جديد (patient_id=None) أو بتعدّل مريض موجود. بترجع رقم الملف."""
        if patient_id is not None:
            existing = self.get(patient_id)
            if existing["is_archived"]:
                raise ArchivedPatient("هذا الملف مؤرشف. استرجعه أولًا لتتمكن من تعديله.")

        clean, errors = validate_patient(raw)

        if clean.get("national_id") and "national_id" not in errors:
            other = self.repo.find_by_national_id(clean["national_id"], patient_id)
            if other:
                where = " (مؤرشف)" if other["is_archived"] else ""
                errors["national_id"] = (
                    f"الرقم القومي مسجل للمريض: {other['full_name']}{where} "
                    f"— رقم الملف {file_number(other['id'])}."
                )
        if errors:
            raise ValidationFailed(errors)

        if not ignore_phone_duplicates:
            matches = self.repo.find_by_phone(clean["phone"], patient_id)
            if matches:
                raise PossibleDuplicate(matches)

        try:
            if patient_id is None:
                return self.repo.insert(clean)
            self.repo.update(patient_id, clean)
            return patient_id
        except DuplicateNationalId as exc:  # سباق نادر: حد سجّله في نفس اللحظة
            raise ValidationFailed({"national_id": exc.message}) from exc

    def archive(self, patient_id):
        self.get(patient_id)
        self.repo.set_archived(patient_id, True)

    def restore(self, patient_id):
        self.get(patient_id)
        self.repo.set_archived(patient_id, False)