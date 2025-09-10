# src/core/models.py
"""
Models - Sistema de modelos atualizado com SQLAlchemy e melhores práticas

Arquivo: src/core/models.py
"""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Union, Set
from datetime import datetime
from enum import Enum
import uuid
import json
from sqlalchemy import Column, String, Integer, DateTime, Text, Boolean, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from pydantic import BaseModel, validator
import logging

# Base SQLAlchemy
Base = declarative_base()

# ==================== ENUMS ====================

class ActivityType(Enum):
    """Tipos de atividade suportados - COMPLETOS"""
    
    # === BÁSICAS ===
    LOG = "log"
    DELAY = "delay"
    SET_VARIABLE = "set_variable"
    GET_VARIABLE = "get_variable"
    TIMESTAMP = "timestamp"
    GENERATE_UUID = "generate_uuid"
    
    # === UI AUTOMATION ===
    UI_CLICK = "ui_click"
    UI_TYPE = "ui_type"
    UI_GET_TEXT = "ui_get_text"
    UI_SCREENSHOT = "ui_screenshot"
    UI_WAIT_ELEMENT = "ui_wait_element"
    UI_SEND_KEYS = "ui_send_keys"
    
    # === WEB AUTOMATION ===
    WEB_NAVIGATE = "web_navigate"
    WEB_CLICK = "web_click"
    WEB_TYPE = "web_type"
    WEB_GET_TEXT = "web_get_text"
    WEB_SCREENSHOT = "web_screenshot"
    WEB_WAIT_ELEMENT = "web_wait_element"
    WEB_CLOSE_BROWSER = "web_close_browser"
    
    # === FILE HANDLING ===
    READ_FILE = "read_file"
    WRITE_FILE = "write_file"
    COPY_FILE = "copy_file"
    DELETE_FILE = "delete_file"
    LIST_FILES = "list_files"
    EXCEL_READ = "excel_read"
    EXCEL_WRITE = "excel_write"
    PDF_READ = "pdf_read"
    PDF_CREATE = "pdf_create"
    
    # === AI INTEGRATION ===
    AI_CHAT = "ai_chat"
    AI_ANALYZE_TEXT = "ai_analyze_text"
    AI_PROCESS_DOCUMENT = "ai_process_document"
    
    # === FLOW CONTROL ===
    IF_CONDITION = "if_condition"
    LOOP = "loop"
    TRY_CATCH = "try_catch"
    SWITCH_CASE = "switch_case"
    WAIT = "wait"
    BREAK = "break"
    CONTINUE = "continue"
    
    # === DATABASE ===
    DATABASE_QUERY = "database_query"
    DATABASE_INSERT = "database_insert"
    DATABASE_UPDATE = "database_update"
    DATABASE_DELETE = "database_delete"
    
    # === HTTP ===
    HTTP_REQUEST = "http_request"
    HTTP_UPLOAD = "http_upload"
    HTTP_DOWNLOAD = "http_download"

