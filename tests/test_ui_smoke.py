"""اختبارات سريعة للواجهة بدون عرض شاشات (offscreen) وبدون MySQL."""
import pytest

pytest.importorskip("PySide6")
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QFrame  # noqa: E402

from app.services.patient_service import PatientService  # noqa: E402
from app.ui import patient_list_page  # noqa: E402
from app.ui.patient_form import PatientFormDialog  # noqa: E402
from app.ui.patient_list_page import PatientListPage  # noqa: E402
from app.ui.patient_profile import PatientProfileDialog  # noqa: E402
from app.ui.styles import STYLE  # noqa: E402
from tests.fakes import FakeRepo, sample  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance() or QApplication([])
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    app.setStyleSheet(STYLE)
    return app


@pytest.fixture
def svc():
    return PatientService(FakeRepo())


def test_empty_state_then_rows(qapp, svc):
    page = PatientListPage(svc)
    assert "لا يوجد مرضى" in page.empty_label.text()
    svc.save(sample(allergies="البنسلين"))
    svc.save(sample(full_name="سارة محمود حسن", phone="01122223333"))
    page.refresh()
    assert page.table.rowCount() == 2
    assert page.stack.currentWidget() is page.table


def test_search_no_results_message(qapp, svc):
    svc.save(sample())
    page = PatientListPage(svc)
    page.search_edit.setText("مفيش")
    page._search_changed()
    assert page.table.rowCount() == 0
    assert "لا توجد نتائج" in page.empty_label.text()


def test_selection_enables_buttons_and_archive_flow(qapp, svc, monkeypatch):
    pid = svc.save(sample())
    page = PatientListPage(svc)
    assert not page.view_btn.isEnabled()
    page.table.setCurrentCell(0, 0)
    assert page.view_btn.isEnabled() and page.edit_btn.isEnabled()
    monkeypatch.setattr(patient_list_page, "ask", lambda *a, **k: True)
    page.toggle_archive()
    assert svc.get(pid)["is_archived"] == 1
    assert page.table.rowCount() == 0
    page.status_combo.setCurrentIndex(1)  # المؤرشفون
    assert page.table.rowCount() == 1
    page.table.setCurrentCell(0, 0)
    assert page.archive_btn.text() == "استرجاع" and not page.edit_btn.isEnabled()
    page.toggle_archive()
    assert svc.get(pid)["is_archived"] == 0


def test_form_validation_errors_shown(qapp, svc):
    dlg = PatientFormDialog(svc)
    dlg._save()
    assert dlg.saved_id is None
    assert dlg.fields["full_name"].error.isVisibleTo(dlg)
    assert dlg.fields["phone"].error.text()
    assert dlg.fields["gender"].error.text()


def test_form_saves_and_autofills_from_national_id(qapp, svc):
    dlg = PatientFormDialog(svc)
    dlg.name_edit.setText("محمد أحمد علي")
    dlg.phone_edit.setText("٠١٠١٢٣٤٥٦٧٨")
    dlg.nid_edit.setText("29001011234571")
    assert dlg.gender_combo.currentData() == "male"
    assert dlg.birth_edit.date().year() == 1990
    dlg._save()
    assert dlg.saved_id == 1
    assert svc.get(1)["phone"] == "01012345678"


def test_form_edit_populates_and_updates(qapp, svc):
    pid = svc.save(sample(allergies="الغبار", blood_type="A+"))
    dlg = PatientFormDialog(svc, svc.get(pid))
    assert dlg.name_edit.text() == "محمد أحمد علي"
    assert dlg.blood_combo.currentData() == "A+"
    dlg.notes_edit.setPlainText("ملاحظة جديدة")
    dlg._save()
    assert svc.get(pid)["notes"] == "ملاحظة جديدة"


def test_profile_shows_allergy_banner(qapp, svc):
    pid = svc.save(sample(allergies="البنسلين"))
    dlg = PatientProfileDialog(svc, pid)
    assert not dlg.failed
    assert dlg.findChild(QFrame, "allergyBanner") is not None
    pid2 = svc.save(sample(full_name="منى سعيد علي", phone="01155556666"))
    dlg2 = PatientProfileDialog(svc, pid2)
    assert dlg2.findChild(QFrame, "allergyBanner") is None
