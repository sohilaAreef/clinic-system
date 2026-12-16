from PySide6.QtCore import QDate, QRegularExpression, Qt
from PySide6.QtGui import QKeySequence, QRegularExpressionValidator, QShortcut
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QPlainTextEdit, QPushButton, QScrollArea, QToolButton,
    QVBoxLayout, QWidget,
)

from app.errors import AppError, PossibleDuplicate, ValidationFailed
from app.services.validation import BLOOD_TYPES, parse_national_id
from app.ui.widgets import Field, ask, error_box, make_card
from app.utils.formatting import file_number, format_date, gender_label

UNKNOWN_DATE = QDate(1900, 1, 1)


class PatientFormDialog(QDialog):
    """نافذة إضافة مريض جديد أو تعديل بيانات مريض موجود."""

    def __init__(self, service, patient=None, parent=None):
        super().__init__(parent)
        self.service = service
        self.patient = patient
        self.patient_id = patient["id"] if patient else None
        self.saved_id = None
        self.setWindowTitle("تعديل بيانات المريض" if patient else "مريض جديد")
        avail = self.screen().availableGeometry()
        self.resize(820, min(720, avail.height() - 90))
        self.setMinimumSize(640, 480)
        self._build()
        if patient:
            self._populate(patient)
        self._initial = self._collect()

    # ---------- بناء الشاشة ----------
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 16, 20, 16)
        root.setSpacing(12)

        title_text = "تعديل بيانات المريض" if self.patient else "إضافة مريض جديد"
        title = QLabel(title_text)
        title.setObjectName("pageTitle")
        root.addWidget(title)
        if self.patient:
            sub = QLabel(f"رقم الملف {file_number(self.patient_id)}")
            sub.setObjectName("muted")
            root.addWidget(sub)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        content = QWidget()
        col = QVBoxLayout(content)
        col.setContentsMargins(0, 0, 6, 0)
        col.setSpacing(12)
        col.addWidget(self._basic_card())
        col.addWidget(self._medical_card())
        col.addStretch()
        self.scroll.setWidget(content)
        root.addWidget(self.scroll, 1)

        self.form_error = QLabel("يرجى تصحيح الحقول المظللة بالأحمر.")
        self.form_error.setObjectName("formError")
        self.form_error.hide()
        root.addWidget(self.form_error)

        buttons = QHBoxLayout()
        self.save_btn = QPushButton("حفظ  (Ctrl+S)")
        self.save_btn.setObjectName("primary")
        self.save_btn.setDefault(True)
        self.save_btn.setMinimumWidth(150)
        self.save_btn.clicked.connect(lambda: self._save())
        cancel = QPushButton("إلغاء")
        cancel.setAutoDefault(False)
        cancel.clicked.connect(self.reject)
        buttons.addWidget(self.save_btn)
        buttons.addWidget(cancel)
        buttons.addStretch()
        root.addLayout(buttons)
        QShortcut(QKeySequence("Ctrl+S"), self, activated=lambda: self._save())

    def _line(self, placeholder="", max_len=None, ltr=False):
        edit = QLineEdit()
        edit.setPlaceholderText(placeholder)
        if max_len:
            edit.setMaxLength(max_len)
        if ltr:
            edit.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            edit.setAlignment(Qt.AlignmentFlag.AlignRight)
        return edit

    def _text(self, placeholder, height=72):
        edit = QPlainTextEdit()
        edit.setPlaceholderText(placeholder)
        edit.setFixedHeight(height)
        edit.setTabChangesFocus(True)
        return edit

    def _basic_card(self):
        card, lay = make_card("البيانات الأساسية")
        grid = QGridLayout()
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(10)

        self.name_edit = self._line("مثال: محمد أحمد علي", 150)
        self.phone_edit = self._line("01012345678", 20, ltr=True)
        self.phone2_edit = self._line("موبايل أو تليفون أرضي (اختياري)", 20, ltr=True)
        self.nid_edit = self._line("14 رقمًا (اختياري)", 14, ltr=True)
        self.nid_edit.setValidator(QRegularExpressionValidator(QRegularExpression("[0-9٠-٩]*")))
        self.nid_edit.textChanged.connect(self._on_nid_changed)
        self.gender_combo = QComboBox()
        self.gender_combo.addItem("اختر النوع...", None)
        self.gender_combo.addItem("ذكر", "male")
        self.gender_combo.addItem("أنثى", "female")

        self.birth_edit = QDateEdit()
        self.birth_edit.setDisplayFormat("dd/MM/yyyy")
        self.birth_edit.setCalendarPopup(True)
        self.birth_edit.setMinimumDate(UNKNOWN_DATE)
        self.birth_edit.setMaximumDate(QDate.currentDate())
        self.birth_edit.setSpecialValueText("غير محدد")
        self.birth_edit.setDate(UNKNOWN_DATE)
        clear_btn = QToolButton()
        clear_btn.setText("✕")
        clear_btn.setToolTip("مسح تاريخ الميلاد")
        clear_btn.clicked.connect(lambda: self.birth_edit.setDate(UNKNOWN_DATE))
        birth_box = QWidget()
        bl = QHBoxLayout(birth_box)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.addWidget(self.birth_edit, 1)
        bl.addWidget(clear_btn)

        self.address_edit = self._line("المنطقة / الشارع", 255)

        self.fields = {
            "full_name": Field("الاسم بالكامل", self.name_edit, True),
            "phone": Field("رقم الموبايل", self.phone_edit, True),
            "phone2": Field("هاتف إضافي", self.phone2_edit),
            "national_id": Field("الرقم القومي", self.nid_edit),
            "gender": Field("النوع", self.gender_combo, True),
            "birth_date": Field("تاريخ الميلاد", birth_box, target=self.birth_edit),
            "address": Field("العنوان", self.address_edit),
        }
        self.nid_hint = QLabel()
        self.nid_hint.setObjectName("hint")
        self.nid_hint.hide()
        self.fields["national_id"].layout().addWidget(self.nid_hint)

        grid.addWidget(self.fields["full_name"], 0, 0, 1, 2, alignment=Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.fields["phone"], 1, 0, alignment=Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.fields["phone2"], 1, 1, alignment=Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.fields["national_id"], 2, 0, alignment=Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.fields["gender"], 2, 1, alignment=Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.fields["birth_date"], 3, 0, alignment=Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.fields["address"], 3, 1, alignment=Qt.AlignmentFlag.AlignTop)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        lay.addLayout(grid)
        return card

    def _medical_card(self):
        card, lay = make_card("البيانات الطبية")
        self.blood_combo = QComboBox()
        self.blood_combo.addItem("غير معروفة", None)
        for b in BLOOD_TYPES:
            self.blood_combo.addItem("\u200e" + b + "\u200e", b)
        self.allergies_edit = self._text("مثال: البنسلين، الأسبرين — ستظهر كتحذير أحمر في ملف المريض")
        self.chronic_edit = self._text("مثال: سكر، ضغط")
        self.meds_edit = self._text("الأدوية التي يتناولها المريض حاليًا")
        self.notes_edit = self._text("أي ملاحظات أخرى", 80)

        self.fields.update({
            "blood_type": Field("فصيلة الدم", self.blood_combo),
            "allergies": Field("الحساسية", self.allergies_edit),
            "chronic_diseases": Field("الأمراض المزمنة", self.chronic_edit),
            "current_medications": Field("الأدوية الحالية", self.meds_edit),
            "notes": Field("ملاحظات", self.notes_edit),
        })
        top = QHBoxLayout()
        top.addWidget(self.fields["blood_type"], 1)
        top.addStretch(1)
        lay.addLayout(top)
        for key in ("allergies", "chronic_diseases", "current_medications", "notes"):
            lay.addWidget(self.fields[key])
        return card

    # ---------- القراءة والكتابة ----------
    def _populate(self, p):
        self.name_edit.setText(p["full_name"] or "")
        self.phone_edit.setText(p["phone"] or "")
        self.phone2_edit.setText(p["phone2"] or "")
        self.nid_edit.setText(p["national_id"] or "")
        self.gender_combo.setCurrentIndex(max(0, self.gender_combo.findData(p["gender"])))
        if p["birth_date"]:
            d = p["birth_date"]
            self.birth_edit.setDate(QDate(d.year, d.month, d.day))
        self.address_edit.setText(p["address"] or "")
        self.blood_combo.setCurrentIndex(max(0, self.blood_combo.findData(p["blood_type"])))
        self.allergies_edit.setPlainText(p["allergies"] or "")
        self.chronic_edit.setPlainText(p["chronic_diseases"] or "")
        self.meds_edit.setPlainText(p["current_medications"] or "")
        self.notes_edit.setPlainText(p["notes"] or "")

    def _collect(self):
        qdate = self.birth_edit.date()
        return {
            "full_name": self.name_edit.text(),
            "phone": self.phone_edit.text(),
            "phone2": self.phone2_edit.text(),
            "national_id": self.nid_edit.text(),
            "gender": self.gender_combo.currentData(),
            "birth_date": None if qdate == UNKNOWN_DATE else qdate.toPython(),
            "address": self.address_edit.text(),
            "blood_type": self.blood_combo.currentData(),
            "allergies": self.allergies_edit.toPlainText(),
            "chronic_diseases": self.chronic_edit.toPlainText(),
            "current_medications": self.meds_edit.toPlainText(),
            "notes": self.notes_edit.toPlainText(),
        }

    def _on_nid_changed(self, text):
        info = parse_national_id(text)
        if not info:
            self.nid_hint.hide()
            return
        self.gender_combo.setCurrentIndex(self.gender_combo.findData(info["gender"]))
        d = info["birth_date"]
        self.birth_edit.setDate(QDate(d.year, d.month, d.day))
        self.nid_hint.setText(
            f"✓ تم استخراج النوع ({gender_label(info['gender'])}) وتاريخ الميلاد "
            f"({format_date(d)}) من الرقم القومي."
        )
        self.nid_hint.show()

    # ---------- الحفظ ----------
    def _clear_errors(self):
        for field in self.fields.values():
            field.set_error(None)
        self.form_error.hide()

    def _show_errors(self, errors):
        for key, message in errors.items():
            if key in self.fields:
                self.fields[key].set_error(message)
        self.form_error.show()
        order = list(self.fields)
        first = next((k for k in order if k in errors), None)
        if first:
            self.scroll.ensureWidgetVisible(self.fields[first])
            self.fields[first].target.setFocus()

    def _confirm_duplicates(self, matches):
        lines = [
            f"• {m['full_name']} — ملف {file_number(m['id'])}"
            + (" (مؤرشف)" if m["is_archived"] else "")
            for m in matches
        ]
        return ask(
            self,
            "رقم الموبايل مسجل من قبل",
            "رقم الموبايل ده مسجل بالفعل للمرضى التاليين:\n\n" + "\n".join(lines) +
            "\n\nلو ده فرد من نفس الأسرة تقدر تكمل الحفظ. هل تريد الحفظ؟",
            yes="نعم، احفظ",
            no="رجوع",
        )

    def _save(self, ignore_duplicates=False):
        if not self.save_btn.isEnabled():
            return
        self._clear_errors()
        self.save_btn.setEnabled(False)
        try:
            pid = self.service.save(
                self._collect(), self.patient_id, ignore_phone_duplicates=ignore_duplicates
            )
        except ValidationFailed as exc:
            self._show_errors(exc.errors)
        except PossibleDuplicate as exc:
            self.save_btn.setEnabled(True)
            if self._confirm_duplicates(exc.matches):
                self._save(ignore_duplicates=True)
        except AppError as exc:
            error_box(self, exc.message)
        else:
            self.saved_id = pid
            self.accept()
        finally:
            self.save_btn.setEnabled(True)

    def reject(self):
        if self._collect() != self._initial and not ask(
            self, "تجاهل التغييرات؟",
            "لديك تغييرات لم يتم حفظها. هل تريد إغلاق النافذة وتجاهلها؟",
            yes="تجاهل", no="متابعة التعديل",
        ):
            return
        super().reject()