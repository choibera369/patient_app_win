"""
종합 진단 표시 위젯 (왼쪽 패널)
Comprehensive Diagnosis Widget (Left Panel)
- Patient basic info
- Xiaomi Scale 10 measurements + Blood Pressure
- Claude AI analysis text (scrollable)
- "Generar Prescripcion" button
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QGridLayout, QPushButton
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QFont

from typing import Dict, Any, Optional
import json
from pathlib import Path


class DiagnosisWidget(QWidget):
    """Left panel: patient info + measurements + Claude AI analysis"""

    generate_prescription = pyqtSignal(dict, dict, dict)  # patient, measurements, nls

    # selected_patient.json 경로
    _SELECTED_FILE = Path(__file__).parent.parent.parent / "nls_automation" / "selected_patient.json"

    def __init__(self, supabase_client):
        super().__init__()
        self.supabase = supabase_client
        self.current_patient = None
        self.current_measurements = None
        self.current_nls = None
        self._last_selected_id = None
        self.init_ui()
        self._start_patient_watch()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # Header
        header = QLabel("Diagnostico Integral")
        header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        header.setStyleSheet("color: #00d9ff;")
        layout.addWidget(header)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")

        content = QWidget()
        cl = QVBoxLayout(content)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)

        # === PATIENT INFO ===
        cl.addWidget(self._section_label("Paciente"))

        self.info_frame = QFrame()
        self.info_frame.setStyleSheet("QFrame { background-color: #0f0f23; border: 1px solid #0f3460; border-radius: 4px; }")
        ig = QGridLayout(self.info_frame)
        ig.setContentsMargins(8, 6, 8, 6)
        ig.setSpacing(3)

        self.lbl_nombre = self._row(ig, 0, "Nombre")
        self.lbl_edad = self._row(ig, 1, "Edad")
        self.lbl_sangre = self._row(ig, 2, "Sangre")
        self.lbl_dolor = self._row(ig, 3, "Dolor")
        self.lbl_enf = self._row(ig, 4, "Enf.")

        cl.addWidget(self.info_frame)

        # === MEASUREMENTS: Scale ===
        cl.addWidget(self._section_label("Bascula Xiaomi"))

        self.scale_frame = QFrame()
        self.scale_frame.setStyleSheet("QFrame { background-color: #0f0f23; border: 1px solid #0f3460; border-radius: 4px; }")
        sg = QGridLayout(self.scale_frame)
        sg.setContentsMargins(8, 6, 8, 6)
        sg.setSpacing(3)

        self.lbl_peso = self._row(sg, 0, "Peso")
        self.lbl_imc = self._row(sg, 1, "IMC")
        self.lbl_grasa = self._row(sg, 2, "Grasa")
        self.lbl_musculo = self._row(sg, 3, "Musculo")
        self.lbl_agua = self._row(sg, 4, "Agua")
        self.lbl_hueso = self._row(sg, 5, "Hueso")
        self.lbl_visceral = self._row(sg, 6, "Visceral")
        self.lbl_metabolismo = self._row(sg, 7, "Metab.")
        self.lbl_proteina = self._row(sg, 8, "Proteina")
        self.lbl_edad_corp = self._row(sg, 9, "Edad Corp")

        cl.addWidget(self.scale_frame)

        # === MEASUREMENTS: Blood Pressure ===
        cl.addWidget(self._section_label("Presion Arterial"))

        self.bp_frame = QFrame()
        self.bp_frame.setStyleSheet("QFrame { background-color: #0f0f23; border: 1px solid #0f3460; border-radius: 4px; }")
        bg = QGridLayout(self.bp_frame)
        bg.setContentsMargins(8, 6, 8, 6)
        bg.setSpacing(3)

        self.lbl_presion = self._row(bg, 0, "PA")
        self.lbl_pulso = self._row(bg, 1, "Pulso")

        cl.addWidget(self.bp_frame)

        # === NLS RESULTS ===
        cl.addWidget(self._section_label("Resultado NLS"))

        self.nls_frame = QFrame()
        self.nls_frame.setStyleSheet("QFrame { background-color: #0f0f23; border: 1px solid #0f3460; border-radius: 4px; }")
        ng = QVBoxLayout(self.nls_frame)
        ng.setContentsMargins(8, 6, 8, 6)
        ng.setSpacing(3)

        self.nls_meta = QLabel("Sin datos NLS")
        self.nls_meta.setStyleSheet("color: #666; font-size: 10px;")
        ng.addWidget(self.nls_meta)

        self.nls_text = QLabel("")
        self.nls_text.setWordWrap(True)
        self.nls_text.setStyleSheet("color: #fff; font-size: 10px;")
        self.nls_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.nls_text.setVisible(False)
        ng.addWidget(self.nls_text)

        cl.addWidget(self.nls_frame)

        # === AI ANALYSIS ===
        cl.addWidget(self._section_label("Analisis de Acupunturista IA"))

        self.analysis_frame = QFrame()
        self.analysis_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 217, 255, 0.05);
                border: 1px solid rgba(0, 217, 255, 0.3);
                border-radius: 4px;
            }
        """)
        al = QVBoxLayout(self.analysis_frame)
        al.setContentsMargins(8, 8, 8, 8)
        al.setSpacing(6)

        self.analysis_text = QLabel("Presione 'Generar' para analizar")
        self.analysis_text.setWordWrap(True)
        self.analysis_text.setStyleSheet("color: #ccc; font-size: 11px;")
        self.analysis_text.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.analysis_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        al.addWidget(self.analysis_text)

        self.analysis_frame.setVisible(False)
        cl.addWidget(self.analysis_frame)

        # Status
        self.status_label = QLabel("Cargando paciente...")
        self.status_label.setStyleSheet("color: #888; font-style: italic; font-size: 10px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cl.addWidget(self.status_label)

        cl.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

        # Generate button
        self.btn_generate = QPushButton("Generar Prescripcion")
        self.btn_generate.setObjectName("primaryBtn")
        self.btn_generate.setFixedHeight(40)
        self.btn_generate.setEnabled(False)
        self.btn_generate.clicked.connect(self._emit_generate)
        layout.addWidget(self.btn_generate)

    def _section_label(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet("color: #00d9ff; font-weight: bold; font-size: 11px;")
        return lbl

    def _row(self, grid: QGridLayout, row: int, label: str) -> QLabel:
        lbl = QLabel(label + ":")
        lbl.setStyleSheet("color: #666; font-size: 10px;")
        lbl.setFixedWidth(55)
        grid.addWidget(lbl, row, 0)
        val = QLabel("—")
        val.setStyleSheet("color: #fff; font-size: 10px;")
        val.setWordWrap(True)
        grid.addWidget(val, row, 1)
        return val

    # ── 실시간 환자 감시 ──

    def _start_patient_watch(self):
        """selected_patient.json 파일을 2초마다 감시"""
        self._watch_timer = QTimer()
        self._watch_timer.timeout.connect(self._check_selected_patient)
        self._watch_timer.start(2000)

    def _check_selected_patient(self):
        """파일이 바뀌면 자동으로 환자 리로드"""
        try:
            if not self._SELECTED_FILE.exists():
                return
            data = json.loads(self._SELECTED_FILE.read_text(encoding="utf-8"))
            pid = data.get("patient_id")
            if pid and pid != self._last_selected_id:
                print(f"[SYNC] 환자 변경 감지: {pid}")
                self._load_patient_by_id(pid)
        except Exception:
            pass

    def _load_patient_by_id(self, patient_id: str):
        """patient_id로 환자 + 측정 + NLS 전부 로드"""
        patient = self.supabase.get_patient_full_data(patient_id)
        if not patient:
            print(f"[SYNC] patient_id {patient_id} 조회 실패")
            return

        self._last_selected_id = patient_id
        self.current_patient = patient
        self._update_patient_info(patient)

        measurements = self.supabase.get_patient_measurements(patient_id)
        self.current_measurements = measurements
        self._update_measurements(measurements)

        nls = self.supabase.get_patient_nls_results(patient_id)
        self.current_nls = nls if nls else {}
        self._update_nls(self.current_nls)

        self.btn_generate.setEnabled(True)
        self.status_label.setText(f"{patient.get('nombre', '?')}")
        self.analysis_frame.setVisible(False)
        print(f"[SYNC] 환자 로드 완료: {patient.get('nombre')}")

    # ── 초기 로드 ──

    def load_latest_patient(self):
        """Auto-load selected patient from nls_auto, fallback to latest"""
        self.status_label.setText("Buscando paciente...")
        self.status_label.setVisible(True)

        patient = None

        # nls_auto에서 선택된 환자 우선 로드
        try:
            if self._SELECTED_FILE.exists():
                data = json.loads(self._SELECTED_FILE.read_text(encoding="utf-8"))
                pid = data.get("patient_id")
                if pid:
                    patient = self.supabase.get_patient_full_data(pid)
                    if patient:
                        self._last_selected_id = pid
                        print(f"[SYNC] nls_auto 선택 환자 로드: {patient.get('nombre')}")
        except Exception as e:
            print(f"[SYNC] selected_patient.json 읽기 실패: {e}")

        # 폴백: 최신 환자
        if not patient:
            patient = self.supabase.get_latest_patient()

        if not patient:
            self.status_label.setText("No hay pacientes registrados")
            return

        self.current_patient = patient
        self._last_selected_id = patient.get('id')
        self._update_patient_info(patient)

        # Load measurements
        patient_id = patient.get('id')
        if patient_id:
            measurements = self.supabase.get_patient_measurements(patient_id)
            self.current_measurements = measurements
            self._update_measurements(measurements)

            nls = self.supabase.get_patient_nls_results(patient_id)
            self.current_nls = nls if nls else {}
            self._update_nls(self.current_nls)
        else:
            self.current_measurements = {}
            self.current_nls = {}

        self.btn_generate.setEnabled(True)
        self.status_label.setText(f"{patient.get('nombre', 'Listo')}")

    def _update_patient_info(self, p: Dict[str, Any]):
        nombre = p.get('nombre', '—')
        self.lbl_nombre.setText(nombre[:28] + "..." if len(nombre) > 28 else nombre)

        fecha_nac = p.get('fecha_nacimiento')
        if fecha_nac:
            from datetime import date, datetime
            try:
                if isinstance(fecha_nac, str):
                    fecha_nac = datetime.fromisoformat(fecha_nac.replace('Z', '+00:00')).date()
                today = date.today()
                age = today.year - fecha_nac.year
                if (today.month, today.day) < (fecha_nac.month, fecha_nac.day):
                    age -= 1
                self.lbl_edad.setText(f"{age} anos")
            except:
                self.lbl_edad.setText("—")
        else:
            self.lbl_edad.setText("—")

        tipo = p.get('tipo_sangre', '')
        rh = p.get('factor_rh', '')
        self.lbl_sangre.setText(f"{tipo}{rh}" if tipo else "—")

        intensidad = p.get('intensidad_dolor', '')
        self.lbl_dolor.setText(f"{intensidad}/10" if intensidad else "—")

        enf = p.get('enfermedades_preexistentes', '')
        self.lbl_enf.setText((enf[:35] + "...") if enf and len(enf) > 35 else (enf or "Ninguna"))

    def _update_measurements(self, m: Dict[str, Any]):
        if not m:
            return

        self.lbl_peso.setText(f"{m['weight']} kg" if m.get('weight') else "—")
        self.lbl_imc.setText(f"{m['bmi']}" if m.get('bmi') else "—")
        self.lbl_grasa.setText(f"{m['body_fat']}%" if m.get('body_fat') else "—")
        self.lbl_musculo.setText(f"{m['muscle_mass']} kg" if m.get('muscle_mass') else "—")
        self.lbl_agua.setText(f"{m['body_water']}%" if m.get('body_water') else "—")
        self.lbl_hueso.setText(f"{m['bone_mass']} kg" if m.get('bone_mass') else "—")
        self.lbl_visceral.setText(f"{m['visceral_fat']}" if m.get('visceral_fat') else "—")
        self.lbl_metabolismo.setText(f"{m['basal_metabolism']} kcal" if m.get('basal_metabolism') else "—")
        self.lbl_proteina.setText(f"{m['protein']}%" if m.get('protein') else "—")
        self.lbl_edad_corp.setText(f"{m['body_age']} anos" if m.get('body_age') else "—")

        # Blood pressure
        sys_bp = m.get('systolic')
        dia_bp = m.get('diastolic')
        if sys_bp and dia_bp:
            self.lbl_presion.setText(f"{sys_bp}/{dia_bp} mmHg")
            if int(sys_bp) >= 140 or int(dia_bp) >= 90:
                self.lbl_presion.setStyleSheet("color: #ff4444; font-size: 10px; font-weight: bold;")
            else:
                self.lbl_presion.setStyleSheet("color: #4CAF50; font-size: 10px;")
        else:
            self.lbl_presion.setText("—")

        self.lbl_pulso.setText(f"{m['heart_rate']} bpm" if m.get('heart_rate') else "—")

    def _update_nls(self, nls: Dict[str, Any]):
        if not nls:
            self.nls_meta.setText("Sin datos NLS")
            self.nls_text.setVisible(False)
            return

        # Meta info
        img_count = nls.get('image_count', 0)
        created = nls.get('created_at', '')
        date_str = ''
        if created:
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
                date_str = dt.strftime("%d/%m/%Y %H:%M")
            except:
                date_str = created[:16]
        self.nls_meta.setText(f"{img_count} imagenes  |  {date_str}")
        self.nls_meta.setStyleSheet("color: #00d9ff; font-size: 10px;")

        # Analysis text
        text = nls.get('analysis_text', '')
        if text:
            self.nls_text.setText(text)
            self.nls_text.setVisible(True)

    def display_analysis(self, analisis: Dict[str, Any]):
        """Show Claude's analysis results on the left panel"""
        parts = []

        resumen = analisis.get('resumen_general', '')
        if resumen:
            parts.append(f"RESUMEN\n{resumen}")

        patron = analisis.get('patron_mtc', '')
        if patron:
            parts.append(f"PATRON MTC\n{patron}")

        dolor = analisis.get('evaluacion_dolor', '')
        if dolor:
            parts.append(f"EVALUACION DEL DOLOR\n{dolor}")

        corporal = analisis.get('evaluacion_corporal', '')
        if corporal:
            parts.append(f"EVALUACION CORPORAL\n{corporal}")

        organos = analisis.get('evaluacion_organos', '')
        if organos:
            parts.append(f"EVALUACION DE ORGANOS\n{organos}")

        hallazgos = analisis.get('hallazgos', [])
        if hallazgos:
            items = "\n".join(f"  - {h}" for h in hallazgos)
            parts.append(f"HALLAZGOS\n{items}")

        self.analysis_text.setText("\n\n".join(parts))
        self.analysis_text.setStyleSheet("color: #fff; font-size: 11px;")
        self.analysis_frame.setVisible(True)

    def _emit_generate(self):
        if self.current_patient:
            self.generate_prescription.emit(
                self.current_patient,
                self.current_measurements if self.current_measurements else {},
                self.current_nls if self.current_nls else {}
            )

    def set_loading(self, loading: bool):
        if loading:
            self.btn_generate.setEnabled(False)
            self.btn_generate.setText("Analizando...")
            self.analysis_text.setText("Acupunturista IA analizando...")
            self.analysis_text.setStyleSheet("color: #00d9ff; font-size: 11px; font-style: italic;")
            self.analysis_frame.setVisible(True)
        else:
            self.btn_generate.setEnabled(True)
            self.btn_generate.setText("Generar Prescripcion")
