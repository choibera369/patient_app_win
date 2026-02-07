"""
메인 윈도우 - MTC 처방 시스템 (3분할 레이아웃)
Main Window - TCM Prescription System
Layout: Left(300px) Diagnosis | Center(flex) 3D Model | Right(400px) Prescription
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QFrame, QLabel, QPushButton,
    QDialog, QFormLayout, QLineEdit, QDialogButtonBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont

from ui.diagnosis_widget import DiagnosisWidget
from ui.model_view import ModelView
from ui.prescription_widget import PrescriptionWidget
from core.supabase_client import SupabaseClient
from core.ai_analyzer import AIAnalyzer
from core.config import Config

from typing import Dict, Any


class AnalyzeThread(QThread):
    """Background thread for Claude AI analysis"""
    analysis_done = pyqtSignal(dict)
    analysis_error = pyqtSignal(str)

    def __init__(self, analyzer: AIAnalyzer, patient_data: Dict, measurements: Dict, nls_results: Dict):
        super().__init__()
        self.analyzer = analyzer
        self.patient_data = patient_data
        self.measurements = measurements
        self.nls_results = nls_results

    def run(self):
        try:
            result = self.analyzer.analyze_patient(
                self.patient_data, self.measurements, self.nls_results
            )
            if result:
                self.analysis_done.emit(result)
            else:
                self.analysis_error.emit("No se pudo completar el analisis")
        except Exception as e:
            self.analysis_error.emit(str(e))


class MainWindow(QMainWindow):
    """Main window: Diagnosis | 3D Model | Prescription"""

    def __init__(self):
        super().__init__()

        self.config = Config()
        self.supabase = SupabaseClient()
        self.ai_analyzer = AIAnalyzer()

        self.init_ui()
        self.connect_signals()
        self.check_configuration()

    def init_ui(self):
        self.setWindowTitle("Sistema de Prescripcion MTC - Clinica de Acupuntura Puebla")
        self.setMinimumSize(1200, 700)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        # Header
        header = self._create_header()
        main_layout.addWidget(header)

        # 3-panel splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # LEFT: Diagnosis
        left_frame = QFrame()
        left_frame.setObjectName("leftPanel")
        left_frame.setStyleSheet("QFrame#leftPanel { background-color: #16213e; border: 1px solid #0f3460; border-radius: 8px; }")
        left_frame.setMinimumWidth(280)
        left_frame.setMaximumWidth(380)
        ll = QVBoxLayout(left_frame)
        ll.setContentsMargins(5, 5, 5, 5)
        self.diagnosis_widget = DiagnosisWidget(self.supabase)
        ll.addWidget(self.diagnosis_widget)
        splitter.addWidget(left_frame)

        # CENTER: 3D
        center_frame = QFrame()
        center_frame.setObjectName("centerPanel")
        center_frame.setStyleSheet("QFrame#centerPanel { background-color: #0f0f23; border: 1px solid #0f3460; border-radius: 8px; }")
        cl = QVBoxLayout(center_frame)
        cl.setContentsMargins(5, 5, 5, 5)
        self.model_view = ModelView()
        cl.addWidget(self.model_view)
        splitter.addWidget(center_frame)

        # RIGHT: Prescription
        right_frame = QFrame()
        right_frame.setObjectName("rightPanel")
        right_frame.setStyleSheet("QFrame#rightPanel { background-color: #16213e; border: 1px solid #0f3460; border-radius: 8px; }")
        right_frame.setMinimumWidth(350)
        right_frame.setMaximumWidth(480)
        rl = QVBoxLayout(right_frame)
        rl.setContentsMargins(5, 5, 5, 5)
        self.prescription_widget = PrescriptionWidget()
        rl.addWidget(self.prescription_widget)
        splitter.addWidget(right_frame)

        splitter.setSizes([320, 600, 420])
        main_layout.addWidget(splitter, 1)

        # Status bar
        self.status_label = QLabel("Sistema listo")
        self.status_label.setStyleSheet("background-color: #0f3460; color: #00d9ff; padding: 6px 12px; border-radius: 4px; font-size: 12px;")
        main_layout.addWidget(self.status_label)

    def _create_header(self) -> QFrame:
        header = QFrame()
        header.setFixedHeight(50)
        header.setStyleSheet("QFrame { background-color: #0f3460; border-radius: 6px; }")
        lo = QHBoxLayout(header)
        lo.setContentsMargins(15, 8, 15, 8)

        title = QLabel("Clinica de Acupuntura Puebla")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff;")
        lo.addWidget(title)
        lo.addStretch()

        subtitle = QLabel("Sistema de Prescripcion MTC")
        subtitle.setStyleSheet("color: #00d9ff; font-size: 12px;")
        lo.addWidget(subtitle)
        lo.addStretch()

        btn = QPushButton("⚙")
        btn.setFixedSize(36, 36)
        btn.setToolTip("Configuracion")
        btn.clicked.connect(self.show_settings_dialog)
        lo.addWidget(btn)

        return header

    def connect_signals(self):
        self.diagnosis_widget.generate_prescription.connect(self.run_ai_analysis)
        self.prescription_widget.point_clicked.connect(self.model_view.fly_to_point)

    def check_configuration(self):
        """Check config and auto-load latest patient"""
        status_parts = []

        if self.config.supabase_url and self.config.supabase_anon_key:
            if self.supabase.configure(self.config.supabase_url, self.config.supabase_anon_key):
                status_parts.append("DB OK")
                self.diagnosis_widget.load_latest_patient()
            else:
                status_parts.append("DB Error")
        else:
            status_parts.append("Sin DB")

        if self.config.anthropic_api_key:
            if self.ai_analyzer.configure(self.config.anthropic_api_key):
                status_parts.append("IA OK")
            else:
                status_parts.append("IA Error")
        else:
            status_parts.append("IA basica")

        self.status_label.setText(" | ".join(status_parts))

    def show_settings_dialog(self):
        dialog = SettingsDialog(self.config, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.config.supabase_url = dialog.supabase_url
            self.config.supabase_anon_key = dialog.supabase_key
            self.config.anthropic_api_key = dialog.anthropic_key
            self.config.save()
            self.check_configuration()

    def run_ai_analysis(self, patient_data: Dict[str, Any], measurements: Dict[str, Any], nls_results: Dict[str, Any]):
        """Run Claude AI analysis with ALL data"""
        self.prescription_widget.show_loading()
        self.diagnosis_widget.set_loading(True)
        self.status_label.setText("Acupunturista IA analizando...")

        self.analyze_thread = AnalyzeThread(
            self.ai_analyzer, patient_data, measurements, nls_results
        )
        self.analyze_thread.analysis_done.connect(self.on_analysis_done)
        self.analyze_thread.analysis_error.connect(self.on_analysis_error)
        self.analyze_thread.start()

    def on_analysis_done(self, results: Dict[str, Any]):
        """Route results: analysis → left panel, prescription → right panel, save to Supabase"""
        self.diagnosis_widget.set_loading(False)

        # Save to Supabase (non-blocking, warn on failure)
        try:
            patient = self.diagnosis_widget.current_patient
            if patient and self.supabase.is_configured:
                patient_id = patient.get('id')
                if patient_id:
                    saved_id = self.supabase.save_ai_analysis(patient_id, results)
                    if saved_id:
                        print(f"AI analysis saved to Supabase: {saved_id}")
                    else:
                        print("Warning: AI analysis save returned None")
        except Exception as e:
            print(f"Warning: Failed to save AI analysis to Supabase: {e}")

        # LEFT: Show analysis
        analisis = results.get('analisis', {})
        if analisis:
            self.diagnosis_widget.display_analysis(analisis)

        # RIGHT: Show prescription
        prescripcion = results.get('prescripcion', {})
        precauciones = results.get('precauciones', [])
        urgencia = results.get('nivel_urgencia', 'bajo')
        self.prescription_widget.display_prescription(prescripcion, precauciones, urgencia)

        # 3D: Highlight points
        point_data = self.prescription_widget.get_all_point_codes(prescripcion)
        primary = point_data.get('primary', [])
        secondary = point_data.get('secondary', [])
        tertiary = point_data.get('tertiary', [])
        if primary or secondary or tertiary:
            self.model_view.apply_diagnosis_points(primary, secondary, tertiary)

        # Status bar
        if urgencia == 'alto':
            self.status_label.setText("ATENCION PRIORITARIA")
            self.status_label.setStyleSheet("background-color: #ff4444; color: #fff; padding: 6px 12px; border-radius: 4px; font-weight: bold;")
        elif urgencia == 'medio':
            self.status_label.setText("Precaucion recomendada")
            self.status_label.setStyleSheet("background-color: #FFC107; color: #000; padding: 6px 12px; border-radius: 4px;")
        else:
            self.status_label.setText("Prescripcion generada")
            self.status_label.setStyleSheet("background-color: #4CAF50; color: #fff; padding: 6px 12px; border-radius: 4px;")

    def on_analysis_error(self, error: str):
        self.diagnosis_widget.set_loading(False)
        self.prescription_widget.show_error(error)
        self.status_label.setText(f"Error: {error[:40]}...")
        self.status_label.setStyleSheet("background-color: #ff4444; color: #fff; padding: 6px 12px; border-radius: 4px;")


class SettingsDialog(QDialog):
    def __init__(self, config: Config, parent=None):
        super().__init__(parent)
        self.config = config
        self.supabase_url = config.supabase_url
        self.supabase_key = config.supabase_anon_key
        self.anthropic_key = getattr(config, 'anthropic_api_key', '') or ''

        self.setWindowTitle("Configuracion")
        self.setFixedSize(480, 260)
        layout = QVBoxLayout(self)

        form = QFormLayout()
        s1 = QLabel("Base de Datos (Supabase)")
        s1.setStyleSheet("color: #00d9ff; font-weight: bold;")
        form.addRow(s1)

        self.url_input = QLineEdit(self.supabase_url)
        self.url_input.setPlaceholderText("https://xxxx.supabase.co")
        form.addRow("URL:", self.url_input)

        self.key_input = QLineEdit(self.supabase_key)
        self.key_input.setPlaceholderText("eyJ...")
        self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Key:", self.key_input)

        s2 = QLabel("Acupunturista IA")
        s2.setStyleSheet("color: #00d9ff; font-weight: bold; margin-top: 10px;")
        form.addRow(s2)

        self.anthropic_input = QLineEdit(self.anthropic_key)
        self.anthropic_input.setPlaceholderText("sk-ant-... (opcional)")
        self.anthropic_input.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("API Key:", self.anthropic_input)

        layout.addLayout(form)

        note = QLabel("Sin API de IA = analisis basico")
        note.setStyleSheet("color: #666; font-size: 10px;")
        layout.addWidget(note)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.save_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def save_and_accept(self):
        self.supabase_url = self.url_input.text().strip()
        self.supabase_key = self.key_input.text().strip()
        self.anthropic_key = self.anthropic_input.text().strip()
        self.accept()
