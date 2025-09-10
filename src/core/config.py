"""
Sistema de Configuração Centralizado com Validação

Sistema baseado em Pydantic com:
- Validação automática
- Configuração por arquivo e variáveis de ambiente
- Configurações por ambiente (dev/prod)
- Validação de tipos
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict, Any, List
from enum import Enum

from pydantic import BaseSettings, BaseModel, validator, Field
from dotenv import load_dotenv

# Carregar .env automaticamente
load_dotenv()


class Environment(str, Enum):
    """Ambientes suportados"""
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"


class LogLevel(str, Enum):
    """Níveis de log"""
    DEBUG = "DEBUG"
    INFO = "INFO" 
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class DatabaseType(str, Enum):
    """Tipos de banco de dados"""
    SQLITE = "sqlite"
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQL_SERVER = "sqlserver"


class AIProvider(str, Enum):
    """Provedores de IA"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LOCAL = "local"
    AZURE = "azure"


class Theme(str, Enum):
    """Temas da interface"""
    LIGHT = "light"
    DARK = "dark"
    AUTO = "auto"


class Language(str, Enum):
    """Idiomas suportados"""
    PT_BR = "pt_br"
    EN_US = "en_us"
    ES_ES = "es_es"


# === MODELOS DE CONFIGURAÇÃO ===

class PathConfig(BaseModel):
    """Configurações de caminhos"""
    data_dir: Path = Path("data")
    assets_dir: Path = Path("data/assets")
    logs_dir: Path = Path("logs")
    workflows_dir: Path = Path("data/workflows")
    temp_dir: Path = Path("data/temp")
    
    def __init__(self, **data):
        super().__init__(**data)
        # Criar diretórios automaticamente
        for path in [self.data_dir, self.assets_dir, self.logs_dir, 
                     self.workflows_dir, self.temp_dir]:
            path.mkdir(parents=True, exist_ok=True)


class LoggingConfig(BaseModel):
    """Configurações de logging"""
    level: LogLevel = LogLevel.INFO
    log_to_file: bool = True
    log_to_console: bool = True
    structured_logs: bool = True
    max_file_size: str = "10MB"
    backup_count: int = 5
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    @validator('max_file_size')
    def validate_file_size(cls, v):
        """Validar formato do tamanho do arquivo"""
        if not v.endswith(('B', 'KB', 'MB', 'GB')):
            raise ValueError('Tamanho deve terminar com B, KB, MB ou GB')
        return v


class DatabaseConfig(BaseModel):
    """Configurações de banco de dados"""
    type: DatabaseType = DatabaseType.SQLITE
    url: str = "sqlite:///data/rpa_studio.db"
    pool_size: int = 5
    max_overflow: int = 10
    echo: bool = False
    
    @validator('url')
    def validate_url(cls, v, values):
        """Validar URL do banco baseado no tipo"""
        db_type = values.get('type', DatabaseType.SQLITE)
        
        if db_type == DatabaseType.SQLITE and not (v.startswith('sqlite://') or v.endswith('.db')):
            raise ValueError('URL SQLite deve começar com sqlite:// ou terminar com .db')
        elif db_type == DatabaseType.POSTGRESQL and not v.startswith('postgresql://'):
            raise ValueError('URL PostgreSQL deve começar com postgresql://')
        elif db_type == DatabaseType.MYSQL and not v.startswith('mysql://'):
            raise ValueError('URL MySQL deve começar com mysql://')
        elif db_type == DatabaseType.SQL_SERVER and not v.startswith('mssql://'):
            raise ValueError('URL SQL Server deve começar com mssql://')
        
        return v


class AIConfig(BaseModel):
    """Configurações de IA"""
    default_provider: AIProvider = AIProvider.LOCAL
    temperature: float = Field(default=0.7, ge=0.0, le=1.0)
    max_tokens: int = Field(default=2000, ge=1, le=100000)
    timeout: int = Field(default=120, ge=1)
    
    # Chaves de API (do .env ou arquivo de configuração)
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    azure_api_key: Optional[str] = None
    
    # Configurações específicas por provider
    openai_model: str = "gpt-3.5-turbo"
    anthropic_model: str = "claude-3-sonnet-20240229"
    local_base_url: str = "http://localhost:8080/v1"
    local_model: str = "mistral-7b"


class UIConfig(BaseModel):
    """Configurações da interface"""
    theme: Theme = Theme.LIGHT
    language: Language = Language.PT_BR
    auto_save: bool = True
    auto_save_interval: int = Field(default=30, ge=10)  # segundos
    window_geometry: Optional[str] = None
    show_toolbar: bool = True
    show_activity_panel: bool = True
    show_properties_panel: bool = True
    canvas_grid_size: int = Field(default=20, ge=10, le=50)
    
    @validator('window_geometry')
    def validate_geometry(cls, v):
        """Validar formato da geometria da janela"""
        if v and not v.count('x') == 3:  # formato: widthxheight+x+y
            raise ValueError('Geometria deve estar no formato: widthxheight+x+y')
        return v


