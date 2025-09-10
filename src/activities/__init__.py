"""
Activities Package
Arquivo: src/activities/__init__.py
"""

# === IMPORTS PRINCIPAIS ===
try:
    # Atividades básicas
    from .basic import (
        execute_log_message_activity,
        execute_delay_activity,
        execute_set_variable_activity,
        execute_get_variable_activity
    )
    
    # Automação UI
    from .ui_automation import (
        execute_ui_click_activity,
        execute_ui_type_activity,
        execute_ui_get_text_activity,
        execute_ui_screenshot_activity
    )
    
    # Automação Web
    from .web_automation import (
        execute_web_navigate_activity,
        execute_web_click_activity,
        execute_web_type_activity,
        execute_web_get_text_activity
    )
    
    # File Handling
    from .file_handling import (
        execute_read_file_activity,
        execute_write_file_activity,
        execute_excel_read_activity,
        execute_excel_write_activity,
        execute_pdf_read_activity,
        execute_pdf_create_activity
    )
    
    # AI Integration
    from .ai_integration import (
        execute_ai_chat_activity,
        execute_ai_analyze_text_activity,
        execute_ai_extract_data_activity,
        execute_ai_translate_activity
    )
    
    # Flow Control
    from .flow_control import (
        execute_if_activity,
        execute_loop_activity,
        execute_try_catch_activity,
        execute_wait_activity
    )
    
    IMPORTS_SUCCESSFUL = True
    
except ImportError as e:
    print(f"⚠️ Erro ao importar atividades: {e}")
    IMPORTS_SUCCESSFUL = False

# === REGISTRY DE ATIVIDADES ===
ACTIVITY_REGISTRY = {}

if IMPORTS_SUCCESSFUL:
    ACTIVITY_REGISTRY = {
        # === BÁSICAS ===
        'log_message': execute_log_message_activity,
        'delay': execute_delay_activity,
        'set_variable': execute_set_variable_activity,
        'get_variable': execute_get_variable_activity,
        
        # === UI AUTOMATION ===
        'ui_click': execute_ui_click_activity,
        'ui_type': execute_ui_type_activity,
        'ui_get_text': execute_ui_get_text_activity,
        'ui_screenshot': execute_ui_screenshot_activity,
        
        # === WEB AUTOMATION ===
        'web_navigate': execute_web_navigate_activity,
        'web_click': execute_web_click_activity,
        'web_type': execute_web_type_activity,
        'web_get_text': execute_web_get_text_activity,
        
        # === FILE HANDLING ===
        'read_file': execute_read_file_activity,
        'write_file': execute_write_file_activity,
        'excel_read': execute_excel_read_activity,
        'excel_write': execute_excel_write_activity,
        'pdf_read': execute_pdf_read_activity,
        'pdf_create': execute_pdf_create_activity,
        
        # === AI INTEGRATION ===
        'ai_chat': execute_ai_chat_activity,
        'ai_analyze_text': execute_ai_analyze_text_activity,
        'ai_extract_data': execute_ai_extract_data_activity,
        'ai_translate': execute_ai_translate_activity,
        
        # === FLOW CONTROL ===
        'if_condition': execute_if_activity,
        'loop': execute_loop_activity,
        'try_catch': execute_try_catch_activity,
        'wait': execute_wait_activity
    }

def get_activity_function(activity_type: str):
    """
    Obter função de execução para tipo de atividade
    
    Args:
        activity_type: Tipo da atividade
    
    Returns:
        Função de execução ou None se não encontrada
    """
    return ACTIVITY_REGISTRY.get(activity_type)

def get_available_activities():
    """Obter lista de atividades disponíveis"""
    return list(ACTIVITY_REGISTRY.keys())

def register_activity(activity_type: str, execute_function):
    """
    Registrar nova atividade
    
    Args:
        activity_type: Tipo da atividade
        execute_function: Função de execução
    """
    ACTIVITY_REGISTRY[activity_type] = execute_function

# === METADADOS ===
__version__ = "1.0.0"
__all__ = [
    'ACTIVITY_REGISTRY',
    'get_activity_function',
    'get_available_activities',
    'register_activity'
]