class ActivityStatus(Enum):
    """Status de execução da atividade"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    TIMEOUT = "timeout"

class WorkflowStatus(Enum):
    """Status do workflow"""
    DRAFT = "draft"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"
    CANCELLED = "cancelled"

class JobStatus(Enum):
    """Status de execução de job"""
    PENDING = "pending"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"

class VariableType(Enum):
    """Tipos de variável suportados"""
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    LIST = "list"
    DICT = "dict"
    JSON = "json"
    FILE_PATH = "file_path"
    URL = "url"
    EMAIL = "email"

# ==================== SQLALCHEMY MODELS ====================

class WorkflowDB(Base):
    """Modelo SQLAlchemy para Workflow"""
    __tablename__ = "workflows"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    version = Column(String(50), default="1.0.0")
    status = Column(String(50), default="draft")
    
    # Relacionamentos
    activities = relationship("ActivityDB", back_populates="workflow", cascade="all, delete-orphan")
    connections = relationship("ConnectionDB", back_populates="workflow", cascade="all, delete-orphan")
    variables = relationship("VariableDB", back_populates="workflow", cascade="all, delete-orphan")
    jobs = relationship("JobExecutionDB", back_populates="workflow")
    
    # Metadados
    created_at = Column(DateTime, default=datetime.utcnow)
    modified_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(255), default="system")
    
    # Configurações
    max_execution_time = Column(Integer, default=3600)
    max_retries = Column(Integer, default=3)
    parallel_execution = Column(Boolean, default=False)
    
    # Estatísticas
    execution_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    failure_count = Column(Integer, default=0)
    last_execution_time = Column(DateTime)

class ActivityDB(Base):
    """Modelo SQLAlchemy para Activity"""
    __tablename__ = "activities"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    type = Column(String(100), nullable=False)
    description = Column(Text)
    
    # Relacionamentos
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    workflow = relationship("WorkflowDB", back_populates="activities")
    
    # Parâmetros e configurações
    parameters = Column(JSON, default=dict)
    position_x = Column(Integer, default=0)
    position_y = Column(Integer, default=0)
    
    # Configurações de execução
    timeout = Column(Integer, default=30)
    retry_count = Column(Integer, default=0)
    retry_interval = Column(Integer, default=1)
    continue_on_error = Column(Boolean, default=False)
    enabled = Column(Boolean, default=True)
    
    # UI
    color = Column(String(20), default="#4a90e2")
    notes = Column(Text)
    
    # Metadados
    created_at = Column(DateTime, default=datetime.utcnow)
    modified_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ConnectionDB(Base):
    """Modelo SQLAlchemy para Connection"""
    __tablename__ = "connections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    workflow = relationship("WorkflowDB", back_populates="connections")
    
    source_activity_id = Column(UUID(as_uuid=True), nullable=False)
    target_activity_id = Column(UUID(as_uuid=True), nullable=False)
    condition = Column(String(500))
    label = Column(String(255))
    
    created_at = Column(DateTime, default=datetime.utcnow)

class VariableDB(Base):
    """Modelo SQLAlchemy para Variable"""
    __tablename__ = "variables"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    value = Column(JSON)
    type = Column(String(50), default="string")
    description = Column(Text)
    
    # Relacionamentos
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    workflow = relationship("WorkflowDB", back_populates="variables")
    
    # Flags
    is_input = Column(Boolean, default=False)
    is_output = Column(Boolean, default=False)
    is_global = Column(Boolean, default=False)
    is_encrypted = Column(Boolean, default=False)
    
    # Metadados
    created_at = Column(DateTime, default=datetime.utcnow)
    modified_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class JobExecutionDB(Base):
    """Modelo SQLAlchemy para Job Execution"""
    __tablename__ = "job_executions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workflow_id = Column(UUID(as_uuid=True), ForeignKey("workflows.id"), nullable=False)
    workflow = relationship("WorkflowDB", back_populates="jobs")
    
    status = Column(String(50), default="pending")
    started_at = Column(DateTime)
    ended_at = Column(DateTime)
    duration_ms = Column(Integer)
    
    # Dados de execução
    input_data = Column(JSON, default=dict)
    output_data = Column(JSON, default=dict)
    error_message = Column(Text)
    
    # Logs e eventos
    execution_logs = Column(JSON, default=list)
    activity_results = Column(JSON, default=dict)
    
    # Metadados
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(String(255), default="system")
    trigger_type = Column(String(50), default="manual")  # manual, scheduled, api

class AssetDB(Base):
    """Modelo SQLAlchemy para Asset"""
    __tablename__ = "assets"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    type = Column(String(100), nullable=False)  # file, credential, config, etc.
    description = Column(Text)
    
    # Conteúdo
    value = Column(Text)  # Valor ou caminho do arquivo
    file_hash = Column(String(64))  # MD5 hash para integridade
    size_bytes = Column(Integer, default=0)
    
    # Configurações
    is_global = Column(Boolean, default=False)
    is_encrypted = Column(Boolean, default=False)
    
    # Metadados
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(String(255), default="system")

# ==================== PYDANTIC MODELS ====================

class VariableModel(BaseModel):
    """Modelo Pydantic para Variable"""
    name: str
    value: Any = None
    type: VariableType = VariableType.STRING
    description: str = ""
    is_input: bool = False
    is_output: bool = False
    is_global: bool = False
    is_encrypted: bool = False
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Nome da variável é obrigatório")
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError("Nome da variável deve conter apenas letras, números, _ e -")
        return v.strip()
    
    class Config:
        use_enum_values = True

class ActivityModel(BaseModel):
    """Modelo Pydantic para Activity"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: ActivityType
    description: str = ""
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Posição
    position_x: int = 0
    position_y: int = 0
    
    # Configurações
    timeout: int = 30
    retry_count: int = 0
    retry_interval: int = 1
    continue_on_error: bool = False
    enabled: bool = True
    
    # UI
    color: str = "#4a90e2"
    notes: str = ""
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Nome da atividade é obrigatório")
        return v.strip()
    
    @validator('timeout')
    def validate_timeout(cls, v):
        if v < 1:
            raise ValueError("Timeout deve ser pelo menos 1 segundo")
        if v > 3600:
            raise ValueError("Timeout muito alto (máximo 1 hora)")
        return v
    
    @validator('retry_count')
    def validate_retry_count(cls, v):
        if v < 0:
            raise ValueError("Retry count não pode ser negativo")
        if v > 10:
            raise ValueError("Muitas tentativas (máximo 10)")
        return v
    
    class Config:
        use_enum_values = True

