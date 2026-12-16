import logging
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QMessageBox

from app.logger import setup_logging
from app.ui.main_window import MainWindow
from app.ui.styles import STYLE

log = logging.getLogger(__name__)


def _excepthook(exc_type, exc, tb):
    """أي خطأ غير متوقع: نسجله في اللوج ونعرض رسالة بدل ما البرنامج يقفل فجأة."""
    log.critical("Unhandled exception", exc_info=(exc_type, exc, tb))
    try:
        QMessageBox.critical(
            None, "خطأ غير متوقع",
            "حدث خطأ غير متوقع. تم تسجيل التفاصيل في ملف logs/app.log\n"
            "يمكنك المتابعة، وإن تكرر الخطأ أبلغ المطوّر.")
    except Exception:
        pass


def main():
    setup_logging()
    sys.excepthook = _excepthook
    app = QApplication(sys.argv)
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    app.setFont(QFont("Segoe UI", 11))
    app.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()