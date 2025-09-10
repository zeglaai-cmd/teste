"""
Extended Models - MAPEAMENTO COMPLETO de todos os tipos de atividades
Arquivo: src/core/models_extended_complete.py
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from src.core.models import ActivityType, get_activity_info

class ExtendedActivityType(Enum):
    """Tipos de atividades estendidos - TODOS os tipos suportados"""
    
    # Básicas (já existentes)
    LOG_MESSAGE = "log_message"
    DELAY = "delay"
    SET_VARIABLE = "set_variable"
    GET_VARIABLE = "get_variable"
    
    # UI Básica (já existentes)  
    UI_CLICK = "ui_click"
    UI_TYPE = "ui_type"
    UI_GET_TEXT = "ui_get_text"
    
    # === NOVAS ATIVIDADES ESTENDIDAS ===
    
    # Controle de Fluxo
    START = "start"
    END = "end"
    DECISION = "decision"
    PARALLEL_START = "parallel_start"
    PARALLEL_END = "parallel_end"
    
    # UI com Coordenadas
    UI_CLICK_COORDS = "ui_click_coords"
    UI_DOUBLE_CLICK_COORDS = "ui_double_click_coords"
    UI_RIGHT_CLICK_COORDS = "ui_right_click_coords"
    
    # Interface de Usuário Avançada
    UI_GET_ATTRIBUTE = "ui_get_attribute"
    UI_WAIT_ELEMENT = "ui_wait_element"
    UI_SCREENSHOT = "ui_screenshot"
    
    # Web Automation
    WEB_NAVIGATE = "web_navigate"
    WEB_CLICK = "web_click"
    WEB_FORM_FILL = "web_form_fill"
    WEB_SCRAPE = "web_scrape"
    WEB_COOKIES = "web_cookies"
    WEB_MOBILE = "web_mobile"
    
    # Arquivos e Dados
    READ_FILE = "read_file"
    WRITE_FILE = "write_file"
    FILE_EXISTS = "file_exists"
    CREATE_DIRECTORY = "create_directory"
    LIST_FILES = "list_files"
    CSV_READ = "csv_read"
    EXCEL_READ = "excel_read"
    JSON_PARSE = "json_parse"
    
    # Base de Dados
    DB_CONNECT = "db_connect"
    DB_QUERY = "db_query"
    DB_INSERT = "db_insert"
    DB_UPDATE = "db_update"
    DB_DELETE = "db_delete"
    
    # Email e Comunicação
    SEND_EMAIL = "send_email"
    READ_EMAIL = "read_email"
    EMAIL_ATTACHMENT = "email_attachment"
    SLACK_MESSAGE = "slack_message"
    TEAMS_MESSAGE = "teams_message"
    
    # API e Web Services
    HTTP_REQUEST = "http_request"
    API_AUTH = "api_auth"
    REST_API = "rest_api"
    GRAPHQL = "graphql"
    WEBHOOK = "webhook"
    
    # Processamento de Dados
    MATH_OPERATION = "math_operation"
    STRING_OPERATION = "string_operation"
    DATA_TRANSFORM = "data_transform"
    DATA_FILTER = "data_filter"
    DATA_AGGREGATE = "data_aggregate"
    
    # Inteligência Artificial
    AI_CHAT = "ai_chat"
    AI_ANALYZE_IMAGE = "ai_analyze_image"
    AI_TEXT_TO_SPEECH = "ai_text_to_speech"
    AI_SPEECH_TO_TEXT = "ai_speech_to_text"
    AI_DECISION = "ai_decision"
    AI_GENERATE_TEXT = "ai_generate_text"
    
    # Tempo e Controle Avançado
    SCHEDULE = "schedule"
    WAIT_CONDITION = "wait_condition"
    LOOP = "loop"
    BREAK = "break"
    CONTINUE = "continue"
    
    # Outras Básicas
    SHOW_MESSAGE = "show_message"
    USER_INPUT = "user_input"
    RANDOM = "random"

def get_extended_activity_type(activity_type_str: str) -> ActivityType:
    """
    Mapear string de tipo para ActivityType - COMPLETO
    Se o tipo não existir no enum básico, usa LOG_MESSAGE como fallback
    """
    
    # Mapeamento COMPLETO de strings para ActivityType
    type_mapping = {
        # Básicas (existentes)
        'log_message': ActivityType.LOG_MESSAGE,
        'delay': ActivityType.DELAY,
        'set_variable': ActivityType.SET_VARIABLE,
        'get_variable': ActivityType.GET_VARIABLE,
        'ui_click': ActivityType.UI_CLICK,
        'ui_type': ActivityType.UI_TYPE,
        'ui_get_text': ActivityType.UI_GET_TEXT,
        
        # === MAPEAMENTOS PARA ActivityType EXISTENTE ===
        # (Usar tipos existentes como proxy até expandir o enum base)
        
        # Controle de Fluxo → LOG_MESSAGE (temporário)
        'start': ActivityType.LOG_MESSAGE,
        'end': ActivityType.LOG_MESSAGE,
        'decision': ActivityType.LOG_MESSAGE,
        'parallel_start': ActivityType.LOG_MESSAGE,
        'parallel_end': ActivityType.LOG_MESSAGE,
        
        # UI com Coordenadas → UI_CLICK (proxy)
        'ui_click_coords': ActivityType.UI_CLICK,
        'ui_double_click_coords': ActivityType.UI_CLICK,
        'ui_right_click_coords': ActivityType.UI_CLICK,
        
        # UI Avançada → UI_GET_TEXT (proxy)
        'ui_get_attribute': ActivityType.UI_GET_TEXT,
        'ui_wait_element': ActivityType.UI_GET_TEXT,
        'ui_screenshot': ActivityType.UI_GET_TEXT,
        
        # Web → UI_CLICK (proxy)
        'web_navigate': ActivityType.UI_CLICK,
        'web_click': ActivityType.UI_CLICK,
        'web_form_fill': ActivityType.UI_CLICK,
        'web_scrape': ActivityType.UI_GET_TEXT,
        'web_cookies': ActivityType.UI_CLICK,
        'web_mobile': ActivityType.UI_CLICK,
        
        # Arquivos → SET_VARIABLE (proxy)
        'read_file': ActivityType.SET_VARIABLE,
        'write_file': ActivityType.SET_VARIABLE,
        'file_exists': ActivityType.SET_VARIABLE,
        'create_directory': ActivityType.SET_VARIABLE,
        'list_files': ActivityType.SET_VARIABLE,
        'csv_read': ActivityType.SET_VARIABLE,
        'excel_read': ActivityType.SET_VARIABLE,
        'json_parse': ActivityType.SET_VARIABLE,
        
        # Base de Dados → SET_VARIABLE (proxy)
        'db_connect': ActivityType.SET_VARIABLE,
        'db_query': ActivityType.GET_VARIABLE,
        'db_insert': ActivityType.SET_VARIABLE,
        'db_update': ActivityType.SET_VARIABLE,
        'db_delete': ActivityType.SET_VARIABLE,
        
        # Email → LOG_MESSAGE (proxy)
        'send_email': ActivityType.LOG_MESSAGE,
        'read_email': ActivityType.GET_VARIABLE,
        'email_attachment': ActivityType.SET_VARIABLE,
        'slack_message': ActivityType.LOG_MESSAGE,
        'teams_message': ActivityType.LOG_MESSAGE,
        
        # API → GET_VARIABLE (proxy)
        'http_request': ActivityType.GET_VARIABLE,
        'api_auth': ActivityType.SET_VARIABLE,
        'rest_api': ActivityType.GET_VARIABLE,
        'graphql': ActivityType.GET_VARIABLE,
        'webhook': ActivityType.SET_VARIABLE,
        
        # Processamento → SET_VARIABLE (proxy)
        'math_operation': ActivityType.SET_VARIABLE,
        'string_operation': ActivityType.SET_VARIABLE,
        'data_transform': ActivityType.SET_VARIABLE,
        'data_filter': ActivityType.SET_VARIABLE,
        'data_aggregate': ActivityType.SET_VARIABLE,
        
        # IA → GET_VARIABLE (proxy)
        'ai_chat': ActivityType.GET_VARIABLE,
        'ai_analyze_image': ActivityType.GET_VARIABLE,
        'ai_text_to_speech': ActivityType.SET_VARIABLE,
        'ai_speech_to_text': ActivityType.GET_VARIABLE,
        'ai_decision': ActivityType.GET_VARIABLE,
        'ai_generate_text': ActivityType.GET_VARIABLE,
        
        # Tempo → DELAY (proxy)
        'schedule': ActivityType.DELAY,
        'wait_condition': ActivityType.DELAY,
        'loop': ActivityType.DELAY,
        'break': ActivityType.LOG_MESSAGE,
        'continue': ActivityType.LOG_MESSAGE,
        
        # Outras → LOG_MESSAGE (proxy)
        'show_message': ActivityType.LOG_MESSAGE,
        'user_input': ActivityType.GET_VARIABLE,
        'random': ActivityType.SET_VARIABLE,
    }
    
    # Tentar mapear o tipo
    mapped_type = type_mapping.get(activity_type_str.lower())
    
    if mapped_type:
        print(f"✅ Tipo mapeado: {activity_type_str} → {mapped_type.value}")
        return mapped_type
    else:
        print(f"⚠️ Tipo de atividade desconhecido: {activity_type_str}, usando LOG_MESSAGE")
        return ActivityType.LOG_MESSAGE

def get_extended_activity_info(activity_type: ActivityType) -> Dict[str, Any]:
    """
    Obter informações COMPLETAS da atividade baseado no tipo
    """
    
    # Primeiro tentar obter info básica
    try:
        basic_info = get_activity_info(activity_type)
    except:
        basic_info = {
            'name': activity_type.value,
            'category': 'Other',
            'description': 'Atividade do workflow',
            'icon': '⚙️',
            'color': '#4a90e2',
            'required_params': []
        }
    
    # Informações estendidas por tipo específico
    extended_info_map = {
        # === INFORMAÇÕES ESPECÍFICAS POR TIPO ===
        
        ActivityType.LOG_MESSAGE: {
            'name': 'Log Message',
            'category': 'Debug',
            'description': 'Registrar mensagem no log do sistema',
            'icon': '📝',
            'color': '#28a745',
            'required_params': ['message']
        },
        
        ActivityType.DELAY: {
            'name': 'Delay',
            'category': 'Control',
            'description': 'Pausar execução por tempo determinado',
            'icon': '⏱️',
            'color': '#ffc107',
            'required_params': ['seconds']
        },
        
        ActivityType.UI_CLICK: {
            'name': 'UI Click',
            'category': 'User Interface',
            'description': 'Clique em elemento da interface',
            'icon': '🖱️',
            'color': '#6f42c1',
            'required_params': ['selector']
        },
        
        ActivityType.UI_TYPE: {
            'name': 'UI Type',
            'category': 'User Interface', 
            'description': 'Digitar texto em campo de entrada',
            'icon': '⌨️',
            'color': '#6f42c1',
            'required_params': ['selector', 'text']
        },
        
        ActivityType.UI_GET_TEXT: {
            'name': 'UI Get Text',
            'category': 'User Interface',
            'description': 'Obter texto de elemento da interface',
            'icon': '📄',
            'color': '#6f42c1',
            'required_params': ['selector']
        },
        
        ActivityType.SET_VARIABLE: {
            'name': 'Set Variable',
            'category': 'Variables',
            'description': 'Definir valor de variável',
            'icon': '📊',
            'color': '#17a2b8',
            'required_params': ['variable_name', 'value']
        },
        
        ActivityType.GET_VARIABLE: {
            'name': 'Get Variable',
            'category': 'Variables',
            'description': 'Obter valor de variável',
            'icon': '🔄',
            'color': '#17a2b8',
            'required_params': ['variable_name']
        }
    }
    
    # Retornar info estendida ou básica
    return extended_info_map.get(activity_type, basic_info)

def get_extended_activity_info_by_string(activity_type_str: str) -> Dict[str, Any]:
    """
    Obter informações da atividade baseado na string do tipo
    Esta função retorna informações específicas para tipos estendidos
    """
    
    # Informações completas por string de tipo
    info_by_string = {
        # Controle de Fluxo
        'start': {
            'name': 'Início',
            'category': 'Control Flow',
            'description': 'Ponto de início do workflow',
            'icon': '🟢',
            'color': '#28a745',
            'required_params': []
        },
        
        'end': {
            'name': 'Fim',
            'category': 'Control Flow',
            'description': 'Ponto de fim do workflow',
            'icon': '🔴',
            'color': '#dc3545',
            'required_params': []
        },
        
        'decision': {
            'name': 'Decisão',
            'category': 'Control Flow',
            'description': 'Ponto de decisão condicional',
            'icon': '💎',
            'color': '#ffc107',
            'required_params': ['condition']
        },
        
        # UI com Coordenadas
        'ui_click_coords': {
            'name': 'Clique (X,Y)',
            'category': 'UI Coordinates',
            'description': 'Clique em coordenadas específicas da tela',
            'icon': '🖱️',
            'color': '#6f42c1',
            'required_params': ['x_coordinate', 'y_coordinate']
        },
        
        'ui_double_click_coords': {
            'name': 'Duplo Clique (X,Y)',
            'category': 'UI Coordinates',
            'description': 'Duplo clique em coordenadas específicas',
            'icon': '🖱️',
            'color': '#6f42c1',
            'required_params': ['x_coordinate', 'y_coordinate']
        },
        
        'ui_right_click_coords': {
            'name': 'Clique Direito (X,Y)',
            'category': 'UI Coordinates',
            'description': 'Clique direito em coordenadas específicas',
            'icon': '🖱️',
            'color': '#6f42c1',
            'required_params': ['x_coordinate', 'y_coordinate']
        },
        
        # Web Automation
        'web_navigate': {
            'name': 'Web Navigate',
            'category': 'Web Automation',
            'description': 'Navegar para URL específica',
            'icon': '🌐',
            'color': '#007bff',
            'required_params': ['url']
        },
        
        'web_form_fill': {
            'name': 'Web Form Fill',
            'category': 'Web Automation',
            'description': 'Preencher formulário web automaticamente',
            'icon': '📝',
            'color': '#007bff',
            'required_params': ['form_selector', 'fields']
        },
        
        'web_scrape': {
            'name': 'Web Scrape',
            'category': 'Web Automation',
            'description': 'Extrair dados de página web',
            'icon': '📜',
            'color': '#007bff',
            'required_params': ['selector']
        },
        
        # Arquivos
        'read_file': {
            'name': 'Read File',
            'category': 'File Operations',
            'description': 'Ler conteúdo de arquivo',
            'icon': '📂',
            'color': '#fd7e14',
            'required_params': ['file_path']
        },
        
        'write_file': {
            'name': 'Write File',
            'category': 'File Operations',
            'description': 'Escrever conteúdo em arquivo',
            'icon': '💾',
            'color': '#fd7e14',
            'required_params': ['file_path', 'content']
        },
        
        # Base de Dados
        'db_query': {
            'name': 'DB Query',
            'category': 'Database',
            'description': 'Executar consulta SQL',
            'icon': '🗄️',
            'color': '#6c757d',
            'required_params': ['query']
        },
        
        # Email
        'send_email': {
            'name': 'Send Email',
            'category': 'Communication',
            'description': 'Enviar email automaticamente',
            'icon': '📧',
            'color': '#20c997',
            'required_params': ['to', 'subject', 'body']
        },
        
        # API
        'http_request': {
            'name': 'HTTP Request',
            'category': 'Web Services',
            'description': 'Fazer requisição HTTP',
            'icon': '🌐',
            'color': '#e83e8c',
            'required_params': ['url', 'method']
        },
        
        # IA
        'ai_chat': {
            'name': 'AI Chat',
            'category': 'Artificial Intelligence',
            'description': 'Conversar com inteligência artificial',
            'icon': '🤖',
            'color': '#6610f2',
            'required_params': ['prompt']
        },
        
        'ai_analyze_image': {
            'name': 'AI Analyze Image',
            'category': 'Artificial Intelligence',
            'description': 'Analisar imagem com IA',
            'icon': '👁️',
            'color': '#6610f2',
            'required_params': ['image_path', 'prompt']
        }
    }
    
    # Retornar info específica ou tentar mapear para ActivityType
    if activity_type_str in info_by_string:
        return info_by_string[activity_type_str]
    else:
        # Fallback para info básica
        try:
            activity_type = get_extended_activity_type(activity_type_str)
            return get_extended_activity_info(activity_type)
        except:
            return {
                'name': activity_type_str.replace('_', ' ').title(),
                'category': 'Other',
                'description': f'Atividade {activity_type_str}',
                'icon': '⚙️',
                'color': '#4a90e2',
                'required_params': []
            }

# Classe ExtendedWorkflow (compatibilidade)
try:
    from src.core.models import Workflow as ExtendedWorkflow
except ImportError:
    # Fallback se models básico não estiver disponível
    class ExtendedWorkflow:
        def __init__(self, name="Workflow"):
            self.name = name
            self.activities = []
            self.connections = []
            
        def add_activity(self, activity):
            self.activities.append(activity)
            
        def get_activity(self, activity_id):
            for activity in self.activities:
                if activity.id == activity_id:
                    return activity
            return None

# Exportar funções principais
__all__ = [
    'ExtendedActivityType',
    'ExtendedWorkflow', 
    'get_extended_activity_type',
    'get_extended_activity_info',
    'get_extended_activity_info_by_string'
]