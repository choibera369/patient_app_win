"""
한의학 처방 표시 위젯 (오른쪽 패널)
TCM Prescription Display Widget (Right Panel)
3 sections: Acupuntura (red) / Moxibustion (orange) / Fitoterapia (green)
+ Precauciones + Urgency
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QScrollArea, QGridLayout, QPushButton
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from typing import Dict, Any, List


class PrescriptionWidget(QWidget):
    """Right panel: TCM prescription in 3 sections"""

    point_clicked = pyqtSignal(str)  # point code for 3D fly-to

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # Header
        header = QLabel("Prescripcion MTC")
        header.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        header.setStyleSheet("color: #00d9ff;")
        layout.addWidget(header)

        # Status
        self.status_label = QLabel("Esperando diagnostico...")
        self.status_label.setStyleSheet("color: #888; font-style: italic; font-size: 11px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; }")

        content = QWidget()
        self.cl = QVBoxLayout(content)
        self.cl.setContentsMargins(0, 0, 0, 0)
        self.cl.setSpacing(8)

        # Urgency indicator
        self.urgency_frame = QFrame()
        self.urgency_frame.setFixedHeight(36)
        self.urgency_frame.setStyleSheet("background-color: #0f3460; border-radius: 6px;")
        ul = QHBoxLayout(self.urgency_frame)
        ul.setContentsMargins(10, 5, 10, 5)
        self.urgency_icon = QLabel("")
        self.urgency_icon.setFont(QFont("Segoe UI", 16))
        ul.addWidget(self.urgency_icon)
        self.urgency_text = QLabel("Nivel: —")
        self.urgency_text.setStyleSheet("color: #fff; font-weight: bold; font-size: 12px;")
        ul.addWidget(self.urgency_text, 1)
        self.urgency_frame.setVisible(False)
        self.cl.addWidget(self.urgency_frame)

        # === ACUPUNTURA (RED) ===
        self.acu_frame = self._section("Acupuntura", "#ff6464", "rgba(255,100,100,0.08)", "rgba(255,100,100,0.3)")
        self.acu_content = QVBoxLayout()
        self.acu_content.setSpacing(4)
        self.acu_frame.layout().addLayout(self.acu_content)
        self.acu_frame.setVisible(False)
        self.cl.addWidget(self.acu_frame)

        # === MOXIBUSTION (ORANGE) ===
        self.moxi_frame = self._section("Moxibustion", "#ffb464", "rgba(255,180,100,0.08)", "rgba(255,180,100,0.3)")
        self.moxi_content = QVBoxLayout()
        self.moxi_content.setSpacing(4)
        self.moxi_frame.layout().addLayout(self.moxi_content)
        self.moxi_frame.setVisible(False)
        self.cl.addWidget(self.moxi_frame)

        # === FITOTERAPIA (GREEN) ===
        self.fito_frame = self._section("Fitoterapia", "#4CAF50", "rgba(76,175,80,0.08)", "rgba(76,175,80,0.3)")
        self.fito_content = QVBoxLayout()
        self.fito_content.setSpacing(4)
        self.fito_frame.layout().addLayout(self.fito_content)
        self.fito_frame.setVisible(False)
        self.cl.addWidget(self.fito_frame)

        # === PRECAUCIONES (YELLOW) ===
        self.prec_frame = self._section("Precauciones", "#FFC107", "rgba(255,193,7,0.08)", "rgba(255,193,7,0.3)")
        self.prec_content = QVBoxLayout()
        self.prec_content.setSpacing(4)
        self.prec_frame.layout().addLayout(self.prec_content)
        self.prec_frame.setVisible(False)
        self.cl.addWidget(self.prec_frame)

        self.cl.addStretch()
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

    def _section(self, title: str, color: str, bg: str, border: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"QFrame {{ background-color: {bg}; border: 1px solid {border}; border-radius: 6px; }}")
        lo = QVBoxLayout(frame)
        lo.setContentsMargins(10, 8, 10, 8)
        lo.setSpacing(6)
        t = QLabel(title)
        t.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 12px;")
        lo.addWidget(t)
        return frame

    def show_loading(self):
        self.status_label.setText("Acupunturista IA analizando...")
        self.status_label.setStyleSheet("color: #00d9ff; font-style: italic;")
        self.status_label.setVisible(True)
        self.urgency_frame.setVisible(False)
        self.acu_frame.setVisible(False)
        self.moxi_frame.setVisible(False)
        self.fito_frame.setVisible(False)
        self.prec_frame.setVisible(False)

    def show_error(self, message: str):
        self.status_label.setText(f"Error: {message}")
        self.status_label.setStyleSheet("color: #ff4444;")
        self.status_label.setVisible(True)

    def display_prescription(self, prescripcion: Dict[str, Any], precauciones: list, urgencia: str):
        """Display prescription results (right panel only)"""
        self.status_label.setVisible(False)

        # Urgency
        self._set_urgency(urgencia)
        self.urgency_frame.setVisible(True)

        # Acupuntura
        acu = prescripcion.get('acupuntura', {})
        if acu:
            self._display_acupuntura(acu)
            self.acu_frame.setVisible(True)

        # Moxibustion
        moxi = prescripcion.get('moxibustion', [])
        if moxi:
            self._display_moxibustion(moxi)
            self.moxi_frame.setVisible(True)

        # Fitoterapia
        fito = prescripcion.get('fitoterapia', {})
        if fito:
            self._display_fitoterapia(fito)
            self.fito_frame.setVisible(True)

        # Precauciones
        if precauciones:
            self._display_precauciones(precauciones)
            self.prec_frame.setVisible(True)

    def _set_urgency(self, level: str):
        colors = {
            'bajo': ('#4CAF50', 'BAJO'),
            'medio': ('#FFC107', 'MEDIO'),
            'alto': ('#ff4444', 'ALTO')
        }
        color, text = colors.get(level, colors['bajo'])
        self.urgency_frame.setStyleSheet(f"background-color: {color}22; border: 1px solid {color}; border-radius: 6px;")
        self.urgency_icon.setText("●")
        self.urgency_icon.setStyleSheet(f"color: {color}; font-size: 16px;")
        self.urgency_text.setText(f"Urgencia: {text}")
        self.urgency_text.setStyleSheet(f"color: {color}; font-weight: bold; font-size: 12px;")

    def _display_acupuntura(self, acu: Dict[str, Any]):
        self._clear(self.acu_content)

        levels = [
            ("Primary", acu.get('primary', []), "#ff6464", "rgba(255,100,100,0.2)", "rgba(255,100,100,0.5)"),
            ("Secondary", acu.get('secondary', []), "#ffb464", "rgba(255,180,100,0.2)", "rgba(255,180,100,0.5)"),
            ("Tertiary", acu.get('tertiary', []), "#ffff64", "rgba(255,255,100,0.2)", "rgba(255,255,100,0.5)")
        ]

        for level_name, points, tc, bg, bd in levels:
            if not points:
                continue

            ll = QLabel(level_name)
            ll.setStyleSheet(f"color: {tc}; font-size: 10px; font-weight: bold;")
            self.acu_content.addWidget(ll)

            row = QHBoxLayout()
            row.setSpacing(4)
            for pt in points:
                code = pt.get('code', '') if isinstance(pt, dict) else str(pt)
                name = pt.get('name', '') if isinstance(pt, dict) else ''
                btn = QPushButton(code)
                btn.setFixedHeight(26)
                btn.setStyleSheet(f"""
                    QPushButton {{ background: {bg}; border: 1px solid {bd}; color: {tc};
                        padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; }}
                    QPushButton:hover {{ background: {bd}; color: #000; }}
                """)
                btn.setToolTip(f"{code} - {name}" if name else code)
                btn.clicked.connect(lambda _, c=code: self.point_clicked.emit(c))
                row.addWidget(btn)
            row.addStretch()
            self.acu_content.addLayout(row)

            for pt in points:
                if isinstance(pt, dict) and pt.get('description'):
                    d = QLabel(f"  {pt['code']}: {pt['description']}")
                    d.setWordWrap(True)
                    d.setStyleSheet("color: #ccc; font-size: 10px;")
                    self.acu_content.addWidget(d)

    def _display_moxibustion(self, moxi: List[Dict[str, Any]]):
        self._clear(self.moxi_content)
        for item in moxi:
            r = QLabel(f"  {item.get('point','')}  -  {item.get('technique','')}  ({item.get('duration','')})")
            r.setWordWrap(True)
            r.setStyleSheet("color: #ffb464; font-size: 11px;")
            self.moxi_content.addWidget(r)

    def _display_fitoterapia(self, fito: Dict[str, Any]):
        self._clear(self.fito_content)

        nombre = fito.get('nombre', '')
        if nombre:
            n = QLabel(nombre)
            n.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 11px;")
            n.setWordWrap(True)
            self.fito_content.addWidget(n)

        for ing in fito.get('ingredientes', []):
            i = QLabel(f"  - {ing}")
            i.setStyleSheet("color: #aaa; font-size: 10px;")
            i.setWordWrap(True)
            self.fito_content.addWidget(i)

        desc = fito.get('descripcion', '')
        if desc:
            d = QLabel(desc)
            d.setWordWrap(True)
            d.setStyleSheet("color: #ccc; font-size: 10px; margin-top: 4px;")
            self.fito_content.addWidget(d)

    def _display_precauciones(self, prec: List[str]):
        self._clear(self.prec_content)
        for p in prec[:6]:
            i = QLabel(f"  - {p}")
            i.setWordWrap(True)
            i.setStyleSheet("color: #FFC107; font-size: 11px;")
            self.prec_content.addWidget(i)

    def _clear(self, layout):
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                self._clear_sub(child.layout())

    def _clear_sub(self, layout):
        while layout.count():
            child = layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                self._clear_sub(child.layout())

    def get_all_point_codes(self, prescripcion: Dict[str, Any]) -> Dict[str, List[str]]:
        """Extract point codes by level from prescription"""
        acu = prescripcion.get('acupuntura', {})
        result = {'primary': [], 'secondary': [], 'tertiary': []}
        for level in ['primary', 'secondary', 'tertiary']:
            for pt in acu.get(level, []):
                code = pt.get('code', '') if isinstance(pt, dict) else str(pt)
                if code:
                    result[level].append(code)
        return result

    def clear(self):
        self.status_label.setText("Esperando diagnostico...")
        self.status_label.setStyleSheet("color: #888; font-style: italic;")
        self.status_label.setVisible(True)
        self.urgency_frame.setVisible(False)
        self.acu_frame.setVisible(False)
        self.moxi_frame.setVisible(False)
        self.fito_frame.setVisible(False)
        self.prec_frame.setVisible(False)
