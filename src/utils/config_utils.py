"""
Config Utils - Utilitários de configuração com logs
Arquivo: src/utils/config_utils.py
"""

import os
import logging
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import configparser
from dataclasses import dataclass

@dataclass
class ConfigValue:
    """Representa um valor de configuração com metadados"""
    value: Any
    source: str  # 'env', 'file', 'default'
    description: str = ""
    is_sensitive: bool = False

class ConfigManager:
    """Gerenciador de configurações com múltiplas fontes"""
    
    def __init__(self, config_file: Optional[Union[str, Path]] = None):
        self.logger = logging.getLogger("config_manager")
        self.logger.info("⚙️ Config Manager inicializado")
        
        # Dicionário de configurações carregadas
        self.config: Dict[str, ConfigValue] = {}
        
        # Arquivo de configuração
        self.config_file = Path(config_file) if config_file else None
        
        # Carregar .env se existir
        self._load_env_file()
        
        # Carregar arquivo de config se especificado
        if self.config_file:
            self._load_config_file()
    
    def _load_env_file(self, env_file: str = '.env'):
        """Carregar variáveis do arquivo .env"""
        
        env_path = Path(env_file)
        
        if not env_path.exists():
            self.logger.debug(f"📁 Arquivo .env não encontrado: {env_path}")
            return
        
        self.logger.info(f"📂 Carregando .env: {env_path}")
        
        try:
            with open(env_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    
                    # Pular linhas vazias e comentários
                    if not line or line.startswith('#'):
                        continue
                    
                    # Parse da linha KEY=VALUE
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        
                        # Remover aspas se existirem
                        if value.startswith('"') and value.endswith('"'):
                            value = value[1:-1]
                        elif value.startswith("'") and value.endswith("'"):
                            value = value[1:-1]
                        
                        # Definir no ambiente
                        os.environ[key] = value
                        
                        # Armazenar na configuração
                        self.config[key.lower()] = ConfigValue(
                            value=value,
                            source='env',
                            description=f"Carregado de .env linha {line_num}"
                        )
            
            self.logger.info(f"✅ {len(self.config)} variáveis carregadas do .env")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar .env: {e}")
    
    def _load_config_file(self):
        """Carregar arquivo de configuração INI"""
        
        if not self.config_file or not self.config_file.exists():
            self.logger.warning(f"⚠️ Arquivo de config não encontrado: {self.config_file}")
            return
        
        self.logger.info(f"📂 Carregando config: {self.config_file}")
        
        try:
            config_parser = configparser.ConfigParser()
            config_parser.read(self.config_file, encoding='utf-8')
            
            # Processar todas as seções
            for section_name in config_parser.sections():
                for key, value in config_parser.items(section_name):
                    full_key = f"{section_name}_{key}".lower()
                    
                    self.config[full_key] = ConfigValue(
                        value=value,
                        source='file',
                        description=f"Seção [{section_name}] do arquivo {self.config_file.name}"
                    )
            
            self.logger.info(f"✅ Arquivo de config carregado")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar config: {e}")
    
    def get(self, key: str, default: Any = None, 
           value_type: type = str, required: bool = False) -> Any:
        """
        Obter valor de configuração
        
        Args:
            key: Chave da configuração
            default: Valor padrão
            value_type: Tipo esperado do valor
            required: Se é obrigatório
        
        Returns:
            Valor da configuração
        """
        
        key_lower = key.lower()
        
        # 1. Tentar variável de ambiente
        env_value = os.environ.get(key.upper())
        if env_value is not None:
            return self._convert_value(env_value, value_type)
        
        # 2. Tentar configuração carregada
        if key_lower in self.config:
            return self._convert_value(self.config[key_lower].value, value_type)
        
        # 3. Usar valor padrão
        if default is not None:
            if key_lower not in self.config:
                self.config[key_lower] = ConfigValue(
                    value=default,
                    source='default',
                    description=f"Valor padrão para {key}"
                )
            return self._convert_value(default, value_type)
        
        # 4. Se é obrigatório, lançar erro
        if required:
            raise ValueError(f"Configuração obrigatória não encontrada: {key}")
        
        return None
    
    def _convert_value(self, value: str, value_type: type) -> Any:
        """Converter valor string para o tipo especificado"""
        
        if value_type == str:
            return str(value)
        elif value_type == int:
            return int(value)
        elif value_type == float:
            return float(value)
        elif value_type == bool:
            return str(value).lower() in ('true', '1', 'yes', 'on')
        elif value_type == list:
            # Dividir por vírgula e limpar espaços
            return [item.strip() for item in str(value).split(',') if item.strip()]
        else:
            return value
    
    def set(self, key: str, value: Any, source: str = 'runtime', 
           description: str = "", is_sensitive: bool = False):
        """Definir valor de configuração"""
        
        key_lower = key.lower()
        
        self.config[key_lower] = ConfigValue(
            value=value,
            source=source,
            description=description,
            is_sensitive=is_sensitive
        )
        
        self.logger.debug(f"⚙️ Configuração definida: {key} = {'***' if is_sensitive else value}")
    
    def get_all(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """Obter todas as configurações"""
        
        result = {}
        
        for key, config_value in self.config.items():
            if config_value.is_sensitive and not include_sensitive:
                result[key] = "***"
            else:
                result[key] = config_value.value
        
        return result
    
    def get_info(self, key: str) -> Optional[ConfigValue]:
        """Obter informações detalhadas de uma configuração"""
        
        key_lower = key.lower()
        return self.config.get(key_lower)
    
    def save_to_file(self, file_path: Union[str, Path], include_sensitive: bool = False):
        """Salvar configurações em arquivo INI"""
        
        file_path = Path(file_path)
        
        self.logger.info(f"💾 Salvando configurações: {file_path}")
        
        try:
            config_parser = configparser.ConfigParser()
            
            # Agrupar por fonte/seção
            sections = {}
            
            for key, config_value in self.config.items():
                if config_value.is_sensitive and not include_sensitive:
                    continue
                
                section = config_value.source or 'general'
                
                if section not in sections:
                    sections[section] = {}
                
                sections[section][key] = str(config_value.value)
            
            # Adicionar seções ao parser
            for section_name, section_data in sections.items():
                config_parser.add_section(section_name)
                for key, value in section_data.items():
                    config_parser.set(section_name, key, value)
            
            # Salvar arquivo
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                config_parser.write(f)
            
            self.logger.info(f"✅ Configurações salvas: {len(sections)} seções")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar configurações: {e}")
            raise
    
    def generate_env_template(self, file_path: Union[str, Path] = '.env.template'):
        """Gerar template de arquivo .env"""
        
        file_path = Path(file_path)
        
        self.logger.info(f"📝 Gerando template .env: {file_path}")
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("# Arquivo de configuração - RPA Studio\n")
                f.write(f"# Gerado em {os.path.datetime.now().isoformat()}\n\n")
                
                # Agrupar por categoria
                categories = {}
                
                for key, config_value in self.config.items():
                    category = self._get_config_category(key)
                    
                    if category not in categories:
                        categories[category] = []
                    
                    categories[category].append((key, config_value))
                
                # Escrever por categoria
                for category, configs in sorted(categories.items()):
                    f.write(f"# === {category.upper()} ===\n")
                    
                    for key, config_value in configs:
                        # Comentário descritivo
                        if config_value.description:
                            f.write(f"# {config_value.description}\n")
                        
                        # Valor (mascarado se sensível)
                        value = "your_value_here" if config_value.is_sensitive else config_value.value
                        f.write(f"{key.upper()}={value}\n\n")
            
            self.logger.info(f"✅ Template .env gerado")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao gerar template: {e}")
            raise
    
    def _get_config_category(self, key: str) -> str:
        """Determinar categoria da configuração baseado na chave"""
        
        key_lower = key.lower()
        
        if any(word in key_lower for word in ['api', 'key', 'token', 'secret']):
            return 'authentication'
        elif any(word in key_lower for word in ['db', 'database', 'sql']):
            return 'database'
        elif any(word in key_lower for word in ['log', 'debug']):
            return 'logging'
        elif any(word in key_lower for word in ['web', 'selenium', 'browser']):
            return 'web_automation'
        elif any(word in key_lower for word in ['ai', 'openai', 'anthropic']):
            return 'ai_integration'
        else:
            return 'general'
    
    def validate_required_configs(self, required_configs: List[str]) -> bool:
        """Validar se todas as configurações obrigatórias estão presentes"""
        
        missing = []
        
        for config_key in required_configs:
            value = self.get(config_key)
            if value is None or (isinstance(value, str) and not value.strip()):
                missing.append(config_key)
        
        if missing:
            self.logger.error(f"❌ Configurações obrigatórias ausentes: {', '.join(missing)}")
            return False
        
        self.logger.info("✅ Todas as configurações obrigatórias estão presentes")
        return True

# ==================== CONFIGURAÇÕES PADRÃO ====================

DEFAULT_SETTINGS = {
    # Aplicação
    'app_name': 'RPA Studio',
    'app_version': '1.0.0',
    'debug': False,
    'log_level': 'INFO',
    
    # Interface
    'ui_theme': 'dark',
    'window_width': 1400,
    'window_height': 900,
    
    # Banco de dados
    'database_url': 'sqlite:///data/rpa_studio.db',
    'db_pool_size': 5,
    
    # Automação Web
    'webdriver_type': 'chrome',
    'webdriver_headless': False,
    'web_timeout': 30,
    
    # Performance
    'max_workers': 4,
    'activity_timeout': 300,
    'max_retries': 3,
    'retry_interval': 5,
    
    # Diretórios
    'data_dir': 'data',
    'logs_dir': 'data/logs',
    'temp_dir': 'data/temp',
    'workflows_dir': 'data/workflows',
    
    # Monitoramento
    'metrics_interval': 60,
    'log_retention_days': 30,
    'log_max_size': 100
}

# ==================== GLOBAL CONFIG MANAGER ====================

# Instância global para uso em toda a aplicação
config = ConfigManager()

# Carregar configurações padrão
for key, value in DEFAULT_SETTINGS.items():
    if key.lower() not in config.config:
        config.set(key, value, source='default', 
                  description=f"Configuração padrão do RPA Studio")

# ==================== CONVENIENCE FUNCTIONS ====================

def get_config(key: str, default: Any = None, **kwargs) -> Any:
    """Função conveniente para obter configuração"""
    return config.get(key, default, **kwargs)

def set_config(key: str, value: Any, **kwargs):
    """Função conveniente para definir configuração"""
    config.set(key, value, **kwargs)

def get_bool(key: str, default: bool = False) -> bool:
    """Obter configuração como boolean"""
    return config.get(key, default, value_type=bool)

def get_int(key: str, default: int = 0) -> int:
    """Obter configuração como inteiro"""
    return config.get(key, default, value_type=int)

def get_list(key: str, default: List[str] = None) -> List[str]:
    """Obter configuração como lista"""
    return config.get(key, default or [], value_type=list)

def is_debug() -> bool:
    """Verificar se está em modo debug"""
    return get_bool('debug', False)

def get_data_dir() -> Path:
    """Obter diretório de dados"""
    return Path(get_config('data_dir', 'data'))

def get_logs_dir() -> Path:
    """Obter diretório de logs"""
    return Path(get_config('logs_dir', 'data/logs'))