class SecurityConfig(BaseModel):
    """Configurações de segurança"""
    encrypt_credentials: bool = True
    session_timeout: int = Field(default=3600, ge=300)  # segundos
    max_login_attempts: int = Field(default=5, ge=1)
    password_min_length: int = Field(default=8, ge=6)
    require_password_complexity: bool = True
    
    # Chave de criptografia (gerada automaticamente se não especificada)
    encryption_key: Optional[str] = None


class PerformanceConfig(BaseModel):
    """Configurações de performance"""
    max_workers: int = Field(default=4, ge=1, le=32)
    activity_timeout: int = Field(default=300, ge=1)  # segundos
    workflow_timeout: int = Field(default=3600, ge=60)  # segundos
    cache_ttl: int = Field(default=300, ge=0)  # segundos
    
    # Limites de recursos
    max_memory_mb: int = Field(default=1024, ge=256)
    max_file_size_mb: int = Field(default=100, ge=1)
    max_activities_per_workflow: int = Field(default=1000, ge=10)


class IntegrationConfig(BaseModel):
    """Configurações de integrações"""
    # Timeouts para diferentes tipos de integração
    http_timeout: int = Field(default=60, ge=1)
    database_timeout: int = Field(default=30, ge=1)
    ai_timeout: int = Field(default=120, ge=1)
    
    # Retry configurations
    max_retries: int = Field(default=3, ge=0, le=10)
    retry_delay: float = Field(default=1.0, ge=0.1, le=60.0)
    
    # Configurações específicas
    selenium_implicit_wait: int = Field(default=10, ge=1)
    selenium_page_load_timeout: int = Field(default=30, ge=5)


class MonitoringConfig(BaseModel):
    """Configurações de monitoramento"""
    enable_metrics: bool = True
    metrics_port: int = Field(default=9090, ge=1024, le=65535)
    health_check_interval: int = Field(default=30, ge=5)  # segundos
    
    # Alertas
    enable_email_alerts: bool = False
    alert_email: Optional[str] = None
    error_threshold: int = Field(default=5, ge=1)  # erros por minuto


# === CONFIGURAÇÃO PRINCIPAL ===

