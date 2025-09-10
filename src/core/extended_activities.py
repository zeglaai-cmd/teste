"""
Atividades Estendidas COMPLETAS com todas as propriedades
Arquivo: src/core/extended_activities_complete.py
"""

from enum import Enum
from typing import Dict, Any, List

class ExtendedActivityType(Enum):
    """Tipos de atividades estendidas"""
    
    # Controle de Fluxo
    START = "start"
    END = "end"
    CONDITION = "condition"
    
    # UI e Coordenadas
    UI_CLICK_COORDS = "ui_click_coords"
    UI_MONITOR = "ui_monitor"
    UI_SCREENSHOT = "ui_screenshot"
    
    # Email
    EMAIL_SEND = "email_send"
    EMAIL_READ = "email_read"
    EMAIL_CHECK = "email_check"
    EMAIL_MONITOR = "email_monitor"
    
    # Banco de Dados
    DB_QUERY = "db_query"
    DB_GET_REQUEST = "db_get_request"
    
    # Arquivos com IA
    READ_FILE_AI = "read_file_ai"
    
    # Monitoramento
    MONITOR_FOLDER = "monitor_folder"
    MONITOR_PROCESS = "monitor_process"

def get_extended_activity_info(activity_type: str) -> Dict[str, Any]:
    """Obter informações COMPLETAS das atividades"""
    
    activities_info = {
        "start": {
            "name": "Início",
            "description": "Ponto de início do workflow",
            "category": "Controle de Fluxo",
            "icon": "🟢",
            "color": "#28a745",
            "has_properties": False,
            "fixed_name": True,
            "required_params": []
        },
        
        "end": {
            "name": "Fim",
            "description": "Ponto de fim do workflow",
            "category": "Controle de Fluxo",
            "icon": "🔴",
            "color": "#dc3545",
            "has_properties": False,
            "fixed_name": True,
            "required_params": []
        },
        
        "condition": {
            "name": "Condição",
            "description": "Condição com opções predefinidas",
            "category": "Controle de Fluxo",
            "icon": "💎",
            "color": "#ffc107",
            "has_properties": True,
            "required_params": ["condition_type", "condition_value"],
            "condition_types": [
                {"id": "file_exists", "name": "Se arquivo existir"},
                {"id": "text_screen", "name": "Se texto na tela"},
                {"id": "specific_time", "name": "Se horário específico"},
                {"id": "email_received", "name": "Se email recebido"},
                {"id": "folder_changed", "name": "Se pasta alterada"},
                {"id": "process_running", "name": "Se processo executando"}
            ]
        },
        
        "ui_click_coords": {
            "name": "Clique (X,Y)",
            "description": "Clique em coordenadas específicas da tela",
            "category": "Interface",
            "icon": "🖱️",
            "color": "#6f42c1",
            "has_properties": True,
            "capture_coordinates": True,
            "required_params": ["x_coordinate", "y_coordinate"],
            "properties": {
                "x_coordinate": {"type": "coordinate", "default": "100", "min": 0, "max": 9999},
                "y_coordinate": {"type": "coordinate", "default": "100", "min": 0, "max": 9999},
                "button": {"type": "choice", "default": "left", "choices": ["left", "right", "middle"]},
                "wait_before": {"type": "number", "default": "0", "min": 0, "max": 60, "unit": "seconds"},
                "wait_after": {"type": "number", "default": "0", "min": 0, "max": 60, "unit": "seconds"},
                "double_click": {"type": "boolean", "default": False}
            }
        },
        
        "ui_monitor": {
            "name": "Monitorar Tela",
            "description": "Monitorar mudanças na tela",
            "category": "Monitoramento",
            "icon": "👁️",
            "color": "#17a2b8",
            "has_properties": True,
            "required_params": ["monitor_type", "target_value"],
            "properties": {
                "monitor_type": {
                    "type": "choice",
                    "default": "text_change",
                    "choices": [
                        {"id": "text_change", "name": "Mudança de texto"},
                        {"id": "color_change", "name": "Mudança de cor"},
                        {"id": "image_appear", "name": "Imagem aparecer"},
                        {"id": "element_visible", "name": "Elemento visível"}
                    ]
                },
                "target_value": {"type": "text", "default": ""},
                "region_x": {"type": "coordinate", "default": "0"},
                "region_y": {"type": "coordinate", "default": "0"},
                "region_width": {"type": "number", "default": "0"},
                "region_height": {"type": "number", "default": "0"},
                "timeout": {"type": "number", "default": "30", "unit": "seconds"},
                "check_interval": {"type": "number", "default": "1", "unit": "seconds"}
            }
        },
        
        "ui_screenshot": {
            "name": "Capturar Tela",
            "description": "Capturar screenshot da tela",
            "category": "Interface",
            "icon": "📸",
            "color": "#6c757d",
            "has_properties": True,
            "required_params": ["save_path"],
            "properties": {
                "save_path": {"type": "file_path", "default": "screenshot.png"},
                "screenshot_type": {
                    "type": "choice",
                    "default": "full_screen",
                    "choices": [
                        {"id": "full_screen", "name": "Tela completa"},
                        {"id": "active_window", "name": "Janela ativa"},
                        {"id": "region", "name": "Região específica"}
                    ]
                },
                "region_x": {"type": "coordinate", "default": "0"},
                "region_y": {"type": "coordinate", "default": "0"},
                "region_width": {"type": "number", "default": "0"},
                "region_height": {"type": "number", "default": "0"},
                "image_format": {
                    "type": "choice",
                    "default": "png",
                    "choices": ["png", "jpg", "bmp", "gif"]
                },
                "quality": {"type": "number", "default": "95", "min": 1, "max": 100}
            }
        },
        
        "email_send": {
            "name": "Enviar Email",
            "description": "Enviar email automaticamente",
            "category": "Email",
            "icon": "📧",
            "color": "#20c997",
            "has_properties": True,
            "required_params": ["to", "subject", "body"],
            "properties": {
                "email_connection": {"type": "connection", "connection_type": "email"},
                "to": {"type": "email", "default": "destinatario@email.com"},
                "cc": {"type": "text", "default": ""},
                "bcc": {"type": "text", "default": ""},
                "subject": {"type": "text", "default": "Assunto do email"},
                "body": {"type": "long_text", "default": "Conteúdo do email"},
                "attachments": {"type": "file_list", "default": ""},
                "priority": {
                    "type": "choice",
                    "default": "normal",
                    "choices": ["low", "normal", "high"]
                },
                "send_as_html": {"type": "boolean", "default": False},
                "request_receipt": {"type": "boolean", "default": False}
            }
        },
        
        "email_read": {
            "name": "Ler Email",
            "description": "Ler emails da caixa de entrada",
            "category": "Email",
            "icon": "📨",
            "color": "#20c997",
            "has_properties": True,
            "required_params": ["email_connection", "folder"],
            "properties": {
                "email_connection": {"type": "connection", "connection_type": "email"},
                "folder": {"type": "text", "default": "INBOX"},
                "read_option": {
                    "type": "choice",
                    "default": "unread_only",
                    "choices": [
                        {"id": "unread_only", "name": "Apenas não lidos"},
                        {"id": "all", "name": "Todos os emails"},
                        {"id": "by_date", "name": "Por data"},
                        {"id": "by_sender", "name": "Por remetente"}
                    ]
                },
                "limit": {"type": "number", "default": "10", "min": 1, "max": 1000},
                "mark_as_read": {"type": "boolean", "default": True},
                "download_attachments": {"type": "boolean", "default": False},
                "attachment_folder": {"type": "folder_path", "default": ""},
                "output_variable": {"type": "variable", "default": "${emails}"}
            }
        },
        
        "email_check": {
            "name": "Verificar Email",
            "description": "Verificar se email específico foi recebido",
            "category": "Email",
            "icon": "✉️",
            "color": "#20c997",
            "has_properties": True,
            "required_params": ["email_connection", "check_criteria"],
            "properties": {
                "email_connection": {"type": "connection", "connection_type": "email"},
                "check_criteria": {
                    "type": "choice",
                    "default": "subject_contains",
                    "choices": [
                        {"id": "subject_contains", "name": "Assunto contém"},
                        {"id": "sender_is", "name": "Remetente é"},
                        {"id": "body_contains", "name": "Corpo contém"},
                        {"id": "has_attachment", "name": "Possui anexo"}
                    ]
                },
                "criteria_value": {"type": "text", "default": ""},
                "folder": {"type": "text", "default": "INBOX"},
                "timeout": {"type": "number", "default": "60", "unit": "seconds"},
                "output_variable": {"type": "variable", "default": "${email_found}"}
            }
        },
        
        "email_monitor": {
            "name": "Monitorar Email",
            "description": "Monitorar chegada de novos emails",
            "category": "Monitoramento",
            "icon": "📬",
            "color": "#fd7e14",
            "has_properties": True,
            "required_params": ["email_connection", "monitor_interval"],
            "properties": {
                "email_connection": {"type": "connection", "connection_type": "email"},
                "monitor_interval": {"type": "number", "default": "60", "unit": "seconds"},
                "folder": {"type": "text", "default": "INBOX"},
                "filter_sender": {"type": "email", "default": ""},
                "filter_subject": {"type": "text", "default": ""},
                "action_on_receive": {
                    "type": "choice",
                    "default": "continue",
                    "choices": ["continue", "stop_workflow", "trigger_event"]
                },
                "max_monitoring_time": {"type": "number", "default": "3600", "unit": "seconds"}
            }
        },
        
        "db_query": {
            "name": "Consulta SQL",
            "description": "Executar consulta SQL no banco de dados",
            "category": "Banco de Dados",
            "icon": "🗄️",
            "color": "#495057",
            "has_properties": True,
            "required_params": ["db_connection", "query"],
            "properties": {
                "db_connection": {"type": "connection", "connection_type": "database"},
                "query_type": {
                    "type": "choice",
                    "default": "select",
                    "choices": [
                        {"id": "select", "name": "SELECT (consulta)"},
                        {"id": "insert", "name": "INSERT (inserir)"},
                        {"id": "update", "name": "UPDATE (atualizar)"},
                        {"id": "delete", "name": "DELETE (deletar)"},
                        {"id": "custom", "name": "SQL customizado"}
                    ]
                },
                "query": {"type": "sql", "default": "SELECT * FROM tabela"},
                "parameters": {"type": "json", "default": "{}"},
                "timeout": {"type": "number", "default": "30", "unit": "seconds"},
                "fetch_mode": {
                    "type": "choice",
                    "default": "all",
                    "choices": ["all", "one", "many"]
                },
                "output_variable": {"type": "variable", "default": "${query_result}"}
            }
        },
        
        "db_get_request": {
            "name": "GET Request",
            "description": "Fazer requisição GET para API",
            "category": "Banco de Dados",
            "icon": "🌐",
            "color": "#007bff",
            "has_properties": True,
            "required_params": ["url"],
            "properties": {
                "url": {"type": "url", "default": "https://api.exemplo.com/dados"},
                "method": {
                    "type": "choice",
                    "default": "GET",
                    "choices": ["GET", "POST", "PUT", "DELETE", "PATCH"]
                },
                "headers": {"type": "json", "default": "{\"Content-Type\": \"application/json\"}"},
                "parameters": {"type": "json", "default": "{}"},
                "body": {"type": "json", "default": "{}"},
                "timeout": {"type": "number", "default": "30", "unit": "seconds"},
                "verify_ssl": {"type": "boolean", "default": True},
                "follow_redirects": {"type": "boolean", "default": True},
                "output_variable": {"type": "variable", "default": "${api_response}"}
            }
        },
        
        "read_file_ai": {
            "name": "Ler Arquivo (IA)",
            "description": "Ler arquivo e extrair informações específicas com IA",
            "category": "Inteligência Artificial",
            "icon": "🤖",
            "color": "#6610f2",
            "has_properties": True,
            "required_params": ["file_path", "ai_prompt"],
            "properties": {
                "file_path": {"type": "file_path", "default": "documento.pdf"},
                "ai_connection": {"type": "connection", "connection_type": "ai"},
                "extraction_type": {
                    "type": "choice",
                    "default": "specific_data",
                    "choices": [
                        {"id": "specific_data", "name": "Dados específicos"},
                        {"id": "summary", "name": "Resumo do conteúdo"},
                        {"id": "key_points", "name": "Pontos principais"},
                        {"id": "structured_data", "name": "Dados estruturados"},
                        {"id": "custom_prompt", "name": "Prompt personalizado"}
                    ]
                },
                "ai_prompt": {"type": "long_text", "default": "Extrair nome, email e telefone deste documento"},
                "output_format": {
                    "type": "choice",
                    "default": "json",
                    "choices": ["json", "text", "csv", "xml"]
                },
                "model_temperature": {"type": "number", "default": "0.3", "min": 0, "max": 2},
                "max_tokens": {"type": "number", "default": "1000", "min": 1, "max": 8000},
                "output_variable": {"type": "variable", "default": "${extracted_data}"}
            }
        },
        
        "monitor_folder": {
            "name": "Monitorar Pasta",
            "description": "Monitorar mudanças em pasta específica",
            "category": "Monitoramento",
            "icon": "📁",
            "color": "#fd7e14",
            "has_properties": True,
            "required_params": ["folder_path", "monitor_type"],
            "properties": {
                "folder_path": {"type": "folder_path", "default": "C:\\Pasta\\Monitorada"},
                "monitor_type": {
                    "type": "choice",
                    "default": "file_created",
                    "choices": [
                        {"id": "file_created", "name": "Arquivo criado"},
                        {"id": "file_modified", "name": "Arquivo modificado"},
                        {"id": "file_deleted", "name": "Arquivo deletado"},
                        {"id": "any_change", "name": "Qualquer mudança"}
                    ]
                },
                "file_filter": {"type": "text", "default": "*.*"},
                "recursive": {"type": "boolean", "default": False},
                "ignore_hidden": {"type": "boolean", "default": True},
                "timeout": {"type": "number", "default": "300", "unit": "seconds"},
                "action_on_change": {
                    "type": "choice",
                    "default": "continue",
                    "choices": ["continue", "stop_workflow", "trigger_event"]
                },
                "output_variable": {"type": "variable", "default": "${file_changes}"}
            }
        },
        
        "monitor_process": {
            "name": "Monitorar Processo",
            "description": "Monitorar processos do sistema operacional",
            "category": "Monitoramento",
            "icon": "⚙️",
            "color": "#6c757d",
            "has_properties": True,
            "required_params": ["process_name", "monitor_action"],
            "properties": {
                "process_name": {"type": "text", "default": "notepad.exe"},
                "monitor_action": {
                    "type": "choice",
                    "default": "wait_start",
                    "choices": [
                        {"id": "wait_start", "name": "Aguardar iniciar"},
                        {"id": "wait_stop", "name": "Aguardar parar"},
                        {"id": "check_running", "name": "Verificar se rodando"},
                        {"id": "get_info", "name": "Obter informações"}
                    ]
                },
                "timeout": {"type": "number", "default": "60", "unit": "seconds"},
                "check_interval": {"type": "number", "default": "5", "unit": "seconds"},
                "match_partial": {"type": "boolean", "default": False},
                "case_sensitive": {"type": "boolean", "default": False},
                "output_variable": {"type": "variable", "default": "${process_info}"}
            }
        }
    }
    
    return activities_info.get(activity_type, {
        "name": activity_type.replace("_", " ").title(),
        "description": f"Atividade {activity_type}",
        "category": "Outras",
        "icon": "⚙️",
        "color": "#6c757d",
        "has_properties": True,
        "required_params": [],
        "properties": {}
    })

