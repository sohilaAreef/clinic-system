import pytest

from app.errors import (ArchivedPatient, PatientNotFound, PossibleDuplicate,
                        ValidationFailed)
from app.services.patient_service import PatientService
from tests.fakes import FakeRepo, sample


@pytest.fixture
def svc():
    return PatientService(FakeRepo())


def test_create_and_get(svc):
    pid = svc.save(sample())
    assert svc.get(pid)["full_name"] == "محمد أحمد علي"


def test_validation_blocks_save(svc):
    with pytest.raises(ValidationFailed) as exc:
        svc.save(sample(full_name="", phone="1"))
    assert {"full_name", "phone"} <= set(exc.value.errors)
    assert svc.stats()["active"] == 0


def test_duplicate_phone_warns_then_allows(svc):
    svc.save(sample())
    with pytest.raises(PossibleDuplicate) as exc:
        svc.save(sample(full_name="سارة محمد أحمد"))
    assert len(exc.value.matches) == 1
    pid = svc.save(sample(full_name="سارة محمد أحمد"), ignore_phone_duplicates=True)
    assert pid == 2


def test_duplicate_national_id_is_hard_error(svc):
    svc.save(sample(national_id="29001011234571"))
    with pytest.raises(ValidationFailed) as exc:
        svc.save(sample(full_name="علي حسن محمود", phone="01112345678",
                        national_id="29001011234571"))
    assert "national_id" in exc.value.errors


def test_edit_own_data_is_not_duplicate(svc):
    pid = svc.save(sample(national_id="29001011234571"))
    svc.save(sample(national_id="29001011234571", notes="تعديل"), patient_id=pid)
    assert svc.get(pid)["notes"] == "تعديل"


def test_archive_restore_and_edit_guard(svc):
    pid = svc.save(sample())
    svc.archive(pid)
    assert svc.search(status="active").total == 0
    assert svc.search(status="archived").total == 1
    with pytest.raises(ArchivedPatient):
        svc.save(sample(notes="x"), patient_id=pid)
    svc.restore(pid)
    assert svc.search(status="active").total == 1


def test_not_found(svc):
    with pytest.raises(PatientNotFound):
        svc.get(999)
    with pytest.raises(PatientNotFound):
        svc.archive(999)


def test_arabic_search_variants(svc):
    svc.save(sample(full_name="أحمد فاطمة علي", phone="01011111111"))
    svc.save(sample(full_name="مصطفى كمال", phone="01022222222"))
    assert svc.search("احمد").total == 1
    assert svc.search("إحمد فاطمه").total == 1
    assert svc.search("مصطفي").total == 1
    assert svc.search("0102222").total == 1
    assert svc.search("zzz").total == 0


def test_paging(svc):
    for i in range(30):
        svc.save(sample(full_name=f"مريض رقم{'ا' * (i % 5 + 1)} اسم", phone=f"0101000{i:04d}"))
    page1 = svc.search(page=1, page_size=10)
    assert (page1.total, page1.pages, len(page1.rows)) == (30, 3, 10)
    assert len(svc.search(page=3, page_size=10).rows) == 10
    assert svc.search(page=99, page_size=10).page == 3
