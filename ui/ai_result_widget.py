"""
AI 분석 결과 표시 위젯 (MTC 진단 포함)
AI Analysis Result Display Widget with MTC Diagnosis
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QGroupBox, QGridLayout, QSplitter
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from typing import Dict, Any, List

from ui.doctor_message_widget import DoctorMessageWidget


class AIResultWidget(QWidget):
    """Widget for displaying AI analysis results with MTC diagnosis"""

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        # Header
        header = QLabel("🤖 Análisis de IA")
        header.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        header.setStyleSheet("color: #00d9ff;")
        layout.addWidget(header)

        # Status label
        self.status_label = QLabel("Seleccione un paciente")
        self.status_label.setStyleSheet("color: #888; font-style: italic; font-size: 11px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")

        content = QWidget()
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(10)

        # ===== MTC DIAGNOSIS SECTION (TOP) =====
        self.mtc_frame = QFrame()
        self.mtc_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(126, 200, 227, 0.1);
                border: 1px solid rgba(126, 200, 227, 0.4);
                border-radius: 8px;
            }
        """)
        mtc_layout = QVBoxLayout(self.mtc_frame)
        mtc_layout.setContentsMargins(12, 10, 12, 10)
        mtc_layout.setSpacing(8)

        mtc_title = QLabel("🔬 Diagnóstico de MTC")
        mtc_title.setStyleSheet("color: #7EC8E3; font-weight: bold; font-size: 12px;")
        mtc_layout.addWidget(mtc_title)

        # MTC Grid
        mtc_grid = QGridLayout()
        mtc_grid.setSpacing(6)

        self.lbl_diag = self._mtc_row(mtc_grid, 0, "Diagnóstico")
        self.lbl_pattern = self._mtc_row(mtc_grid, 1, "Patrón")
        self.lbl_principle = self._mtc_row(mtc_grid, 2, "Tratamiento")

        mtc_layout.addLayout(mtc_grid)

        # Points row
        points_layout = QVBoxLayout()
        points_label = QLabel("Puntos:")
        points_label.setStyleSheet("color: #888; font-size: 10px;")
        points_layout.addWidget(points_label)

        self.points_container = QHBoxLayout()
        self.points_container.setSpacing(6)
        points_layout.addLayout(self.points_container)

        mtc_layout.addLayout(points_layout)

        self.mtc_frame.setVisible(False)
        self.content_layout.addWidget(self.mtc_frame)

        # ===== URGENCY INDICATOR =====
        self.urgency_frame = QFrame()
        self.urgency_frame.setFixedHeight(40)
        self.urgency_frame.setStyleSheet("background-color: #0f3460; border-radius: 6px;")
        urgency_layout = QHBoxLayout(self.urgency_frame)
        urgency_layout.setContentsMargins(10, 5, 10, 5)

        self.urgency_icon = QLabel("⚪")
        self.urgency_icon.setFont(QFont("Segoe UI", 18))
        urgency_layout.addWidget(self.urgency_icon)

        self.urgency_text = QLabel("Nivel: —")
        self.urgency_text.setStyleSheet("color: #fff; font-weight: bold; font-size: 12px;")
        urgency_layout.addWidget(self.urgency_text, 1)

        self.urgency_frame.setVisible(False)
        self.content_layout.addWidget(self.urgency_frame)

        # ===== SUMMARY =====
        self.summary_frame = self._create_section("📋 Resumen")
        self.summary_text = QLabel("")
        self.summary_text.setWordWrap(True)
        self.summary_text.setStyleSheet("color: #fff; font-size: 11px;")
        self.summary_frame.layout().addWidget(self.summary_text)
        self.summary_frame.setVisible(False)
        self.content_layout.addWidget(self.summary_frame)

        # ===== PRECAUTIONS =====
        self.precautions_frame = self._create_section("⚠️ Precauciones")
        self.precautions_layout = QVBoxLayout()
        self.precautions_layout.setSpacing(4)
        self.precautions_frame.layout().addLayout(self.precautions_layout)
        self.precautions_frame.setVisible(False)
        self.content_layout.addWidget(self.precautions_frame)

        # ===== TREATMENT =====
        self.treatment_frame = self._create_section("💉 Tratamiento")
        self.treatment_text = QLabel("")
        self.treatment_text.setWordWrap(True)
        self.treatment_text.setStyleSheet("color: #fff; font-size: 11px;")
        self.treatment_frame.layout().addWidget(self.treatment_text)
        self.treatment_frame.setVisible(False)
        self.content_layout.addWidget(self.treatment_frame)

        self.content_layout.addStretch()

        scroll.setWidget(content)

        # Use splitter to divide AI results and doctor message
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(scroll)

        # Doctor message widget at bottom
        self.doctor_message = DoctorMessageWidget()
        splitter.addWidget(self.doctor_message)

        # Set sizes: 70% AI results, 30% doctor message
        splitter.setSizes([350, 150])

        layout.addWidget(splitter, 1)

    def _mtc_row(self, grid: QGridLayout, row: int, label: str) -> QLabel:
        """Create MTC info row"""
        lbl = QLabel(label + ":")
        lbl.setStyleSheet("color: #888; font-size: 10px;")
        lbl.setFixedWidth(70)
        grid.addWidget(lbl, row, 0)

        value = QLabel("—")
        value.setStyleSheet("color: #fff; font-size: 11px;")
        value.setWordWrap(True)
        grid.addWidget(value, row, 1)

        return value

    def _create_section(self, title: str) -> QFrame:
        """Create a section frame"""
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #0f0f23;
                border: 1px solid #0f3460;
                border-radius: 6px;
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #00d9ff; font-weight: bold; font-size: 11px;")
        layout.addWidget(title_lbl)

        return frame

    def show_loading(self):
        """Show loading state"""
        self.status_label.setText("⏳ Analizando...")
        self.status_label.setStyleSheet("color: #00d9ff; font-style: italic;")
        self.status_label.setVisible(True)

        self.mtc_frame.setVisible(False)
        self.urgency_frame.setVisible(False)
        self.summary_frame.setVisible(False)
        self.precautions_frame.setVisible(False)
        self.treatment_frame.setVisible(False)

    def show_error(self, message: str):
        """Show error state"""
        self.status_label.setText(f"❌ {message}")
        self.status_label.setStyleSheet("color: #ff4444;")
        self.status_label.setVisible(True)

    def display_results(self, results: Dict[str, Any]):
        """Display AI analysis results"""
        self.status_label.setVisible(False)

        # MTC Diagnosis
        self.lbl_diag.setText(results.get('resumen', '—'))
        self.lbl_pattern.setText(results.get('tratamiento_recomendado', '—')[:50] + '...' if len(results.get('tratamiento_recomendado', '')) > 50 else results.get('tratamiento_recomendado', '—'))
        self.lbl_principle.setText(f"Nivel: {results.get('nivel_urgencia', 'bajo').upper()}")

        # Points in MTC section
        points = results.get('puntos_acupuntura', [])
        self._display_mtc_points(points)
        self.mtc_frame.setVisible(True)

        # Urgency
        urgency = results.get('nivel_urgencia', 'bajo')
        self._set_urgency(urgency)
        self.urgency_frame.setVisible(True)

        # Summary
        summary = results.get('resumen', '')
        if summary:
            self.summary_text.setText(summary)
            self.summary_frame.setVisible(True)

        # Precautions
        precautions = results.get('precauciones', [])
        self._display_precautions(precautions)
        self.precautions_frame.setVisible(True)

        # Treatment
        treatment = results.get('tratamiento_recomendado', '')
        if treatment:
            self.treatment_text.setText(treatment)
            self.treatment_frame.setVisible(True)

    def _display_mtc_points(self, points: List[str]):
        """Display points in MTC section"""
        # Clear existing
        while self.points_container.count():
            child = self.points_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        for i, point in enumerate(points[:6]):  # Max 6 points
            badge = QLabel(point)
            badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            if i < 3:  # Primary points
                badge.setStyleSheet("""
                    background: rgba(255, 100, 100, 0.2);
                    border: 1px solid rgba(255, 100, 100, 0.4);
                    color: #ff6464;
                    padding: 3px 8px;
                    border-radius: 4px;
                    font-size: 11px;
                    font-weight: bold;
                """)
            else:  # Secondary points
                badge.setStyleSheet("""
                    background: rgba(255, 180, 100, 0.2);
                    border: 1px solid rgba(255, 180, 100, 0.4);
                    color: #ffb464;
                    padding: 3px 8px;
                    border-radius: 4px;
                    font-size: 11px;
                """)
            self.points_container.addWidget(badge)

        self.points_container.addStretch()

    def _set_urgency(self, level: str):
        """Set urgency indicator"""
        colors = {
            'bajo': ('#4CAF50', '🟢', 'BAJO'),
            'medio': ('#FFC107', '🟡', 'MEDIO'),
            'alto': ('#ff4444', '🔴', 'ALTO')
        }

        color, icon, text = colors.get(level, colors['bajo'])

        self.urgency_frame.setStyleSheet(f"""
            background-color: {color}22;
            border: 1px solid {color};
            border-radius: 6px;
        """)
        self.urgency_icon.setText(icon)
        self.urgency_text.setText(f"Nivel de urgencia: {text}")
        self.urgency_text.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 12px;")

    def _display_precautions(self, precautions: List[str]):
        """Display precaution items"""
        # Clear existing
        while self.precautions_layout.count():
            child = self.precautions_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        for i, precaution in enumerate(precautions[:5]):  # Max 5
            item = QLabel(f"• {precaution}")
            item.setWordWrap(True)
            item.setStyleSheet("""
                color: #FFC107;
                font-size: 11px;
                padding: 2px 0;
            """)
            self.precautions_layout.addWidget(item)

    def clear(self):
        """Clear all results"""
        self.status_label.setText("Seleccione un paciente")
        self.status_label.setStyleSheet("color: #888; font-style: italic;")
        self.status_label.setVisible(True)

        self.mtc_frame.setVisible(False)
        self.urgency_frame.setVisible(False)
        self.summary_frame.setVisible(False)
        self.precautions_frame.setVisible(False)
        self.treatment_frame.setVisible(False)