def get_default_parameters(activity_type: str) -> Dict[str, Any]:
    """Obter parâmetros padrão COMPLETOS para atividade"""
    
    activity_info = get_extended_activity_info(activity_type)
    properties = activity_info.get("properties", {})
    
    # Gerar parâmetros padrão baseado nas propriedades
    defaults = {}
    for prop_name, prop_config in properties.items():
        defaults[prop_name] = prop_config.get("default", "")
    
    # Fallbacks para atividades antigas
    if not defaults:
        fallback_defaults = {
            "start": {},
            "end": {},
            
            "condition": {
                "condition_type": "file_exists",
                "condition_value": "arquivo.txt",
                "true_path": "Continuar",
                "false_path": "Parar"
            },
            
            "ui_click_coords": {
                "x_coordinate": "100",
                "y_coordinate": "100",
                "button": "left",
                "wait_before": "0",
                "wait_after": "0"
            }
        }
        
        defaults = fallback_defaults.get(activity_type, {"value": "valor padrão"})
    
    return defaults

def get_property_editor_type(property_config: Dict[str, Any]) -> str:
    """Determinar tipo de editor para propriedade"""
    
    prop_type = property_config.get("type", "text")
    
    editor_types = {
        "coordinate": "coordinate_editor",
        "number": "number_editor", 
        "boolean": "boolean_editor",
        "choice": "choice_editor",
        "text": "text_editor",
        "long_text": "text_area_editor",
        "email": "email_editor",
        "url": "url_editor",
        "file_path": "file_editor",
        "folder_path": "folder_editor",
        "json": "json_editor",
        "sql": "sql_editor",
        "variable": "variable_editor",
        "connection": "connection_editor"
    }
    
    return editor_types.get(prop_type, "text_editor")

