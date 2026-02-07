"""
환자용 설문 시스템 - Windows Desktop App
Patient Survey System - Puebla Acupuncture Clinic

Requirements:
- Python 3.10+
- PyQt6
- Supabase
- SpeechRecognition
"""

import sys
import os

# QtWebEngine GPU 경고 억제 (IDCompositionDevice4)
os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--disable-gpu"

# Add the app directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from ui.main_window import MainWindow


def main():
    # High DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Sistema de Prescripcion MTC")
    app.setOrganizationName("Clínica Acupuntura Puebla")

    # Apply dark theme stylesheet
    app.setStyleSheet(get_dark_theme())

    window = MainWindow()
    window.showMaximized()

    sys.exit(app.exec())


def get_dark_theme():
    return """
    QMainWindow, QWidget {
        background-color: #1a1a2e;
        color: #eeeeee;
        font-family: 'Segoe UI', 'Arial', sans-serif;
        font-size: 13px;
    }

    QLabel {
        color: #eeeeee;
    }

    QLineEdit, QTextEdit, QPlainTextEdit {
        background-color: #0f0f23;
        border: 1px solid #0f3460;
        border-radius: 6px;
        padding: 10px;
        color: #ffffff;
        font-size: 14px;
    }

    QLineEdit:focus, QTextEdit:focus {
        border: 2px solid #00d9ff;
    }

    QComboBox {
        background-color: #0f0f23;
        border: 1px solid #0f3460;
        border-radius: 6px;
        padding: 10px;
        color: #ffffff;
        font-size: 14px;
    }

    QComboBox:hover {
        border: 1px solid #00d9ff;
    }

    QComboBox::drop-down {
        border: none;
        width: 30px;
    }

    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 8px solid #00d9ff;
        margin-right: 10px;
    }

    QComboBox QAbstractItemView {
        background-color: #0f0f23;
        border: 1px solid #0f3460;
        color: #ffffff;
        selection-background-color: #0f3460;
    }

    QDateEdit {
        background-color: #0f0f23;
        border: 1px solid #0f3460;
        border-radius: 6px;
        padding: 10px;
        color: #ffffff;
    }

    QDateEdit::drop-down {
        border: none;
        width: 30px;
    }

    QCalendarWidget {
        background-color: #0f0f23;
    }

    QCalendarWidget QToolButton {
        color: #ffffff;
        background-color: #0f3460;
        border-radius: 4px;
        padding: 5px;
    }

    QCalendarWidget QMenu {
        background-color: #0f0f23;
        color: #ffffff;
    }

    QCalendarWidget QSpinBox {
        background-color: #0f0f23;
        color: #ffffff;
        border: 1px solid #0f3460;
    }

    QCalendarWidget QWidget#qt_calendar_navigationbar {
        background-color: #0f3460;
    }

    QCalendarWidget QAbstractItemView:enabled {
        color: #ffffff;
        background-color: #0f0f23;
        selection-background-color: #00d9ff;
        selection-color: #000000;
    }

    QPushButton {
        background-color: #0f3460;
        border: none;
        border-radius: 6px;
        padding: 10px 20px;
        color: #ffffff;
        font-weight: bold;
    }

    QPushButton:hover {
        background-color: #1a5090;
    }

    QPushButton:pressed {
        background-color: #0a2540;
    }

    QPushButton:disabled {
        background-color: #333;
        color: #666;
    }

    QPushButton#primaryBtn {
        background-color: #00d9ff;
        color: #000000;
        font-weight: bold;
        font-size: 14px;
    }

    QPushButton#primaryBtn:hover {
        background-color: #00b8d4;
    }

    QPushButton#primaryBtn:disabled {
        background-color: #555;
        color: #888;
    }

    QPushButton#recordBtn {
        background-color: #e91e63;
        color: #ffffff;
        font-weight: bold;
    }

    QPushButton#recordBtn:hover {
        background-color: #c2185b;
    }

    QSlider::groove:horizontal {
        border: 1px solid #0f3460;
        height: 10px;
        background: #0f0f23;
        border-radius: 5px;
    }

    QSlider::handle:horizontal {
        background: #00d9ff;
        border: none;
        width: 24px;
        height: 24px;
        margin: -8px 0;
        border-radius: 12px;
    }

    QSlider::handle:horizontal:hover {
        background: #00b8d4;
    }

    QSlider::sub-page:horizontal {
        background: #0f3460;
        border-radius: 5px;
    }

    QProgressBar {
        background-color: #0f0f23;
        border: 1px solid #0f3460;
        border-radius: 4px;
        height: 10px;
        text-align: center;
    }

    QProgressBar::chunk {
        background-color: #00d9ff;
        border-radius: 3px;
    }

    QScrollArea {
        border: none;
    }

    QScrollBar:vertical {
        background-color: #0f0f23;
        width: 10px;
        border-radius: 5px;
    }

    QScrollBar::handle:vertical {
        background-color: #0f3460;
        border-radius: 5px;
        min-height: 30px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: #1a5090;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0;
    }

    QFrame#surveyPanel {
        background-color: #16213e;
        border: 1px solid #0f3460;
        border-radius: 10px;
    }

    QMessageBox {
        background-color: #1a1a2e;
    }

    QMessageBox QLabel {
        color: #ffffff;
    }

    QMessageBox QPushButton {
        min-width: 80px;
    }

    QDialog {
        background-color: #1a1a2e;
    }

    QSplitter::handle {
        background-color: #0f3460;
        width: 3px;
    }

    QSplitter::handle:hover {
        background-color: #00d9ff;
    }
    """


if __name__ == "__main__":
    main()
