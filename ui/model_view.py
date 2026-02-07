"""
3D 모델 뷰 위젯
3D Acupuncture Model View Widget (Center Panel)
- 3-level point display: primary(red), secondary(orange), tertiary(yellow)
- Auto-show 3D model on startup
"""

import os
import json
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import Qt, QUrl, pyqtSignal, QTimer
from typing import List, Dict


class ModelView(QWidget):
    """3D acupuncture model viewer widget - vertical layout for human body"""

    STATE_FILE = "3d_model_state.json"

    def __init__(self):
        super().__init__()
        self.highlighted_points = {}  # {level: [codes]}
        self.model_loaded = False
        self.init_ui()
        self._auto_load_model()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # Compact header with controls
        header = QFrame()
        header.setFixedHeight(40)
        header.setStyleSheet("background-color: #0f3460; border-radius: 4px;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 5, 10, 5)

        title = QLabel("Modelo 3D")
        title.setStyleSheet("color: #00d9ff; font-size: 12px; font-weight: bold;")
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Compact control buttons
        self.btn_front = QPushButton("Frente")
        self.btn_back = QPushButton("Espalda")
        self.btn_rotate = QPushButton("↻")

        for btn in [self.btn_front, self.btn_back, self.btn_rotate]:
            btn.setFixedSize(55, 28)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #16213e;
                    border: 1px solid #0f3460;
                    border-radius: 4px;
                    color: #fff;
                    font-size: 11px;
                }
                QPushButton:hover {
                    background-color: #1a5090;
                }
            """)

        self.btn_rotate.setFixedSize(30, 28)

        header_layout.addWidget(self.btn_front)
        header_layout.addWidget(self.btn_back)
        header_layout.addWidget(self.btn_rotate)

        layout.addWidget(header)

        # WebEngine view for 3D model (shown by default now)
        self.web_view = QWebEngineView()
        self.web_view.setStyleSheet("""
            background-color: #0f0f23;
            border: 1px solid #0f3460;
            border-radius: 6px;
        """)
        layout.addWidget(self.web_view, 1)

        # Point info label (shown when points are highlighted)
        self.info_label = QLabel("")
        self.info_label.setStyleSheet("""
            background-color: #00d9ff;
            color: #000;
            padding: 6px 10px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: bold;
        """)
        self.info_label.setVisible(False)
        layout.addWidget(self.info_label)

        # Connect signals
        self.btn_front.clicked.connect(lambda: self.set_view("front"))
        self.btn_back.clicked.connect(lambda: self.set_view("back"))
        self.btn_rotate.clicked.connect(self.start_rotation)

    def _auto_load_model(self):
        """Auto-load 3D model on startup"""
        self.load_model()

    def load_model(self):
        """Load the 3D model from the 3dweb folder"""
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(base_path, "..", "3dweb", "src", "acu.html")
        model_path = os.path.normpath(model_path)

        if os.path.exists(model_path):
            url = QUrl.fromLocalFile(model_path)
            url.setQuery("embedded=true&demo=true&lang=es")
            self.web_view.setUrl(url)
            self.model_loaded = True
        else:
            self.web_view.setHtml("""
                <html>
                <body style="background:#0f0f23;display:flex;align-items:center;justify-content:center;height:100vh;margin:0;">
                    <div style="text-align:center;">
                        <div style="font-size:80px;margin-bottom:20px;">🧍</div>
                        <h2 style="color:#00d9ff;margin:0;">Modelo 3D</h2>
                        <p style="color:#666;font-size:12px;">Archivo no encontrado</p>
                    </div>
                </body>
                </html>
            """)
            self.model_loaded = False

    def set_view(self, view: str):
        """Set camera view (front/back)"""
        js_code = f"""
        if (typeof tcmManager !== 'undefined') {{
            tcmManager.flyToFullBody('{view}');
        }}
        """
        self.web_view.page().runJavaScript(js_code)

    def start_rotation(self):
        """Start auto rotation"""
        js_code = """
        if (typeof tcmManager !== 'undefined') {
            tcmManager.startAutoTour();
        }
        """
        self.web_view.page().runJavaScript(js_code)

    def apply_diagnosis_points(self, primary: List[str], secondary: List[str], tertiary: List[str]):
        """
        Apply 3-level acupuncture points to the 3D model
        - primary: red highlights
        - secondary: orange highlights
        - tertiary: yellow highlights
        """
        self.highlighted_points = {
            'primary': primary,
            'secondary': secondary,
            'tertiary': tertiary
        }

        # Clear existing highlights first
        self.clear_highlights()

        # Apply each level with color
        if primary:
            self._set_active_points('primary', primary)
        if secondary:
            self._set_active_points('secondary', secondary)
        if tertiary:
            self._set_active_points('tertiary', tertiary)

        # Update info label
        all_codes = primary + secondary + tertiary
        if all_codes:
            self.info_label.setText(f"P: {', '.join(primary)}  |  S: {', '.join(secondary)}  |  T: {', '.join(tertiary)}")
            self.info_label.setVisible(True)
        else:
            self.info_label.setVisible(False)

    def _set_active_points(self, level: str, point_codes: List[str]):
        """Set active points for a specific level using the JS API"""
        if not point_codes:
            return

        points_json = json.dumps(point_codes)
        js_code = f"""
        if (typeof tcmManager !== 'undefined' && typeof tcmManager.setActivePoints === 'function') {{
            tcmManager.setActivePoints('{level}', {points_json});
        }} else if (typeof tcmManager !== 'undefined' && typeof tcmManager.highlightPoints === 'function') {{
            // Fallback to old API
            tcmManager.highlightPoints({points_json});
        }}
        """
        self.web_view.page().runJavaScript(js_code)

    def highlight_points(self, point_codes: List[str]):
        """Legacy method - highlight all points at once"""
        self.apply_diagnosis_points(point_codes[:3], point_codes[3:5], point_codes[5:])

    def clear_highlights(self):
        """Clear all highlighted points"""
        self.highlighted_points = {}
        js_code = """
        if (typeof tcmManager !== 'undefined') {
            if (typeof tcmManager.clearHighlights === 'function') {
                tcmManager.clearHighlights();
            }
        }
        """
        self.web_view.page().runJavaScript(js_code)
        self.info_label.setVisible(False)

    def fly_to_point(self, point_code: str):
        """Fly camera to a specific point"""
        js_code = f"""
        if (typeof tcmManager !== 'undefined') {{
            tcmManager.flyToPoint('{point_code}');
        }}
        """
        self.web_view.page().runJavaScript(js_code)
