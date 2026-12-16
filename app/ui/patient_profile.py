from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QVBoxLayout, QWidget,
)

from app.errors import AppError
from app.ui.patient_form import PatientFormDialog
from app.ui.widgets import ask, error_box, make_card
from app.utils.formatting import (
    age_text, file_number, format_date, format_datetime, gender_label, or_dash,
)


class PatientProfileDialog(QDialog):
    """ملف المريض: بيانات كاملة، والحساسية ظاهرة في بانر أحمر في أول الصفحة."""

    def __init__(self, service, patient_id, parent=None):
        super().__init__(parent)
        self.service = service
        self.patient_id = patient_id
        self.changed = False  # القائمة تعرف منها إنها تحدّث نفسها
        self.failed = False   # لو الملف مش موجود أو حصل خطأ في التحميل
        self.setWindowTitle("ملف المريض")
        avail = self.screen().availableGeometry()
        self.resize(820, min(720, avail.height() - 90))
        self.setMinimumSize(640, 480)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        root.addWidget(self.scroll, 1)

        buttons = QHBoxLayout()
        self.edit_btn = QPushButton("تعديل البيانات")
        self.edit_btn.setObjectName("primary")
        self.edit_btn.clicked.connect(self._edit)
        self.archive_btn = QPushButton()
        self.archive_btn.clicked.connect(self._toggle_archive)
        close_btn = QPushButton("إغلاق")
        close_btn.clicked.connect(self.accept)
        buttons.addWidget(self.edit_btn)
        buttons.addWidget(self.archive_btn)
        buttons.addStretch()
        buttons.addWidget(close_btn)
        root.addLayout(buttons)

        self.patient = None
        self._load()

    def _load(self):
        try:
            self.patient = self.service.get(self.patient_id)
        except AppError as exc:
            error_box(self, exc.message)
            self.failed = True
            return
        self._render(self.patient)

    # ---------- العرض ----------
    def _info_card(self, title, rows):
        card, lay = make_card(title)
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(8)
        for i, (key, value) in enumerate(rows):
            k = QLabel(key)
            k.setObjectName("infoKey")
            k.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)
            k.setMinimumWidth(130)
            text = str(or_dash(value))
            if text.isascii():
                text = "\u200e" + text + "\u200e"  # عشان B+ متتقلبش لـ +B
            v = QLabel(text)
            v.setObjectName("infoValue")
            v.setWordWrap(True)
            # محاذاة مطلقة لليمين: الأرقام والنص العربي الاتنين يلزقوا جنب اسم الحقل
            v.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignAbsolute | Qt.AlignmentFlag.AlignTop)
            v.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            grid.addWidget(k, i, 0, Qt.AlignmentFlag.AlignTop)
            grid.addWidget(v, i, 1)
        grid.setColumnStretch(1, 1)
        lay.addLayout(grid)
        return card

    def _banner(self, object_name, text, text_object=None):
        frame = QFrame()
        frame.setObjectName(object_name)
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(16, 12, 16, 12)
        label = QLabel(text)
        label.setWordWrap(True)
        if text_object:
            label.setObjectName(text_object)
        lay.addWidget(label)
        return frame

    def _render(self, p):
        body = QWidget()
        col = QVBoxLayout(body)
        col.setContentsMargins(0, 0, 6, 0)
        col.setSpacing(12)

        head, head_lay = make_card("")
        head_lay.itemAt(0).widget().hide()
        name = QLabel(p["full_name"])
        name.setObjectName("patientName")
        name.setWordWrap(True)
        name.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        head_lay.addWidget(name)
        chips = QHBoxLayout()
        for text, obj in (
            (f"رقم الملف {file_number(p['id'])}", "chip"),
            (gender_label(p["gender"]), "chip"),
            (f"السن: {age_text(p['birth_date'])}", "chip"),
        ):
            chip = QLabel(text)
            chip.setObjectName(obj)
            chips.addWidget(chip)
        if p["is_archived"]:
            badge = QLabel("مؤرشف")
            badge.setObjectName("badge")
            chips.addWidget(badge)
        chips.addStretch()
        head_lay.addLayout(chips)
        col.addWidget(head)

        if p["is_archived"]:
            col.addWidget(self._banner(
                "archivedBanner",
                "هذا الملف مؤرشف ولا يظهر في القائمة الرئيسية. استرجعه لتتمكن من تعديله."))
        allergies = (p["allergies"] or "").strip()
        if allergies:
            col.addWidget(self._banner("allergyBanner", f"⚠ حساسية: {allergies}", "allergyText"))
        else:
            col.addWidget(self._banner("okBanner", "لم تُسجَّل أي حساسية لهذا المريض.", "okText"))

        col.addWidget(self._info_card("بيانات الاتصال والهوية", [
            ("رقم الموبايل", p["phone"]),
            ("هاتف إضافي", p["phone2"]),
            ("العنوان", p["address"]),
            ("الرقم القومي", p["national_id"]),
            ("تاريخ الميلاد", format_date(p["birth_date"])),
            ("فصيلة الدم", p["blood_type"]),
        ]))
        col.addWidget(self._info_card("البيانات الطبية", [
            ("الأمراض المزمنة", p["chronic_diseases"]),
            ("الأدوية الحالية", p["current_medications"]),
            ("ملاحظات", p["notes"]),
        ]))
        col.addWidget(self._info_card("سجل الملف", [
            ("تاريخ التسجيل", format_datetime(p["created_at"])),
            ("آخر تعديل", format_datetime(p["updated_at"])),
        ]))
        col.addStretch()
        self.scroll.setWidget(body)

        archived = bool(p["is_archived"])
        self.edit_btn.setEnabled(not archived)
        self.archive_btn.setText("استرجاع المريض" if archived else "أرشفة المريض")
        self.archive_btn.setObjectName("" if archived else "danger")
        self.archive_btn.style().unpolish(self.archive_btn)
        self.archive_btn.style().polish(self.archive_btn)

    # ---------- الأزرار ----------
    def _edit(self):
        dlg = PatientFormDialog(self.service, self.patient, self)
        if dlg.exec():
            self.changed = True
            self._load()

    def _toggle_archive(self):
        p = self.patient
        try:
            if p["is_archived"]:
                self.service.restore(p["id"])
            else:
                if not ask(
                    self, "تأكيد الأرشفة",
                    f"هل تريد أرشفة المريض «{p['full_name']}»؟\n\n"
                    "لن يظهر في القائمة الرئيسية، ولا يتم حذف أي بيانات، "
                    "ويمكنك استرجاعه في أي وقت.",
                    yes="نعم، أرشف", no="إلغاء",
                ):
                    return
                self.service.archive(p["id"])
        except AppError as exc:
            error_box(self, exc.message)
            return
        self.changed = True
        self._load()