class ConnectionModel(BaseModel):
    """Modelo Pydantic para Connection"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_activity_id: str
    target_activity_id: str
    condition: Optional[str] = None
    label: str = ""
    
    @validator('source_activity_id', 'target_activity_id')
    def validate_activity_ids(cls, v):
        if not v or not v.strip():
            raise ValueError("ID da atividade é obrigatório")
        return v.strip()

class WorkflowModel(BaseModel):
    """Modelo Pydantic para Workflow"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    version: str = "1.0.0"
    status: WorkflowStatus = WorkflowStatus.DRAFT
    
    # Componentes
    activities: List[ActivityModel] = field(default_factory=list)
    connections: List[ConnectionModel] = field(default_factory=list)
    variables: List[VariableModel] = field(default_factory=list)
    
    # Configurações
    max_execution_time: int = 3600
    max_retries: int = 3
    parallel_execution: bool = False
    
    # Metadados
    created_by: str = "system"
    tags: List[str] = field(default_factory=list)
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Nome do workflow é obrigatório")
        if len(v) > 255:
            raise ValueError("Nome muito longo (máximo 255 caracteres)")
        return v.strip()
    
    @validator('max_execution_time')
    def validate_max_execution_time(cls, v):
        if v < 60:
            raise ValueError("Tempo máximo deve ser pelo menos 60 segundos")
        if v > 86400:  # 24 horas
            raise ValueError("Tempo máximo muito alto (máximo 24 horas)")
        return v
    
    def get_activity(self, activity_id: str) -> Optional[ActivityModel]:
        """Obter atividade por ID"""
        for activity in self.activities:
            if activity.id == activity_id:
                return activity
        return None
    
    def get_variable(self, name: str) -> Optional[VariableModel]:
        """Obter variável por nome"""
        for variable in self.variables:
            if variable.name == name:
                return variable
        return None
    
    def validate_structure(self) -> List[str]:
        """Validar estrutura do workflow"""
        errors = []
        
        # Verificar atividades órfãs
        activity_ids = {activity.id for activity in self.activities}
        connection_activities = set()
        
        for connection in self.connections:
            connection_activities.add(connection.source_activity_id)
            connection_activities.add(connection.target_activity_id)
            
            # Verificar se atividades existem
            if connection.source_activity_id not in activity_ids:
                errors.append(f"Atividade origem não encontrada: {connection.source_activity_id}")
            
            if connection.target_activity_id not in activity_ids:
                errors.append(f"Atividade destino não encontrada: {connection.target_activity_id}")
        
        # Verificar atividades órfãs (sem conexões)
        if len(self.activities) > 1:
            orphaned = activity_ids - connection_activities
            if orphaned:
                errors.append(f"Atividades órfãs encontradas: {len(orphaned)}")
        
        # Verificar nomes de variáveis duplicados
        variable_names = [var.name for var in self.variables]
        duplicates = set([name for name in variable_names if variable_names.count(name) > 1])
        if duplicates:
            errors.append(f"Variáveis duplicadas: {', '.join(duplicates)}")
        
        return errors
    
    class Config:
        use_enum_values = True

