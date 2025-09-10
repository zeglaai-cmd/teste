"""
Gerenciamento de configurações da aplicação
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass, asdict

@dataclass
class AISettings:
    """Configurações de IA"""
    base_url: str = "http://localhost:8080/v1"
    model: str = "mistral-7b"
    api_key: str = "local"
    temperature: float = 0.7
    max_tokens: int = 1000

@dataclass
class UISettings:
    """Configurações de interface"""
    theme: str = "light"
    language: str = "pt_BR"
    auto_save: bool = True
    window_geometry: Optional[str] = None

@dataclass
class LoggingSettings:
    """Configurações de logging"""
    level: str = "INFO"
    max_files: int = 10
    max_size_mb: int = 50

class Settings:
    """Gerenciador de configurações"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.config_dir = Path.home() / ".rpa_studio"
        self.config_file = self.config_dir / "settings.json"
        
        # Configurações padrão
        self.ai = AISettings()
        self.ui = UISettings()
        self.logging = LoggingSettings()
        
        # Criar diretório de configurações
        self.config_dir.mkdir(exist_ok=True)
        
        # Carregar configurações
        self.load()
    
    def load(self):
        """Carregar configurações do arquivo"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Atualizar configurações
                if 'ai' in data:
                    self.ai = AISettings(**data['ai'])
                if 'ui' in data:
                    self.ui = UISettings(**data['ui'])
                if 'logging' in data:
                    self.logging = LoggingSettings(**data['logging'])
                
                self.logger.info("⚙️ Configurações carregadas")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar configurações: {e}")
    
    def save(self):
        """Salvar configurações no arquivo"""
        try:
            data = {
                'ai': asdict(self.ai),
                'ui': asdict(self.ui),
                'logging': asdict(self.logging)
            }
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info("💾 Configurações salvas")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar configurações: {e}")
    
    def get_theme(self) -> str:
        """Obter tema atual"""
        return self.ui.theme
    
    def set_theme(self, theme: str):
        """Definir tema"""
        self.ui.theme = theme
        self.save()