def validate_activity_parameters(activity_type: str, parameters: Dict[str, Any]) -> List[str]:
    """Validar parâmetros da atividade"""
    
    errors = []
    activity_info = get_extended_activity_info(activity_type)
    required_params = activity_info.get("required_params", [])
    properties = activity_info.get("properties", {})
    
    # Verificar parâmetros obrigatórios
    for param in required_params:
        if param not in parameters or not parameters[param]:
            param_display = param.replace("_", " ").title()
            errors.append(f"Parâmetro obrigatório '{param_display}' não definido")
    
    # Validar tipos e valores
    for param_name, param_value in parameters.items():
        if param_name in properties:
            prop_config = properties[param_name]
            prop_type = prop_config.get("type", "text")
            
            # Validar números
            if prop_type in ["number", "coordinate"]:
                try:
                    value = float(param_value)
                    min_val = prop_config.get("min")
                    max_val = prop_config.get("max")
                    
                    if min_val is not None and value < min_val:
                        errors.append(f"'{param_name}': valor {value} menor que mínimo {min_val}")
                    if max_val is not None and value > max_val:
                        errors.append(f"'{param_name}': valor {value} maior que máximo {max_val}")
                        
                except ValueError:
                    errors.append(f"'{param_name}': valor '{param_value}' não é um número válido")
            
            # Validar emails
            elif prop_type == "email":
                if param_value and "@" not in param_value:
                    errors.append(f"'{param_name}': email '{param_value}' inválido")
            
            # Validar URLs
            elif prop_type == "url":
                if param_value and not param_value.startswith(("http://", "https://")):
                    errors.append(f"'{param_name}': URL '{param_value}' deve começar com http:// ou https://")
    
    return errors