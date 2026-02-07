"""
의사 메시지 표시 위젯
Doctor Message Display Widget (receives from doctor_app_win)
"""

import os
import json
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

from typing import Optional, Dict, Any


class DoctorMessageWidget(QWidget):
    """Widget to display doctor's messages in Spanish"""

    # Shared message file path
    MESSAGE_FILE = "doctor_message.json"

    def __init__(self):
        super().__init__()
        self.last_message_id = 0
        self.init_ui()
        self.start_polling()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        # Header
        header = QFrame()
        header.setFixedHeight(30)
        header.setStyleSheet("background-color: #0f3460; border-radius: 4px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)

        title = QLabel("👨‍⚕️ Mensaje del Doctor")
        title.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 11px;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #666; font-size: 10px;")
        self.status_dot.setToolTip("Esperando mensaje...")
        header_layout.addWidget(self.status_dot)

        layout.addWidget(header)

        # Message display area
        self.message_frame = QFrame()
        self.message_frame.setStyleSheet("""
            QFrame {
                background-color: #1a2a1a;
                border: 1px solid #4CAF50;
                border-radius: 6px;
            }
        """)
        message_layout = QVBoxLayout(self.message_frame)
        message_layout.setContentsMargins(12, 10, 12, 10)
        message_layout.setSpacing(8)

        # Spanish message (large, main)
        self.spanish_label = QLabel("Esperando instrucciones del doctor...")
        self.spanish_label.setWordWrap(True)
        self.spanish_label.setStyleSheet("""
            color: #fff;
            font-size: 14px;
            line-height: 1.4;
        """)
        self.spanish_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        message_layout.addWidget(self.spanish_label)

        # Original Korean (small, reference)
        self.korean_label = QLabel("")
        self.korean_label.setWordWrap(True)
        self.korean_label.setStyleSheet("""
            color: #666;
            font-size: 10px;
            font-style: italic;
        """)
        self.korean_label.setVisible(False)
        message_layout.addWidget(self.korean_label)

        layout.addWidget(self.message_frame, 1)

    def start_polling(self):
        """Start polling for new messages"""
        self.poll_timer = QTimer()
        self.poll_timer.timeout.connect(self.check_for_messages)
        self.poll_timer.start(500)  # Check every 500ms

    def get_message_file_path(self) -> str:
        """Get the shared message file path"""
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        return os.path.join(base_path, self.MESSAGE_FILE)

    def check_for_messages(self):
        """Check for new messages from doctor_app_win"""
        try:
            file_path = self.get_message_file_path()
            if not os.path.exists(file_path):
                return

            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            message_id = data.get('id', 0)
            if message_id > self.last_message_id:
                self.last_message_id = message_id
                self.display_message(data)

        except Exception as e:
            pass  # Silently ignore errors

    def display_message(self, data: Dict[str, Any]):
        """Display the doctor's message"""
        spanish = data.get('spanish', '')
        korean = data.get('korean', '')

        if spanish:
            self.spanish_label.setText(spanish)
            self.status_dot.setStyleSheet("color: #4CAF50; font-size: 10px;")
            self.status_dot.setToolTip("Mensaje recibido")

            # Flash effect
            self.message_frame.setStyleSheet("""
                QFrame {
                    background-color: #2a3a2a;
                    border: 2px solid #4CAF50;
                    border-radius: 6px;
                }
            """)
            QTimer.singleShot(300, self._reset_style)

        if korean:
            self.korean_label.setText(f"(원문: {korean})")
            self.korean_label.setVisible(True)

    def _reset_style(self):
        """Reset message frame style after flash"""
        self.message_frame.setStyleSheet("""
            QFrame {
                background-color: #1a2a1a;
                border: 1px solid #4CAF50;
                border-radius: 6px;
            }
        """)

    def set_message(self, spanish: str, korean: str = ""):
        """Manually set a message (for testing)"""
        self.spanish_label.setText(spanish)
        if korean:
            self.korean_label.setText(f"(원문: {korean})")
            self.korean_label.setVisible(True)
        self.status_dot.setStyleSheet("color: #4CAF50; font-size: 10px;")
