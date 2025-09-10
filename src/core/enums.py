"""
Enums centralizados do sistema
"""
from enum import Enum, StrEnum
from typing import Dict, List

class ActivityType(StrEnum):
    """Tipos de atividades unificados"""
    BASIC = "basic"
    HTTP = "http"
    JSON = "json" 
    FILE = "file"
    EXCEL = "excel"
    PDF = "pdf"
    AI = "ai"
    FLOW = "flow"
    UI = "ui"
    WEB = "web"
    DATABASE = "database"

class WorkflowStatus(StrEnum):
    """Status do workflow"""
    PENDING = "Pendente"
    RUNNING = "Executando"
    COMPLETED = "Concluído"
    FAILED = "Falhou"
    CANCELLED = "Cancelado"
    PAUSED = "Pausado"
    
    def __str__(self):
        return self.value

class JobStatus(StrEnum):
    """Status de jobs"""
    SCHEDULED = "Agendado"
    RUNNING = "Executando"
    COMPLETED = "Concluído"
    FAILED = "Falhado"
    CANCELLED = "Cancelado"

class QueueItemStatus(StrEnum):
    """Status de itens na fila"""
    PENDING = "Pendente"
    PROCESSING = "Processando" 
    COMPLETED = "Concluído"
    FAILED = "Falhado"
    RETRY = "Tentando novamente"

# Categorias de atividades
ACTIVITY_CATEGORIES: Dict[ActivityType, List[str]] = {
    ActivityType.BASIC: ["log", "delay", "set_variable", "get_variable", "generate_uuid", "timestamp"],
    ActivityType.HTTP: ["request"],
    ActivityType.JSON: ["parse"],
    ActivityType.FILE: ["read", "write", "copy", "delete", "list"],
    ActivityType.EXCEL: ["read", "write"],
    ActivityType.PDF: ["read", "create"],
    ActivityType.AI: ["chat", "analyze_text", "extract_data", "process_document"],
    ActivityType.FLOW: ["if", "loop", "try_catch", "switch", "wait", "break", "continue"],
    ActivityType.UI: ["click", "type", "get_text", "screenshot", "wait"],
    ActivityType.WEB: ["navigate", "click", "type", "get_text", "screenshot", "close_browser"],
}