class Settings(BaseSettings):
    """Configurações principais do RPA Studio"""
    
    # === INFORMAÇÕES BÁSICAS ===
    app_name: str = "RPA Studio"
    app_version: str = "2.0.0"
    app_description: str = "Plataforma RPA profissional"
    
    # === AMBIENTE ===
    environment: Environment = Environment.DEVELOPMENT
    debug: bool = Field(default_factory=lambda: os.getenv('DEBUG', 'false').lower() == 'true')
    
    # === CONFIGURAÇÕES MODULARES ===
    paths: PathConfig = Field(default_factory=PathConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    ai: AIConfig = Field(default_factory=AIConfig)
    ui: UIConfig = Field(default_factory=UIConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    performance: PerformanceConfig = Field(default_factory=PerformanceConfig)
    integration: IntegrationConfig = Field(default_factory=IntegrationConfig)
    monitoring: MonitoringConfig = Field(default_factory=MonitoringConfig)
    
    # === PROPRIEDADES DERIVADAS ===
    @property
    def is_development(self) -> bool:
        return self.environment == Environment.DEVELOPMENT
    
    @property
    def is_production(self) -> bool:
        return self.environment == Environment.PRODUCTION
    
    @property
    def config_file_path(self) -> Path:
        return self.paths.data_dir / "config.json"
    
    # === VALIDADORES ===
    @validator('environment', pre=True)
    def validate_environment(cls, v):
        if isinstance(v, str):
            return Environment(v.lower())
        return v
    
    # === MÉTODOS ===
    def save_to_file(self, file_path: Optional[Path] = None) -> None:
        """Salvar configurações em arquivo JSON"""
        file_path = file_path or self.config_file_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Serializar configurações (excluindo dados sensíveis)
        config_data = self.dict(exclude={'security': {'encryption_key'}})
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False, default=str)
    
    @classmethod
    def load_from_file(cls, file_path: Optional[Path] = None) -> 'Settings':
        """Carregar configurações de arquivo JSON"""
        file_path = file_path or Path("data/config.json")
        
        if not file_path.exists():
            return cls()
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            
            return cls(**config_data)
        except Exception as e:
            print(f"Erro ao carregar configurações de {file_path}: {e}")
            return cls()
    
    def get_database_url(self) -> str:
        """Obter URL do banco com substituição de variáveis"""
        url = self.database.url
        
        # Substituir variáveis de ambiente
        if "${" in url:
            import re
            variables = re.findall(r'\$\{([^}]+)\}', url)
            for var in variables:
                env_value = os.getenv(var, '')
                url = url.replace(f'${{{var}}}', env_value)
        
        return url
    
    def get_ai_api_key(self, provider: AIProvider = None) -> Optional[str]:
        """Obter chave de API para provedor de IA"""
        provider = provider or self.ai.default_provider
        
        key_mapping = {
            AIProvider.OPENAI: self.ai.openai_api_key or os.getenv('OPENAI_API_KEY'),
            AIProvider.ANTHROPIC: self.ai.anthropic_api_key or os.getenv('ANTHROPIC_API_KEY'),
            AIProvider.AZURE: self.ai.azure_api_key or os.getenv('AZURE_API_KEY'),
            AIProvider.LOCAL: None
        }
        
        return key_mapping.get(provider)
    
    def update_config(self, **kwargs) -> None:
        """Atualizar configurações dinamicamente"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
    
    def validate_all(self) -> Dict[str, Any]:
        """Validar todas as configurações e retornar relatório"""
        validation_report = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'summary': {}
        }
        
        try:
            # Validar configurações básicas
            self.dict()  # Isso força a validação do Pydantic
            
            # Validações customizadas
            if self.ai.default_provider != AIProvider.LOCAL:
                api_key = self.get_ai_api_key(self.ai.default_provider)
                if not api_key:
                    validation_report['warnings'].append(
                        f"Chave de API não configurada para {self.ai.default_provider.value}"
                    )
            
            # Validar paths
            try:
                for path in [self.paths.data_dir, self.paths.logs_dir]:
                    path.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                validation_report['errors'].append(f"Erro ao criar diretórios: {e}")
            
            # Resumo
            validation_report['summary'] = {
                'environment': self.environment.value,
                'debug': self.debug,
                'database_type': self.database.type.value,
                'ai_provider': self.ai.default_provider.value,
                'theme': self.ui.theme.value,
                'language': self.ui.language.value
            }
            
        except Exception as e:
            validation_report['valid'] = False
            validation_report['errors'].append(f"Erro de validação: {e}")
        
        return validation_report
    
    # === CONFIGURAÇÃO PYDANTIC ===
    class Config:
        env_file = ".env"
        env_prefix = "RPA_"
        case_sensitive = False
        use_enum_values = True
        
        # Configurações específicas para cada módulo
        env_nested_delimiter = "__"


# === FACTORY FUNCTIONS ===

def create_development_config() -> Settings:
    """Criar configuração para desenvolvimento"""
    return Settings(
        environment=Environment.DEVELOPMENT,
        debug=True,
        logging=LoggingConfig(
            level=LogLevel.DEBUG,
            structured_logs=True
        ),
        database=DatabaseConfig(
            type=DatabaseType.SQLITE,
            url="sqlite:///data/dev_rpa_studio.db",
            echo=True
        ),
        ui=UIConfig(
            theme=Theme.LIGHT,
            auto_save_interval=10
        )
    )


def create_production_config() -> Settings:
    """Criar configuração para produção"""
    return Settings(
        environment=Environment.PRODUCTION,
        debug=False,
        logging=LoggingConfig(
            level=LogLevel.INFO,
            structured_logs=True,
            log_to_console=False
        ),
        security=SecurityConfig(
            session_timeout=1800,  # 30 minutos
            max_login_attempts=3
        ),
        performance=PerformanceConfig(
            max_workers=8,
            activity_timeout=600
        )
    )


def create_testing_config() -> Settings:
    """Criar configuração para testes"""
    return Settings(
        environment=Environment.TESTING,
        debug=True,
        database=DatabaseConfig(
            type=DatabaseType.SQLITE,
            url="sqlite:///:memory:",
            echo=False
        ),
        logging=LoggingConfig(
            level=LogLevel.WARNING,
            log_to_file=False
        )
    )


# === INSTÂNCIA GLOBAL ===

def get_settings() -> Settings:
    """Obter configurações globais"""
    # Tentar carregar de arquivo primeiro
    config_file = Path("data/config.json")
    if config_file.exists():
        return Settings.load_from_file(config_file)
    
    # Configuração baseada no ambiente
    env = os.getenv('RPA_ENVIRONMENT', 'development').lower()
    
    if env == 'production':
        return create_production_config()
    elif env == 'testing':
        return create_testing_config()
    else:
        return create_development_config()


# Instância global
settings = get_settings()


# === UTILITÁRIOS ===

def print_config_summary():
    """Imprimir resumo da configuração atual"""
    report = settings.validate_all()
    
    print(f"🔧 RPA Studio v{settings.app_version}")
    print(f"📍 Ambiente: {settings.environment.value}")
    print(f"🐛 Debug: {settings.debug}")
    print(f"🗄️ Banco: {settings.database.type.value}")
    print(f"🤖 IA: {settings.ai.default_provider.value}")
    print(f"🎨 Tema: {settings.ui.theme.value}")
    print(f"🌐 Idioma: {settings.ui.language.value}")
    
    if report['errors']:
        print(f"❌ Erros: {len(report['errors'])}")
        for error in report['errors']:
            print(f"  • {error}")
    
    if report['warnings']:
        print(f"⚠️ Avisos: {len(report['warnings'])}")
        for warning in report['warnings']:
            print(f"  • {warning}")
    
    print(f"✅ Configuração {'válida' if report['valid'] else 'inválida'}")


if __name__ == "__main__":
    print_config_summary()