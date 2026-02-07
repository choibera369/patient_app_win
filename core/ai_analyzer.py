"""
AI 분석 모듈 - Claude API
AI Analysis for comprehensive patient data → TCM diagnosis + prescription
Inputs: Survey + Xiaomi Scale (10 data) + Blood Pressure + NLS
Outputs: Analysis (left panel) + Prescription (right panel)
"""

from typing import Dict, Any, Optional
import json


class AIAnalyzer:
    """AI analyzer using Claude for comprehensive TCM analysis"""

    def __init__(self):
        self.client = None
        self.is_configured = False

    def configure(self, api_key: str) -> bool:
        """Configure Anthropic Claude API"""
        try:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=api_key)
            self.is_configured = True
            return True
        except Exception as e:
            print(f"AI configuration error: {e}")
            self.is_configured = False
            return False

    def analyze_patient(self, patient_data: Dict[str, Any],
                        measurements: Dict[str, Any],
                        nls_results: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Comprehensive analysis of all patient data.

        Args:
            patient_data: Survey data from sveltepwa (15 fields)
            measurements: Xiaomi Scale 2 (10 data) + iHealth BP
            nls_results: NLS bioresonance analysis results

        Returns:
            {
                "analisis": {
                    "resumen_general": "...",
                    "patron_mtc": "...",
                    "evaluacion_dolor": "...",
                    "evaluacion_corporal": "...",
                    "evaluacion_organos": "...",
                    "hallazgos": ["...", "..."]
                },
                "prescripcion": {
                    "acupuntura": {
                        "primary": [{"code":"ST36","name":"Zusanli","description":"..."}],
                        "secondary": [...],
                        "tertiary": [...]
                    },
                    "moxibustion": [{"point":"ST36","technique":"...","duration":"..."}],
                    "fitoterapia": {"nombre":"...","ingredientes":[...],"descripcion":"..."}
                },
                "precauciones": ["..."],
                "nivel_urgencia": "bajo/medio/alto"
            }
        """
        if not self.is_configured or not self.client:
            return self._get_fallback_analysis(patient_data, measurements, nls_results)

        try:
            prompt = self._build_prompt(patient_data, measurements, nls_results)
            response = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=6000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            result_text = response.content[0].text

            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0]
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0]

            return json.loads(result_text.strip())

        except Exception as e:
            print(f"AI analysis error: {e}")
            return self._get_fallback_analysis(patient_data, measurements, nls_results)

    def _build_prompt(self, patient_data: Dict[str, Any],
                      measurements: Dict[str, Any],
                      nls_results: Dict[str, Any]) -> str:
        """Build comprehensive prompt with ALL patient data"""

        prompt = """Eres un experto en Medicina Tradicional China (MTC) con especialización en acupuntura, moxibustión y fitoterapia.
Analiza TODOS los datos del paciente a continuación y genera un diagnóstico integral + prescripción de MTC.

=== DATOS DE LA ENCUESTA DEL PACIENTE ===
"""
        if patient_data:
            prompt += f"""
- Nombre: {patient_data.get('nombre', 'No disponible')}
- Edad: {self._calculate_age(patient_data.get('fecha_nacimiento'))} años
- Altura: {patient_data.get('altura', 'N/A')} cm
- Tipo de sangre: {patient_data.get('tipo_sangre', 'N/A')}{patient_data.get('factor_rh', '')}
- Horario del dolor: {patient_data.get('horario_dolor', 'N/A')}
- Inicio del dolor: {patient_data.get('inicio_dolor', 'N/A')}
- Intensidad del dolor (1-10): {patient_data.get('intensidad_dolor', 'N/A')}
- Enfermedades preexistentes: {patient_data.get('enfermedades_preexistentes', 'Ninguna')}
- Alergias: {patient_data.get('alergias', 'Ninguna')}
- Historial familiar: {patient_data.get('historial_familiar', 'No reportado')}
- Medicamentos actuales: {patient_data.get('medicamentos_actuales', 'Ninguno')}
- Dispositivos implantados: {patient_data.get('dispositivos_implantados', 'Ninguno')}
"""

        # NOTE: Weight/scale and blood pressure data are intentionally excluded.
        # Puebla is at 2,100m altitude — BP readings are unreliable compared to
        # sea-level standards and would alarm patients unnecessarily.

        if nls_results:
            prompt += f"""
=== RESULTADOS DEL ANÁLISIS NLS (Biorresonancia) ===
- Fecha: {nls_results.get('created_at', 'N/A')}
- Imágenes analizadas: {nls_results.get('image_count', 'N/A')}
- Resultados: {nls_results.get('analysis_text', 'Sin datos')}
"""
            if nls_results.get('organ_scores'):
                prompt += f"- Puntuaciones de órganos: {json.dumps(nls_results.get('organ_scores', {}), ensure_ascii=False)}\n"
            if nls_results.get('findings'):
                prompt += f"- Hallazgos: {json.dumps(nls_results.get('findings', []), ensure_ascii=False)}\n"

        prompt += """
=== INSTRUCCIONES ===
CONTEXTO: Clínica en Puebla, México (altitud 2,100m). Los niveles NLS 2 y 3 son muy comunes a esta altitud y NO deben mencionarse. Solo analizar niveles 4 y 5.

NO analizar datos de presión arterial ni peso/composición corporal — a esta altitud los valores estándar no aplican y asustan innecesariamente al paciente.

El análisis debe ser FÁCIL DE ENTENDER para el paciente. Usar lenguaje sencillo, sin jerga médica. Explicar como si hablaras con un amigo.

Incluir recomendaciones de ALIMENTOS (disponibles en México) y HÁBITOS DIARIOS sencillos.

Genera un JSON con DOS partes: (1) ANÁLISIS integral y (2) PRESCRIPCIÓN de MTC.
Cada campo en español debe tener un campo gemelo con sufijo "_kr" en coreano (한국어).

Responde SOLO en formato JSON válido:

{
    "analisis": {
        "resumen_general": "Resumen sencillo del estado del paciente (que el paciente entienda)",
        "resumen_general_kr": "환자 상태 요약 (한국어 2-3문장)",
        "patron_mtc": "Diagnóstico MTC en lenguaje sencillo",
        "patron_mtc_kr": "한의학 진단: 변증 패턴 (예: 비기허, 어혈 등)",
        "evaluacion_dolor": "Explicación sencilla del dolor y qué puede estar causándolo",
        "evaluacion_dolor_kr": "통증 분석 (한국어)",
        "evaluacion_organos": "Explicación sencilla de los órganos con nivel 4-5 en NLS y por qué pueden estar así",
        "evaluacion_organos_kr": "장기 분석: NLS 레벨 4-5 결과 (한국어)",
        "alimentacion": "Alimentos recomendados (fáciles de encontrar en México) y alimentos a evitar",
        "alimentacion_kr": "추천 음식 및 피해야 할 음식 (한국어)",
        "habitos_diarios": "Hábitos sencillos del día a día para mejorar (dormir, caminar, agua, etc.)",
        "habitos_diarios_kr": "일상 생활 습관 개선 (한국어)",
        "hallazgos": ["Hallazgo 1 en lenguaje sencillo", "Hallazgo 2"],
        "hallazgos_kr": ["주요 소견 1 (한국어)", "주요 소견 2 (한국어)"]
    },
    "prescripcion": {
        "acupuntura": {
            "primary": [
                {"code": "CODIGO", "name": "NombreDelPunto", "description": "Razón y efecto esperado", "description_kr": "이유 및 기대 효과 (한국어)"}
            ],
            "secondary": [
                {"code": "CODIGO", "name": "NombreDelPunto", "description": "Razón y efecto esperado", "description_kr": "이유 및 기대 효과 (한국어)"}
            ],
            "tertiary": [
                {"code": "CODIGO", "name": "NombreDelPunto", "description": "Razón y efecto esperado", "description_kr": "이유 및 기대 효과 (한국어)"}
            ]
        },
        "moxibustion": [
            {"point": "CODIGO", "technique": "Técnica", "duration": "Duración", "technique_kr": "시술 방법 (한국어)"}
        ],
        "fitoterapia": {
            "nombre": "Nombre de la fórmula herbal clásica",
            "nombre_kr": "처방명 (한국어, 예: 사군자탕)",
            "ingredientes": ["Hierba1 (dosis)", "Hierba2 (dosis)"],
            "ingredientes_kr": ["약재1 (용량) 한국어", "약재2 (용량) 한국어"],
            "descripcion": "Explicación del efecto de la fórmula",
            "descripcion_kr": "처방 효능 설명 (한국어)"
        }
    },
    "precauciones": ["Precaución 1", "Precaución 2"],
    "precauciones_kr": ["주의사항 1 (한국어)", "주의사항 2 (한국어)"],
    "nivel_urgencia": "bajo/medio/alto"
}

REGLAS:
1. NO mencionar presión arterial ni peso/composición corporal en el análisis
2. NLS: Solo mencionar órganos con nivel 4 o 5. Niveles 2-3 son normales en altitud alta
3. Lenguaje SENCILLO — el paciente debe entender todo sin ser médico
4. Incluir alimentos específicos de México (papaya, nopal, Jamaica, manzanilla, etc.)
5. Hábitos diarios: consejos prácticos y fáciles de seguir
6. Primary: 2-3 puntos principales de acupuntura
7. Secondary: 2-3 puntos de apoyo
8. Tertiary: 1-2 puntos complementarios
9. Códigos estándar: ST36, LI4, BL23, GV4, SP6, etc.
10. Campos principales en español, campos _kr en coreano (한국어) - ambos OBLIGATORIOS
"""
        return prompt

    def _calculate_age(self, fecha_nacimiento) -> int:
        if not fecha_nacimiento:
            return 0
        try:
            from datetime import date
            if isinstance(fecha_nacimiento, str):
                from datetime import datetime
                fecha_nacimiento = datetime.fromisoformat(fecha_nacimiento.replace('Z', '+00:00')).date()
            today = date.today()
            age = today.year - fecha_nacimiento.year
            if (today.month, today.day) < (fecha_nacimiento.month, fecha_nacimiento.day):
                age -= 1
            return age
        except:
            return 0

    def _get_fallback_analysis(self, patient_data: Dict[str, Any],
                               measurements: Dict[str, Any],
                               nls_results: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback analysis when AI is not available"""
        precauciones = []
        urgencia = "bajo"

        # Build analysis from available data
        resumen = "Paciente requiere evaluacion integral."
        eval_dolor = "Sin datos de dolor disponibles."
        eval_corporal = "Sin mediciones corporales disponibles."
        eval_organos = "Sin datos NLS disponibles."
        hallazgos = []

        if patient_data:
            intensidad = patient_data.get('intensidad_dolor', 0)
            if intensidad and int(intensidad) >= 7:
                urgencia = "medio"
                eval_dolor = f"Dolor de intensidad {intensidad}/10 - requiere atencion prioritaria."
                hallazgos.append(f"Dolor intenso ({intensidad}/10)")
                precauciones.append("Dolor intenso - monitorear durante tratamiento")

            horario = patient_data.get('horario_dolor', '')
            if horario:
                eval_dolor += f" Horario: {horario}."

            enfermedades = patient_data.get('enfermedades_preexistentes', '').lower()
            if 'diabetes' in enfermedades:
                precauciones.append("Diabetes: usar agujas finas, vigilar sangrado")
                hallazgos.append("Diabetes - considerar tonificacion de Bazo")

            if 'hipertension' in enfermedades or 'hipertensión' in enfermedades:
                precauciones.append("Hipertension: tratamiento suave, monitorear PA")
                hallazgos.append("Hipertension - sedar Higado, regular Qi")

            dispositivos = patient_data.get('dispositivos_implantados', '').lower()
            if 'marcapasos' in dispositivos:
                precauciones.append("Marcapasos: NO electroacupuntura")
                urgencia = "alto"

        # Weight/BP analysis intentionally skipped (Puebla high altitude)

        if nls_results and nls_results.get('analysis_text'):
            eval_organos = f"NLS: {nls_results['analysis_text'][:200]}"

        if not hallazgos:
            hallazgos = ["Sin hallazgos criticos detectados"]

        if not precauciones:
            precauciones = [
                "Sin contraindicaciones especiales",
                "Mantener hidratacion despues del tratamiento"
            ]

        return {
            "analisis": {
                "resumen_general": resumen,
                "resumen_general_kr": "환자의 종합적 평가가 필요합니다.",
                "patron_mtc": "Deficiencia de Qi general con posible Estancamiento de Sangre - requiere evaluacion presencial",
                "patron_mtc_kr": "기허(氣虛) 및 어혈(瘀血) 가능성 - 대면 진찰 필요",
                "evaluacion_dolor": eval_dolor,
                "evaluacion_dolor_kr": "통증 데이터 없음." if eval_dolor == "Sin datos de dolor disponibles." else "통증 분석 결과 확인 필요.",
                "evaluacion_corporal": eval_corporal,
                "evaluacion_corporal_kr": "체성분 데이터 없음." if eval_corporal == "Sin mediciones corporales disponibles." else "체성분 분석 결과 확인 필요.",
                "evaluacion_organos": eval_organos,
                "evaluacion_organos_kr": "NLS 데이터 없음." if eval_organos == "Sin datos NLS disponibles." else "장기 분석 결과 확인 필요.",
                "hallazgos": hallazgos,
                "hallazgos_kr": ["주요 소견 없음"] if hallazgos == ["Sin hallazgos criticos detectados"] else ["소견 확인 필요"]
            },
            "prescripcion": {
                "acupuntura": {
                    "primary": [
                        {"code": "ST36", "name": "Zusanli", "description": "Tonifica Qi general y fortalece el sistema digestivo", "description_kr": "족삼리 - 기를 보하고 소화기를 강화"},
                        {"code": "LI4", "name": "Hegu", "description": "Punto analgesico general, regula circulacion de Qi", "description_kr": "합곡 - 전신 진통, 기의 순환 조절"}
                    ],
                    "secondary": [
                        {"code": "SP6", "name": "Sanyinjiao", "description": "Armoniza los tres Yin del pie", "description_kr": "삼음교 - 족삼음경 조화"},
                        {"code": "LV3", "name": "Taichong", "description": "Regula flujo de Qi del Higado", "description_kr": "태충 - 간기 소통 조절"}
                    ],
                    "tertiary": [
                        {"code": "PC6", "name": "Neiguan", "description": "Calma la mente, regula el pecho", "description_kr": "내관 - 안신, 흉부 조절"}
                    ]
                },
                "moxibustion": [
                    {"point": "ST36", "technique": "Indirecta con moxa en barra", "duration": "10-15 min", "technique_kr": "봉구 간접구"},
                    {"point": "GV4", "technique": "Indirecta con moxa en barra", "duration": "10 min", "technique_kr": "봉구 간접구"}
                ],
                "fitoterapia": {
                    "nombre": "Si Jun Zi Tang (Deccoccion de los Cuatro Caballeros)",
                    "nombre_kr": "사군자탕(四君子湯)",
                    "ingredientes": [
                        "Ren Shen (Ginseng) 9g",
                        "Bai Zhu (Atractylodes) 9g",
                        "Fu Ling (Poria) 9g",
                        "Zhi Gan Cao (Regaliz) 6g"
                    ],
                    "ingredientes_kr": [
                        "인삼(人蔘) 9g",
                        "백출(白朮) 9g",
                        "복령(茯苓) 9g",
                        "자감초(炙甘草) 6g"
                    ],
                    "descripcion": "Formula base para tonificar Qi de Bazo y Estomago. Fortalece digestion y energia general.",
                    "descripcion_kr": "비위(脾胃)의 기(氣)를 보하는 기본 처방. 소화 기능과 전반적 기력을 강화."
                }
            },
            "precauciones": precauciones,
            "precauciones_kr": ["특별한 금기사항 없음", "치료 후 수분 섭취 권장"] if precauciones == ["Sin contraindicaciones especiales", "Mantener hidratacion despues del tratamiento"] else ["주의사항 확인 필요"],
            "nivel_urgencia": urgencia
        }