class JobExecutionModel(BaseModel):
    """Modelo Pydantic para Job Execution"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    workflow_id: str
    workflow_name: str = ""
    status: JobStatus = JobStatus.PENDING
    
    # Timestamps
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    duration_ms: Optional[int] = None
    
    # Dados
    input_data: Dict[str, Any] = field(default_factory=dict)
    output_data: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None
    
    # Logs
    execution_logs: List[Dict[str, Any]] = field(default_factory=list)
    activity_results: Dict[str, Any] = field(default_factory=dict)
    
    # Metadados
    created_by: str = "system"
    trigger_type: str = "manual"
    
    @validator('workflow_id')
    def validate_workflow_id(cls, v):
        if not v or not v.strip():
            raise ValueError("ID do workflow é obrigatório")
        return v.strip()
    
    class Config:
        use_enum_values = True

class AssetModel(BaseModel):
    """Modelo Pydantic para Asset"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: str  # file, credential, config, etc.
    description: str = ""
    value: str = ""
    file_hash: str = ""
    size_bytes: int = 0
    is_global: bool = False
    is_encrypted: bool = False
    created_by: str = "system"
    
    @validator('name')
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError("Nome do asset é obrigatório")
        if not v.replace('_', '').replace('-', '').replace('.', '').isalnum():
            raise ValueError("Nome do asset deve conter apenas letras, números, _, - e .")
        return v.strip()
    
    @validator('type')
    def validate_type(cls, v):
        allowed_types = ['file', 'credential', 'config', 'text', 'json', 'binary']
        if v not in allowed_types:
            raise ValueError(f"Tipo deve ser um de: {allowed_types}")
        return v
    
    def to_dict(self) -> Dict[str, Any]:
        """Converter para dicionário"""
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'description': self.description,
            'value': self.value,
            'file_hash': self.file_hash,
            'size_bytes': self.size_bytes,
            'is_global': self.is_global,
            'is_encrypted': self.is_encrypted,
            'created_by': self.created_by
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AssetModel':
        """Criar a partir de dicionário"""
        return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})

# ==================== FACTORY FUNCTIONS ====================

def create_workflow(name: str, description: str = "") -> WorkflowModel:
    """Criar novo workflow"""
    return WorkflowModel(
        name=name,
        description=description,
        status=WorkflowStatus.DRAFT
    )

def create_activity(name: str, activity_type: ActivityType, **kwargs) -> ActivityModel:
    """Criar nova atividade"""
    return ActivityModel(
        name=name,
        type=activity_type,
        **kwargs
    )

def create_connection(source_id: str, target_id: str, **kwargs) -> ConnectionModel:
    """Criar nova conexão"""
    return ConnectionModel(
        source_activity_id=source_id,
        target_activity_id=target_id,
        **kwargs
    )

def create_variable(name: str, value: Any = None, var_type: VariableType = VariableType.STRING, **kwargs) -> VariableModel:
    """Criar nova variável"""
    return VariableModel(
        name=name,
        value=value,
        type=var_type,
        **kwargs
    )

# ==================== INFORMAÇÕES DE ATIVIDADES ====================

ACTIVITY_INFO = {
    ActivityType.LOG: {
        'name': 'Log Message',
        'description': 'Registrar mensagem no log do sistema',
        'category': 'Basic',
        'icon': '📝',
        'color': '#28a745',
        'required_params': ['message']
    },
    ActivityType.DELAY: {
        'name': 'Delay',
        'description': 'Pausar execução por tempo determinado',
        'category': 'Basic',
        'icon': '⏱️',
        'color': '#ffc107',
        'required_params': ['duration']
    },
    ActivityType.SET_VARIABLE: {
        'name': 'Set Variable',
        'description': 'Definir valor de variável',
        'category': 'Variables',
        'icon': '📊',
        'color': '#17a2b8',
        'required_params': ['variable_name', 'value']
    },
    ActivityType.GET_VARIABLE: {
        'name': 'Get Variable',
        'description': 'Obter valor de variável',
        'category': 'Variables',
        'icon': '🔄',
        'color': '#17a2b8',
        'required_params': ['variable_name']
    },
    ActivityType.UI_CLICK: {
        'name': 'UI Click',
        'description': 'Clicar em elemento da interface',
        'category': 'UI Automation',
        'icon': '🖱️',
        'color': '#6f42c1',
        'required_params': ['selector']
    },
    ActivityType.WEB_NAVIGATE: {
        'name': 'Web Navigate',
        'description': 'Navegar para URL específica',
        'category': 'Web Automation',
        'icon': '🌐',
        'color': '#007bff',
        'required_params': ['url']
    },
    ActivityType.AI_CHAT: {
        'name': 'AI Chat',
        'description': 'Conversar com inteligência artificial',
        'category': 'AI Integration',
        'icon': '🤖',
        'color': '#6610f2',
        'required_params': ['prompt', 'api_key']
    },
    # ... outros tipos de atividade
}

def get_activity_info(activity_type: ActivityType) -> Dict[str, Any]:
    """Obter informações de uma atividade"""
    return ACTIVITY_INFO.get(activity_type, {
        'name': activity_type.value.replace('_', ' ').title(),
        'description': f'Atividade {activity_type.value}',
        'category': 'Other',
        'icon': '⚙️',
        'color': '#6c757d',
        'required_params': []
    })

# ==================== LOGGER ====================

logger = logging.getLogger(__name__)
logger.info("✅ Modelos de dados carregados com sucesso")