import logging

from PySide6.QtCore import QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QFrame, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QPushButton, QStackedWidget, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)

from app import config
from app.errors import AppError
from app.ui.patient_form import PatientFormDialog
from app.ui.patient_profile import PatientProfileDialog
from app.ui.widgets import ask, error_box
from app.utils.formatting import age_text, file_number, format_date, gender_label

log = logging.getLogger(__name__)

HEADERS = ["رقم الملف", "الاسم", "الموبايل", "السن", "النوع", "تنبيه", "تاريخ التسجيل"]
STATUS_OPTIONS = [("النشطون", "active"), ("المؤرشفون", "archived"), ("الكل", "all")]


class PatientListPage(QWidget):
    status_message = Signal(str)

    def __init__(self, service, parent=None):
        super().__init__(parent)
        self.service = service
        self.page = 1
        self.status = "active"
        self._build()
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(300)  # ننتظر لحد ما الموظف يخلص كتابة قبل ما نبحث
        self._timer.timeout.connect(self._search_changed)
        self.search_edit.textChanged.connect(lambda _: self._timer.start())
        self.refresh()

    # ---------- بناء الشاشة ----------
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(22, 16, 22, 12)
        root.setSpacing(12)

        head = QHBoxLayout()
        title = QLabel("المرضى")
        title.setObjectName("pageTitle")
        self.stats_label = QLabel()
        self.stats_label.setObjectName("muted")
        head.addWidget(title)
        head.addStretch()
        head.addWidget(self.stats_label)
        root.addLayout(head)

        self.error_banner = QFrame()
        self.error_banner.setObjectName("errorBanner")
        eb = QHBoxLayout(self.error_banner)
        self.error_label = QLabel()
        self.error_label.setWordWrap(True)
        retry = QPushButton("إعادة المحاولة")
        retry.clicked.connect(self.refresh)
        eb.addWidget(self.error_label, 1)
        eb.addWidget(retry)
        self.error_banner.hide()
        root.addWidget(self.error_banner)

        bar = QHBoxLayout()
        bar.setSpacing(8)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText(
            "🔍  ابحث بالاسم أو رقم الموبايل أو رقم الملف أو الرقم القومي   (Ctrl+F)")
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setMinimumHeight(38)
        self.search_edit.returnPressed.connect(self._search_changed)
        self.status_combo = QComboBox()
        for label, value in STATUS_OPTIONS:
            self.status_combo.addItem(label, value)
        self.status_combo.setMinimumHeight(38)
        self.status_combo.currentIndexChanged.connect(self._status_changed)
        self.add_btn = QPushButton("＋  مريض جديد  (Ctrl+N)")
        self.add_btn.setObjectName("primary")
        self.add_btn.setMinimumHeight(38)
        self.add_btn.clicked.connect(self.add_patient)
        bar.addWidget(self.search_edit, 1)
        bar.addWidget(self.status_combo)
        bar.addWidget(self.add_btn)
        root.addLayout(bar)

        self.table = QTableWidget(0, len(HEADERS))
        self.table.setHorizontalHeaderLabels(HEADERS)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(40)
        self.table.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setHighlightSections(False)
        self.table.itemSelectionChanged.connect(self._update_buttons)
        self.table.itemDoubleClicked.connect(lambda _: self.view_patient())

        self.empty_label = QLabel()
        self.empty_label.setObjectName("emptyState")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.stack = QStackedWidget()
        self.stack.addWidget(self.table)
        self.stack.addWidget(self.empty_label)
        root.addWidget(self.stack, 1)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.view_btn = QPushButton("عرض الملف")
        self.edit_btn = QPushButton("تعديل")
        self.archive_btn = QPushButton("أرشفة")
        self.view_btn.clicked.connect(self.view_patient)
        self.edit_btn.clicked.connect(self.edit_patient)
        self.archive_btn.clicked.connect(self.toggle_archive)
        actions.addWidget(self.view_btn)
        actions.addWidget(self.edit_btn)
        actions.addWidget(self.archive_btn)
        actions.addStretch()
        self.prev_btn = QPushButton("→  السابق")
        self.next_btn = QPushButton("التالي  ←")
        self.page_label = QLabel()
        self.page_label.setObjectName("muted")
        self.prev_btn.clicked.connect(lambda: self._go(self.page - 1))
        self.next_btn.clicked.connect(lambda: self._go(self.page + 1))
        actions.addWidget(self.prev_btn)
        actions.addWidget(self.page_label)
        actions.addWidget(self.next_btn)
        root.addLayout(actions)

        QShortcut(QKeySequence("Ctrl+N"), self, activated=self.add_patient)
        QShortcut(QKeySequence("Ctrl+F"), self, activated=self._focus_search)
        QShortcut(QKeySequence("F5"), self, activated=self.refresh)
        self._update_buttons()

    # ---------- التحميل ----------
    def refresh(self, select_id=None):
        try:
            result = self.service.search(
                self.search_edit.text(), self.status, self.page, config.PAGE_SIZE)
            stats = self.service.stats()
        except AppError as exc:
            log.warning("refresh failed: %s", exc.message)
            self.error_label.setText(exc.message)
            self.error_banner.show()
            self.table.setRowCount(0)
            self.empty_label.setText("لا يمكن عرض البيانات حاليًا.")
            self.stack.setCurrentWidget(self.empty_label)
            self._update_buttons()
            return
        self.error_banner.hide()
        self.page = result.page
        self._fill(result.rows, select_id)
        self.stats_label.setText(f"نشط: {stats['active']}    •    مؤرشف: {stats['archived']}")
        self.page_label.setText(f"صفحة {result.page} من {result.pages}   •   {result.total} مريض")
        self.prev_btn.setEnabled(result.page > 1)
        self.next_btn.setEnabled(result.page < result.pages)
        if result.total == 0:
            self.empty_label.setText(self._empty_text(stats))
            self.stack.setCurrentWidget(self.empty_label)
        else:
            self.stack.setCurrentWidget(self.table)
        self._update_buttons()

    def _empty_text(self, stats):
        q = self.search_edit.text().strip()
        if q:
            return f"لا توجد نتائج مطابقة لـ «{q}»\nجرّب جزءًا آخر من الاسم أو رقم الموبايل."
        if self.status == "archived":
            return "لا يوجد مرضى مؤرشفون."
        if stats["active"] == 0 and stats["archived"] == 0:
            return "لا يوجد مرضى مسجلون بعد.\nاضغط «مريض جديد» لإضافة أول مريض."
        return "لا يوجد مرضى."

    def _fill(self, rows, select_id=None):
        self.table.setUpdatesEnabled(False)
        self.table.setRowCount(len(rows))
        center = Qt.AlignmentFlag.AlignCenter
        select_row = None
        for r, p in enumerate(rows):
            archived = bool(p["is_archived"])
            has_allergy = bool((p["allergies"] or "").strip())
            values = [
                file_number(p["id"]), p["full_name"], p["phone"], age_text(p["birth_date"]),
                gender_label(p["gender"]), "⚠ حساسية" if has_allergy else "",
                format_date(p["created_at"]),
            ]
            for c, text in enumerate(values):
                item = QTableWidgetItem(text)
                if c != 1:
                    item.setTextAlignment(center)
                if archived:
                    item.setForeground(QColor("#9CA3AF"))
                elif c == 5 and has_allergy:
                    item.setForeground(QColor("#B91C1C"))
                    font = QFont(item.font())
                    font.setBold(True)
                    item.setFont(font)
                if c == 0:
                    item.setData(Qt.ItemDataRole.UserRole, (p["id"], archived))
                self.table.setItem(r, c, item)
            if select_id == p["id"]:
                select_row = r
        self.table.setUpdatesEnabled(True)
        if select_row is not None:
            self.table.setCurrentCell(select_row, 0)  # (selectRow فيه عيب مع RTL)
        elif rows:
            self.table.clearSelection()

    # ---------- الاختيار والأزرار ----------
    def _selected_row(self):
        rows = self.table.selectionModel().selectedRows()
        return rows[0].row() if rows else None

    def _selected(self):
        row = self._selected_row()
        if row is None:
            return None
        return self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)  # (id, archived)

    def _update_buttons(self):
        sel = self._selected()
        self.view_btn.setEnabled(bool(sel))
        self.edit_btn.setEnabled(bool(sel) and not sel[1])
        self.archive_btn.setEnabled(bool(sel))
        archived = bool(sel and sel[1])
        self.archive_btn.setText("استرجاع" if archived else "أرشفة")
        self.archive_btn.setObjectName("" if archived else "danger")
        self.archive_btn.style().unpolish(self.archive_btn)
        self.archive_btn.style().polish(self.archive_btn)

    def _focus_search(self):
        self.search_edit.setFocus()
        self.search_edit.selectAll()

    def _search_changed(self):
        self._timer.stop()
        self.page = 1
        self.refresh()

    def _status_changed(self):
        self.status = self.status_combo.currentData()
        self.page = 1
        self.refresh()

    def _go(self, page):
        self.page = page
        self.refresh()

    # ---------- العمليات ----------
    def add_patient(self):
        dlg = PatientFormDialog(self.service, parent=self)
        if dlg.exec():
            # نرجع لأول صفحة بدون بحث عشان المريض الجديد يظهر ويتحدد
            with QSignalBlocker(self.search_edit):
                self.search_edit.clear()
            with QSignalBlocker(self.status_combo):
                self.status_combo.setCurrentIndex(0)
            self.status, self.page = "active", 1
            self.refresh(select_id=dlg.saved_id)
            self.status_message.emit("تمت إضافة المريض بنجاح.")

    def view_patient(self):
        sel = self._selected()
        if not sel:
            return
        dlg = PatientProfileDialog(self.service, sel[0], self)
        if dlg.failed:
            self.refresh()
            return
        dlg.exec()
        if dlg.changed:
            self.refresh(select_id=sel[0])
            self.status_message.emit("تم تحديث بيانات المريض.")

    def edit_patient(self):
        sel = self._selected()
        if not sel or sel[1]:
            return
        try:
            patient = self.service.get(sel[0])
        except AppError as exc:
            error_box(self, exc.message)
            self.refresh()
            return
        dlg = PatientFormDialog(self.service, patient, self)
        if dlg.exec():
            self.refresh(select_id=sel[0])
            self.status_message.emit("تم حفظ التعديلات.")

    def toggle_archive(self):
        sel = self._selected()
        if not sel:
            return
        pid, archived = sel
        name = self.table.item(self._selected_row(), 1).text()
        try:
            if archived:
                self.service.restore(pid)
                self.status_message.emit(f"تم استرجاع المريض «{name}».")
            else:
                if not ask(
                    self, "تأكيد الأرشفة",
                    f"هل تريد أرشفة المريض «{name}»؟\n\n"
                    "لن يظهر في القائمة الرئيسية، ولا يتم حذف أي بيانات، "
                    "ويمكنك استرجاعه في أي وقت من فلتر «المؤرشفون».",
                    yes="نعم، أرشف", no="إلغاء",
                ):
                    return
                self.service.archive(pid)
                self.status_message.emit(f"تمت أرشفة المريض «{name}».")
        except AppError as exc:
            error_box(self, exc.message)
        self.refresh()