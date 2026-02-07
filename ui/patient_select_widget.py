"""
환자 선택 및 정보 표시 위젯 (좁은 버전)
Patient Selection and Info Display Widget (Narrow - Left Panel)
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem, QFrame,
    QScrollArea, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from typing import Dict, Any, Optional


class PatientSelectWidget(QWidget):
    """Narrow widget for selecting patient and displaying their data"""

    # Signal emitted when a patient is selected with full data
    patient_selected = pyqtSignal(dict, dict)  # patient_data, measurements

    def __init__(self, supabase_client):
        super().__init__()
        self.supabase = supabase_client
        self.current_patient_id = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        # Search section - compact
        search_layout = QHBoxLayout()
        search_layout.setSpacing(4)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar...")
        self.search_input.setFixedHeight(32)
        self.search_input.returnPressed.connect(self.search_patients)
        search_layout.addWidget(self.search_input, 1)

        btn_search = QPushButton("🔍")
        btn_search.setFixedSize(32, 32)
        btn_search.clicked.connect(self.search_patients)
        search_layout.addWidget(btn_search)

        btn_today = QPushButton("Hoy")
        btn_today.setFixedSize(40, 32)
        btn_today.setToolTip("Pacientes de hoy")
        btn_today.clicked.connect(self.load_today_patients)
        search_layout.addWidget(btn_today)

        layout.addLayout(search_layout)

        # Patient list - compact
        self.patient_list = QListWidget()
        self.patient_list.setMaximumHeight(120)
        self.patient_list.itemClicked.connect(self.on_patient_clicked)
        self.patient_list.setStyleSheet("""
            QListWidget {
                background-color: #0f0f23;
                border: 1px solid #0f3460;
                border-radius: 4px;
                font-size: 11px;
            }
            QListWidget::item {
                padding: 6px 4px;
                border-bottom: 1px solid #0f3460;
            }
            QListWidget::item:selected {
                background-color: #0f3460;
            }
        """)
        layout.addWidget(self.patient_list)

        # Scrollable info area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")

        info_widget = QWidget()
        info_layout = QVBoxLayout(info_widget)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(8)

        # Patient info section
        info_title = QLabel("📋 Paciente")
        info_title.setStyleSheet("color: #00d9ff; font-weight: bold; font-size: 11px;")
        info_layout.addWidget(info_title)

        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #0f0f23;
                border: 1px solid #0f3460;
                border-radius: 4px;
            }
        """)
        info_grid = QGridLayout(info_frame)
        info_grid.setContentsMargins(6, 6, 6, 6)
        info_grid.setSpacing(4)

        self.lbl_nombre = self._create_row(info_grid, 0, "Nombre", "—")
        self.lbl_edad = self._create_row(info_grid, 1, "Edad", "—")
        self.lbl_sangre = self._create_row(info_grid, 2, "Sangre", "—")
        self.lbl_dolor = self._create_row(info_grid, 3, "Dolor", "—")
        self.lbl_enf = self._create_row(info_grid, 4, "Enf.", "—")

        info_layout.addWidget(info_frame)

        # Measurements section
        meas_title = QLabel("📊 Mediciones")
        meas_title.setStyleSheet("color: #00d9ff; font-weight: bold; font-size: 11px;")
        info_layout.addWidget(meas_title)

        meas_frame = QFrame()
        meas_frame.setStyleSheet(info_frame.styleSheet())
        meas_grid = QGridLayout(meas_frame)
        meas_grid.setContentsMargins(6, 6, 6, 6)
        meas_grid.setSpacing(4)

        self.lbl_peso = self._create_row(meas_grid, 0, "Peso", "—")
        self.lbl_imc = self._create_row(meas_grid, 1, "IMC", "—")
        self.lbl_grasa = self._create_row(meas_grid, 2, "Grasa", "—")
        self.lbl_musculo = self._create_row(meas_grid, 3, "Músculo", "—")
        self.lbl_presion = self._create_row(meas_grid, 4, "Presión", "—")
        self.lbl_pulso = self._create_row(meas_grid, 5, "Pulso", "—")

        info_layout.addWidget(meas_frame)
        info_layout.addStretch()

        scroll.setWidget(info_widget)
        layout.addWidget(scroll, 1)

        # Analyze button
        self.btn_analyze = QPushButton("🔍 Analizar")
        self.btn_analyze.setObjectName("primaryBtn")
        self.btn_analyze.setFixedHeight(36)
        self.btn_analyze.setEnabled(False)
        self.btn_analyze.clicked.connect(self.emit_patient_selected)
        layout.addWidget(self.btn_analyze)

    def _create_row(self, grid: QGridLayout, row: int, label: str, default: str) -> QLabel:
        """Create a compact info row"""
        lbl = QLabel(label + ":")
        lbl.setStyleSheet("color: #666; font-size: 10px;")
        lbl.setFixedWidth(45)
        grid.addWidget(lbl, row, 0)

        value = QLabel(default)
        value.setStyleSheet("color: #fff; font-size: 10px;")
        value.setWordWrap(True)
        grid.addWidget(value, row, 1)

        return value

    def load_today_patients(self):
        """Load today's patients"""
        self.patient_list.clear()
        patients = self.supabase.get_today_patients()

        if not patients:
            item = QListWidgetItem("Sin pacientes hoy")
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            self.patient_list.addItem(item)
            return

        for p in patients:
            self._add_patient_to_list(p)

    def search_patients(self):
        """Search patients by query"""
        query = self.search_input.text().strip()
        self.patient_list.clear()

        if not query:
            self.load_today_patients()
            return

        patients = self.supabase.search_patients(query)

        if not patients:
            item = QListWidgetItem("No encontrado")
            item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsSelectable)
            self.patient_list.addItem(item)
            return

        for p in patients:
            self._add_patient_to_list(p)

    def _add_patient_to_list(self, patient: Dict[str, Any]):
        """Add patient to list widget"""
        nombre = patient.get('nombre', 'Sin nombre')
        # Truncate long names
        if len(nombre) > 20:
            nombre = nombre[:18] + "..."
        item = QListWidgetItem(nombre)
        item.setData(Qt.ItemDataRole.UserRole, patient.get('id'))
        item.setToolTip(f"{patient.get('nombre')} - {patient.get('telefono', '')}")
        self.patient_list.addItem(item)

    def on_patient_clicked(self, item: QListWidgetItem):
        """Handle patient selection"""
        patient_id = item.data(Qt.ItemDataRole.UserRole)
        if not patient_id:
            return

        self.current_patient_id = patient_id
        self.load_patient_data(patient_id)

    def load_patient_data(self, patient_id: str):
        """Load and display patient data"""
        patient = self.supabase.get_patient_full_data(patient_id)
        if not patient:
            return

        measurements = self.supabase.get_patient_measurements(patient_id)

        self._update_patient_info(patient)
        self._update_measurements(measurements)

        self._current_patient_data = patient
        self._current_measurements = measurements

        self.btn_analyze.setEnabled(True)

    def _update_patient_info(self, patient: Dict[str, Any]):
        """Update patient info labels"""
        nombre = patient.get('nombre', '—')
        if len(nombre) > 25:
            nombre = nombre[:23] + "..."
        self.lbl_nombre.setText(nombre)

        # Calculate age
        fecha_nac = patient.get('fecha_nacimiento')
        if fecha_nac:
            from datetime import date, datetime
            try:
                if isinstance(fecha_nac, str):
                    fecha_nac = datetime.fromisoformat(fecha_nac.replace('Z', '+00:00')).date()
                today = date.today()
                age = today.year - fecha_nac.year
                if (today.month, today.day) < (fecha_nac.month, fecha_nac.day):
                    age -= 1
                self.lbl_edad.setText(f"{age} años")
            except:
                self.lbl_edad.setText("—")
        else:
            self.lbl_edad.setText("—")

        tipo = patient.get('tipo_sangre', '')
        rh = patient.get('factor_rh', '')
        self.lbl_sangre.setText(f"{tipo}{rh}" if tipo else "—")

        intensidad = patient.get('intensidad_dolor', '')
        self.lbl_dolor.setText(f"{intensidad}/10" if intensidad else "—")

        enf = patient.get('enfermedades_preexistentes', '')
        if enf and len(enf) > 30:
            enf = enf[:28] + "..."
        self.lbl_enf.setText(enf if enf else "Ninguna")

    def _update_measurements(self, measurements: Dict[str, Any]):
        """Update measurement labels"""
        peso = measurements.get('weight')
        self.lbl_peso.setText(f"{peso} kg" if peso else "—")

        imc = measurements.get('bmi')
        self.lbl_imc.setText(f"{imc}" if imc else "—")

        grasa = measurements.get('body_fat')
        self.lbl_grasa.setText(f"{grasa}%" if grasa else "—")

        musculo = measurements.get('muscle_mass')
        self.lbl_musculo.setText(f"{musculo} kg" if musculo else "—")

        sys_bp = measurements.get('systolic')
        dia_bp = measurements.get('diastolic')
        if sys_bp and dia_bp:
            self.lbl_presion.setText(f"{sys_bp}/{dia_bp}")
            if int(sys_bp) >= 140 or int(dia_bp) >= 90:
                self.lbl_presion.setStyleSheet("color: #ff4444; font-size: 10px; font-weight: bold;")
            else:
                self.lbl_presion.setStyleSheet("color: #4CAF50; font-size: 10px;")
        else:
            self.lbl_presion.setText("—")
            self.lbl_presion.setStyleSheet("color: #fff; font-size: 10px;")

        pulso = measurements.get('heart_rate')
        self.lbl_pulso.setText(f"{pulso} bpm" if pulso else "—")

    def emit_patient_selected(self):
        """Emit signal with patient data for AI analysis"""
        if hasattr(self, '_current_patient_data'):
            self.patient_selected.emit(
                self._current_patient_data,
                self._current_measurements if hasattr(self, '_current_measurements') else {}
            )
