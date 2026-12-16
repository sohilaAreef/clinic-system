STYLE = """
* { font-family: "Segoe UI", "Tahoma", "Arial"; }
QWidget { font-size: 11pt; color: #1F2937; }
QMainWindow, QDialog { background: #F3F6F8; }
QLabel { background: transparent; }

QLabel#appTitle { font-size: 15pt; font-weight: 700; color: white; }
QLabel#appSubtitle { color: #99F6E4; font-size: 10pt; }
QFrame#header { background: #0F766E; }

QLabel#pageTitle { font-size: 20pt; font-weight: 700; color: #0F172A; }
QLabel#muted { color: #6B7280; }
QLabel#patientName { font-size: 19pt; font-weight: 700; color: #0F172A; }
QLabel#fieldLabel { color: #475569; }
QLabel#infoKey { color: #64748B; }
QLabel#infoValue { color: #0F172A; }
QLabel#cardTitle { font-weight: 700; color: #0F766E; font-size: 12pt; }
QLabel#emptyState { color: #64748B; font-size: 13pt; }
QLabel#fieldError { color: #B91C1C; font-size: 9.5pt; }
QLabel#hint { color: #0F766E; font-size: 9.5pt; }
QLabel#formError { color: #B91C1C; font-weight: 600; }
QLabel#badge { background: #E5E7EB; color: #374151; border-radius: 10px; padding: 2px 10px; font-size: 10pt; }
QLabel#chip { background: #E0F2F1; color: #115E59; border-radius: 10px; padding: 2px 10px; font-size: 10pt; }

QFrame#card { background: white; border: 1px solid #DDE5EA; border-radius: 10px; }
QFrame#errorBanner { background: #FEF2F2; border: 1px solid #FCA5A5; border-radius: 8px; }
QFrame#allergyBanner { background: #FEE2E2; border: 1px solid #F87171; border-radius: 8px; }
QLabel#allergyText { color: #991B1B; font-weight: 700; font-size: 12pt; }
QFrame#okBanner { background: #F0FDF4; border: 1px solid #BBF7D0; border-radius: 8px; }
QLabel#okText { color: #166534; }
QFrame#archivedBanner { background: #F3F4F6; border: 1px solid #D1D5DB; border-radius: 8px; }

QLineEdit, QComboBox, QDateEdit, QPlainTextEdit {
  background: white; border: 1px solid #C9D3DA; border-radius: 6px; padding: 6px 8px;
  selection-background-color: #0F766E; selection-color: white;
}
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QPlainTextEdit:focus { border: 1px solid #0F766E; }
QLineEdit[invalid="true"], QComboBox[invalid="true"], QDateEdit[invalid="true"], QPlainTextEdit[invalid="true"] {
  border: 1px solid #B91C1C; background: #FFF7F7;
}
QComboBox QAbstractItemView { background: white; selection-background-color: #CCFBF1; selection-color: #0F172A; }

QPushButton { background: white; border: 1px solid #C9D3DA; border-radius: 6px; padding: 7px 16px; }
QPushButton:hover { background: #EEF3F6; }
QPushButton:disabled { color: #9CA3AF; background: #F3F4F6; border-color: #E5E7EB; }
QPushButton#primary { background: #0F766E; color: white; border: 1px solid #0F766E; font-weight: 600; }
QPushButton#primary:hover { background: #115E59; }
QPushButton#primary:disabled { background: #9CCFCA; border-color: #9CCFCA; color: white; }
QPushButton#danger { color: #B91C1C; border-color: #FCA5A5; }
QPushButton#danger:hover { background: #FEF2F2; }
QPushButton#danger:disabled { color: #9CA3AF; border-color: #E5E7EB; background: #F3F4F6; }
QToolButton { background: white; border: 1px solid #C9D3DA; border-radius: 6px; padding: 5px 9px; }
QToolButton:hover { background: #EEF3F6; }

QTableWidget {
  background: white; alternate-background-color: #F8FAFB; border: 1px solid #DDE5EA;
  border-radius: 8px; gridline-color: transparent;
  selection-background-color: #CCFBF1; selection-color: #0F172A;
}
QTableWidget::item { padding: 6px; }
QHeaderView::section {
  background: #EAF1F4; color: #334155; border: none; border-bottom: 1px solid #DDE5EA;
  padding: 9px 8px; font-weight: 700;
}
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; }
QScrollBar::handle:vertical { background: #CBD5E1; border-radius: 5px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QStatusBar { background: white; color: #475569; border-top: 1px solid #DDE5EA; }
QToolTip { background: #0F172A; color: white; border: none; padding: 4px 8px; }
QTableWidget::item:selected { background: #CCFBF1; color: #0F172A; }
"""