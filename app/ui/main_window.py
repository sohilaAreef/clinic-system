from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMainWindow, QVBoxLayout, QWidget

from app.services.patient_service import PatientService
from app.ui.patient_list_page import PatientListPage


class MainWindow(QMainWindow):
    def __init__(self, service=None):
        super().__init__()
        self.setWindowTitle("نظام إدارة العيادة")
        self.resize(1180, 740)
        self.setMinimumSize(900, 560)

        central = QWidget()
        lay = QVBoxLayout(central)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        header = QFrame()
        header.setObjectName("header")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 10, 24, 10)
        title = QLabel("نظام إدارة العيادة")
        title.setObjectName("appTitle")
        subtitle = QLabel("موديول المرضى")
        subtitle.setObjectName("appSubtitle")
        hl.addWidget(title)
        hl.addStretch()
        hl.addWidget(subtitle)
        lay.addWidget(header)

        self.patients_page = PatientListPage(service or PatientService())
        self.patients_page.status_message.connect(
            lambda msg: self.statusBar().showMessage(msg, 6000))
        lay.addWidget(self.patients_page, 1)
        self.setCentralWidget(central)
        self.statusBar().showMessage("جاهز")