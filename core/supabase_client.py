"""
Supabase 클라이언트 모듈
Supabase client for patient data management
"""

from typing import Optional, Dict, Any, List
from datetime import date, datetime


class SupabaseClient:
    """Supabase database client for patient operations"""

    def __init__(self):
        self.client = None
        self.is_configured = False

    def configure(self, url: str, anon_key: str) -> bool:
        """Configure Supabase client with credentials"""
        try:
            from supabase import create_client
            self.client = create_client(url, anon_key)
            self.is_configured = True
            return True
        except Exception as e:
            print(f"Supabase configuration error: {e}")
            self.is_configured = False
            return False

    def get_today_patients(self) -> List[Dict[str, Any]]:
        """Get patients registered today"""
        if not self.is_configured or not self.client:
            return []

        try:
            today = date.today().isoformat()
            result = self.client.table('patients').select(
                'id, nombre, telefono, created_at'
            ).gte('created_at', today).order('created_at', desc=True).execute()
            return result.data or []
        except Exception as e:
            print(f"Error fetching today patients: {e}")
            return []

    def get_recent_patients(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent patients"""
        if not self.is_configured or not self.client:
            return []

        try:
            result = self.client.table('patients').select(
                'id, nombre, telefono, created_at'
            ).order('created_at', desc=True).limit(limit).execute()
            return result.data or []
        except Exception as e:
            print(f"Error fetching recent patients: {e}")
            return []

    def search_patients(self, query: str) -> List[Dict[str, Any]]:
        """Search patients by name or phone"""
        if not self.is_configured or not self.client:
            return []

        try:
            # Search by name (ilike for case-insensitive)
            result = self.client.table('patients').select(
                'id, nombre, telefono, created_at'
            ).or_(f"nombre.ilike.%{query}%,telefono.ilike.%{query}%").limit(20).execute()
            return result.data or []
        except Exception as e:
            print(f"Error searching patients: {e}")
            return []

    def get_patient_full_data(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Get full patient data including survey responses"""
        if not self.is_configured or not self.client:
            return None

        try:
            result = self.client.table('patients').select('*').eq('id', patient_id).execute()
            if result.data and len(result.data) > 0:
                return result.data[0]
            return None
        except Exception as e:
            print(f"Error fetching patient data: {e}")
            return None

    def get_patient_measurements(self, patient_id: str) -> Dict[str, Any]:
        """
        Get latest measurements for a patient.
        Falls back to unlinked (patient_id=null) measurements if none found.
        """
        if not self.is_configured or not self.client:
            return {}

        measurements = {}

        try:
            # Get latest scale measurement (Xiaomi Scale 2) - try patient first, then unlinked
            scale_result = self.client.table('measurements').select('*').eq(
                'patient_id', patient_id
            ).eq('device_type', 'scale').order('measured_at', desc=True).limit(1).execute()

            if not (scale_result.data and len(scale_result.data) > 0):
                scale_result = self.client.table('measurements').select('*').is_(
                    'patient_id', 'null'
                ).eq('device_type', 'scale').order('measured_at', desc=True).limit(1).execute()

            if scale_result.data and len(scale_result.data) > 0:
                scale_data = scale_result.data[0]
                measurements.update({
                    'weight': scale_data.get('weight'),
                    'body_fat': scale_data.get('body_fat'),
                    'muscle_mass': scale_data.get('muscle_mass'),
                    'bmi': scale_data.get('bmi'),
                    'body_water': scale_data.get('body_water'),
                    'bone_mass': scale_data.get('bone_mass'),
                    'visceral_fat': scale_data.get('visceral_fat'),
                    'basal_metabolism': scale_data.get('basal_metabolism'),
                    'protein': scale_data.get('protein'),
                    'body_age': scale_data.get('body_age'),
                    'scale_measured_at': scale_data.get('measured_at')
                })

            # Get latest blood pressure - try patient first, then unlinked
            bp_result = self.client.table('measurements').select('*').eq(
                'patient_id', patient_id
            ).eq('device_type', 'blood_pressure').order('measured_at', desc=True).limit(1).execute()

            if not (bp_result.data and len(bp_result.data) > 0):
                bp_result = self.client.table('measurements').select('*').is_(
                    'patient_id', 'null'
                ).eq('device_type', 'blood_pressure').order('measured_at', desc=True).limit(1).execute()

            if bp_result.data and len(bp_result.data) > 0:
                bp_data = bp_result.data[0]
                measurements.update({
                    'systolic': bp_data.get('systolic'),
                    'diastolic': bp_data.get('diastolic'),
                    'heart_rate': bp_data.get('heart_rate'),
                    'bp_measured_at': bp_data.get('measured_at')
                })

            return measurements

        except Exception as e:
            print(f"Error fetching measurements: {e}")
            return {}

    def save_patient(self, patient_data: Dict[str, Any]) -> Optional[str]:
        """
        Save patient survey data to database
        Returns patient ID if successful, None otherwise
        """
        if not self.is_configured or not self.client:
            print("Supabase not configured")
            return None

        try:
            # Convert date objects to ISO format strings
            data = patient_data.copy()
            if 'fecha_nacimiento' in data and isinstance(data['fecha_nacimiento'], date):
                data['fecha_nacimiento'] = data['fecha_nacimiento'].isoformat()

            result = self.client.table('patients').insert(data).execute()

            if result.data and len(result.data) > 0:
                return result.data[0].get('id')
            return None

        except Exception as e:
            print(f"Error saving patient: {e}")
            return None

    def check_phone_exists(self, telefono: str) -> bool:
        """Check if phone number already exists in database"""
        if not self.is_configured or not self.client:
            return False

        try:
            result = self.client.table('patients').select('id').eq('telefono', telefono).execute()
            return len(result.data) > 0
        except Exception:
            return False

    def get_patient_by_phone(self, telefono: str) -> Optional[Dict[str, Any]]:
        """Get patient data by phone number"""
        if not self.is_configured or not self.client:
            return None

        try:
            result = self.client.table('patients').select('*').eq('telefono', telefono).execute()
            if result.data and len(result.data) > 0:
                return result.data[0]
            return None
        except Exception:
            return None

    def get_latest_patient(self) -> Optional[Dict[str, Any]]:
        """Get the most recently created patient"""
        if not self.is_configured or not self.client:
            return None

        try:
            result = self.client.table('patients').select('*').order(
                'created_at', desc=True
            ).limit(1).execute()
            if result.data and len(result.data) > 0:
                return result.data[0]
            return None
        except Exception as e:
            print(f"Error fetching latest patient: {e}")
            return None

    def save_ai_analysis(self, patient_id: str, analysis_result: Dict[str, Any]) -> Optional[str]:
        """Save AI analysis result to ai_analyses table"""
        if not self.is_configured or not self.client:
            print("Supabase not configured - cannot save analysis")
            return None

        try:
            data = {
                'patient_id': patient_id,
                'analysis_data': analysis_result,
                'nivel_urgencia': analysis_result.get('nivel_urgencia', 'bajo')
            }
            result = self.client.table('ai_analyses').insert(data).execute()
            if result.data and len(result.data) > 0:
                return result.data[0].get('id')
            return None
        except Exception as e:
            print(f"Error saving AI analysis: {e}")
            return None

    def get_patient_nls_results(self, patient_id: str) -> Optional[Dict[str, Any]]:
        """Get NLS analysis results for a patient"""
        if not self.is_configured or not self.client:
            return None

        try:
            result = self.client.table('nls_results').select('*').eq(
                'patient_id', patient_id
            ).order('created_at', desc=True).limit(1).execute()
            if result.data and len(result.data) > 0:
                return result.data[0]
            return None
        except Exception as e:
            print(f"Error fetching NLS results: {e}")
            return None
