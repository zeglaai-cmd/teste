"""
Constantes da aplicação
"""

from pathlib import Path

# Informações da aplicação
APP_NAME = "RPA Studio"
APP_VERSION = "1.0.0"
APP_AUTHOR = "RPA Studio Team"
APP_DESCRIPTION = "Plataforma RPA completa e profissional"

# Diretórios
PROJECT_ROOT = Path(__file__).parent.parent.parent
SRC_DIR = PROJECT_ROOT / "src"
DATA_DIR = PROJECT_ROOT / "data"
RESOURCES_DIR = PROJECT_ROOT / "resources"

# Tipos de atividades
ACTIVITY_CATEGORIES = {
    "ui_automation": "🖱️ Automação de UI",
    "web_automation": "🌐 Automação Web", 
    "file_handling": "📄 Manipulação de Arquivos",
    "data_processing": "📊 Processamento de Dados",
    "ai_integration": "🤖 Integração com IA",
    "system": "⚙️ Sistema",
    "flow_control": "🔀 Controle de Fluxo"
}

# Estados de jobs
JOB_STATUS = {
    "PENDING": "⏳ Pendente",
    "RUNNING": "▶️ Executando", 
    "COMPLETED": "✅ Concluído",
    "FAILED": "❌ Falhou",
    "CANCELLED": "⏹️ Cancelado"
}

# Estados de itens de fila
QUEUE_ITEM_STATUS = {
    "NEW": "🆕 Novo",
    "IN_PROGRESS": "⚡ Em Progresso",
    "SUCCESS": "✅ Sucesso",
    "FAILED": "❌ Falhou",
    "RETRY": "🔄 Reprocessando"
}

# Níveis de log
LOG_LEVELS = {
    "DEBUG": "🐛 Debug",
    "INFO": "ℹ️ Info", 
    "WARNING": "⚠️ Aviso",
    "ERROR": "❌ Erro",
    "CRITICAL": "🔥 Crítico"
}

# Temas disponíveis
THEMES = {
    "light": "☀️ Claro",
    "dark": "🌙 Escuro",
    "system": "🖥️ Sistema"
}