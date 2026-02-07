"""
설정 관리 모듈
Configuration management for Patient App
"""

import os
import json
from pathlib import Path


class Config:
    """Application configuration manager"""

    CONFIG_FILE = "patient_config.json"

    def __init__(self):
        self.config_path = Path(__file__).parent.parent / self.CONFIG_FILE
        self._config = self._load_config()

    def _load_config(self) -> dict:
        """Load configuration from file"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def save(self):
        """Save configuration to file"""
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)

    @property
    def supabase_url(self) -> str:
        return self._config.get('supabase_url', os.getenv('SUPABASE_URL', ''))

    @supabase_url.setter
    def supabase_url(self, value: str):
        self._config['supabase_url'] = value

    @property
    def supabase_anon_key(self) -> str:
        return self._config.get('supabase_anon_key', os.getenv('SUPABASE_ANON_KEY', ''))

    @supabase_anon_key.setter
    def supabase_anon_key(self, value: str):
        self._config['supabase_anon_key'] = value

    @property
    def anthropic_api_key(self) -> str:
        return self._config.get('anthropic_api_key', os.getenv('ANTHROPIC_API_KEY', ''))

    @anthropic_api_key.setter
    def anthropic_api_key(self, value: str):
        self._config['anthropic_api_key'] = value

    @property
    def clinic_id(self) -> str:
        """Clinic identifier for this installation"""
        return self._config.get('clinic_id', 'puebla_main')

    @clinic_id.setter
    def clinic_id(self, value: str):
        self._config['clinic_id'] = value
