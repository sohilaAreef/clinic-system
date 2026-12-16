from PySide6.QtWidgets import QFrame, QLabel, QMessageBox, QVBoxLayout, QWidget


def repolish(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def make_card(title):
    card = QFrame()
    card.setObjectName("card")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 14, 18, 16)
    layout.setSpacing(10)
    label = QLabel(title)
    label.setObjectName("cardTitle")
    layout.addWidget(label)
    return card, layout


class Field(QWidget):
    """عنوان + خانة إدخال + مكان لرسالة الخطأ تحتها."""

    def __init__(self, label, widget, required=False, target=None):
        super().__init__()
        self.widget = widget
        self.target = target or widget  # الخانة اللي هتتلون بالأحمر عند الخطأ
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self.label = QLabel(label + (" *" if required else ""))
        self.label.setObjectName("fieldLabel")
        self.error = QLabel()
        self.error.setObjectName("fieldError")
        self.error.setWordWrap(True)
        self.error.hide()
        layout.addWidget(self.label)
        layout.addWidget(widget)
        layout.addWidget(self.error)

    def set_error(self, message):
        self.error.setText(message or "")
        self.error.setVisible(bool(message))
        self.target.setProperty("invalid", bool(message))
        repolish(self.target)


def ask(parent, title, text, yes="نعم", no="إلغاء"):
    """سؤال تأكيد بأزرار عربي. الافتراضي (Enter) هو الإلغاء عشان نتجنب الضغط بالغلط."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle(title)
    box.setText(text)
    yes_btn = box.addButton(yes, QMessageBox.ButtonRole.AcceptRole)
    no_btn = box.addButton(no, QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(no_btn)
    box.setEscapeButton(no_btn)
    box.exec()
    return box.clickedButton() is yes_btn


def error_box(parent, text, title="تنبيه"):
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setWindowTitle(title)
    box.setText(text)
    box.addButton("حسنًا", QMessageBox.ButtonRole.AcceptRole)
    box.exec()