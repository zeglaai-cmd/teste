"""
Sistema de Tradução para RPA Studio
Arquivo: src/core/i18n.py
"""

import json
import os
from typing import Dict, Any
from enum import Enum

class Language(Enum):
    """Idiomas suportados"""
    PT_BR = "pt_br"
    EN_US = "en_us" 
    ES_ES = "es_es"

class I18n:
    """Sistema de internacionalização"""
    
    def __init__(self):
        self.current_language = Language.PT_BR
        self.translations = {}
        self.load_translations()
    
    def load_translations(self):
        """Carregar todas as traduções"""
        
        self.translations = {
            Language.PT_BR: {
                # Interface principal
                "app_title": "RPA Studio",
                "new_workflow": "Novo Workflow",
                "activities": "Atividades",
                "properties": "Propriedades",
                "canvas": "Canvas",
                
                # Toolbar
                "new": "Novo",
                "open": "Abrir", 
                "save": "Salvar",
                "run": "Executar",
                "schedule": "Agendar",
                "validate": "Validar",
                
                # Atividades - Controle de Fluxo
                "start": "Início",
                "end": "Fim",
                "decision": "Decisão",
                "condition": "Condição",
                
                # Atividades - UI
                "ui_click": "Clique UI",
                "ui_click_coords": "Clique (X,Y)",
                "ui_type": "Digitar Texto",
                "ui_get_text": "Obter Texto",
                "ui_screenshot": "Capturar Tela",
                "ui_monitor": "Monitorar Tela",
                
                # Atividades - Email
                "email_send": "Enviar Email",
                "email_read": "Ler Email",
                "email_check": "Verificar Email",
                "email_monitor": "Monitorar Email",
                
                # Atividades - Banco de Dados
                "db_query": "Consulta BD",
                "db_get": "GET Request",
                "db_connect": "Conectar BD",
                
                # Atividades - Arquivos
                "read_file": "Ler Arquivo",
                "read_file_ai": "Ler Arquivo (IA)",
                "write_file": "Escrever Arquivo",
                
                # Propriedades
                "name": "Nome",
                "description": "Descrição", 
                "timeout": "Timeout",
                "retry_count": "Tentativas",
                "continue_on_error": "Continuar se Erro",
                "coordinates": "Coordenadas",
                "capture_coords": "Capturar Coordenadas",
                "x_coordinate": "Coordenada X",
                "y_coordinate": "Coordenada Y",
                
                # Condições
                "condition_file_exists": "Se arquivo existir",
                "condition_text_screen": "Se texto na tela",
                "condition_time": "Se horário específico",
                "condition_email_received": "Se email recebido",
                "condition_folder_changed": "Se pasta alterada",
                "condition_process_running": "Se processo executando",
                
                # Configurações
                "settings": "Configurações",
                "ai_config": "Configuração IA",
                "db_config": "Conexões BD",
                "general": "Geral",
                "language": "Idioma",
                
                # Mensagens
                "workflow_saved": "Workflow salvo com sucesso",
                "workflow_loaded": "Workflow carregado com sucesso", 
                "capture_in_3_seconds": "Captura em 3 segundos...",
                "click_to_capture": "Clique na posição desejada",
                "coordinates_captured": "Coordenadas capturadas",
                
                # Validação
                "workflow_valid": "Workflow válido",
                "missing_start": "Atividade de início não encontrada",
                "missing_end": "Atividade de fim não encontrada",
                "disconnected_activities": "Atividades desconectadas encontradas",
                
                # Categorias
                "control_flow": "Controle de Fluxo",
                "ui_automation": "Automação UI", 
                "email_automation": "Automação Email",
                "database": "Banco de Dados",
                "file_operations": "Operações de Arquivo",
                "monitoring": "Monitoramento",
                "ai_operations": "Operações IA"
            },
            
            Language.EN_US: {
                # Main interface
                "app_title": "RPA Studio",
                "new_workflow": "New Workflow",
                "activities": "Activities",
                "properties": "Properties", 
                "canvas": "Canvas",
                
                # Toolbar
                "new": "New",
                "open": "Open",
                "save": "Save", 
                "run": "Run",
                "schedule": "Schedule",
                "validate": "Validate",
                
                # Activities - Control Flow
                "start": "Start",
                "end": "End",
                "decision": "Decision",
                "condition": "Condition",
                
                # Activities - UI
                "ui_click": "UI Click",
                "ui_click_coords": "Click (X,Y)",
                "ui_type": "Type Text",
                "ui_get_text": "Get Text",
                "ui_screenshot": "Screenshot",
                "ui_monitor": "Monitor Screen",
                
                # Activities - Email
                "email_send": "Send Email",
                "email_read": "Read Email", 
                "email_check": "Check Email",
                "email_monitor": "Monitor Email",
                
                # Activities - Database
                "db_query": "DB Query",
                "db_get": "GET Request",
                "db_connect": "Connect DB",
                
                # Activities - Files
                "read_file": "Read File",
                "read_file_ai": "Read File (AI)",
                "write_file": "Write File",
                
                # Properties
                "name": "Name",
                "description": "Description",
                "timeout": "Timeout", 
                "retry_count": "Retry Count",
                "continue_on_error": "Continue on Error",
                "coordinates": "Coordinates",
                "capture_coords": "Capture Coordinates",
                "x_coordinate": "X Coordinate",
                "y_coordinate": "Y Coordinate",
                
                # Conditions
                "condition_file_exists": "If file exists",
                "condition_text_screen": "If text on screen",
                "condition_time": "If specific time",
                "condition_email_received": "If email received",
                "condition_folder_changed": "If folder changed",
                "condition_process_running": "If process running",
                
                # Settings
                "settings": "Settings",
                "ai_config": "AI Configuration",
                "db_config": "DB Connections",
                "general": "General",
                "language": "Language",
                
                # Messages
                "workflow_saved": "Workflow saved successfully",
                "workflow_loaded": "Workflow loaded successfully",
                "capture_in_3_seconds": "Capturing in 3 seconds...",
                "click_to_capture": "Click on desired position",
                "coordinates_captured": "Coordinates captured",
                
                # Validation
                "workflow_valid": "Workflow is valid",
                "missing_start": "Start activity not found",
                "missing_end": "End activity not found", 
                "disconnected_activities": "Disconnected activities found",
                
                # Categories
                "control_flow": "Control Flow",
                "ui_automation": "UI Automation",
                "email_automation": "Email Automation", 
                "database": "Database",
                "file_operations": "File Operations",
                "monitoring": "Monitoring",
                "ai_operations": "AI Operations"
            },
            
            Language.ES_ES: {
                # Interfaz principal
                "app_title": "RPA Studio",
                "new_workflow": "Nuevo Flujo",
                "activities": "Actividades",
                "properties": "Propiedades",
                "canvas": "Lienzo",
                
                # Barra de herramientas
                "new": "Nuevo",
                "open": "Abrir",
                "save": "Guardar",
                "run": "Ejecutar", 
                "schedule": "Programar",
                "validate": "Validar",
                
                # Actividades - Control de Flujo
                "start": "Inicio",
                "end": "Fin",
                "decision": "Decisión", 
                "condition": "Condición",
                
                # Actividades - UI
                "ui_click": "Clic UI",
                "ui_click_coords": "Clic (X,Y)",
                "ui_type": "Escribir Texto",
                "ui_get_text": "Obtener Texto",
                "ui_screenshot": "Capturar Pantalla",
                "ui_monitor": "Monitorear Pantalla",
                
                # Actividades - Email
                "email_send": "Enviar Email",
                "email_read": "Leer Email",
                "email_check": "Verificar Email",
                "email_monitor": "Monitorear Email",
                
                # Actividades - Base de Datos
                "db_query": "Consulta BD",
                "db_get": "Petición GET",
                "db_connect": "Conectar BD",
                
                # Actividades - Archivos
                "read_file": "Leer Archivo",
                "read_file_ai": "Leer Archivo (IA)",
                "write_file": "Escribir Archivo",
                
                # Propiedades
                "name": "Nombre",
                "description": "Descripción",
                "timeout": "Tiempo límite",
                "retry_count": "Reintentos",
                "continue_on_error": "Continuar si Error",
                "coordinates": "Coordenadas",
                "capture_coords": "Capturar Coordenadas",
                "x_coordinate": "Coordenada X",
                "y_coordinate": "Coordenada Y",
                
                # Condiciones
                "condition_file_exists": "Si archivo existe",
                "condition_text_screen": "Si texto en pantalla",
                "condition_time": "Si hora específica",
                "condition_email_received": "Si email recibido",
                "condition_folder_changed": "Si carpeta cambió",
                "condition_process_running": "Si proceso ejecutándose",
                
                # Configuraciones
                "settings": "Configuraciones",
                "ai_config": "Configuración IA",
                "db_config": "Conexiones BD", 
                "general": "General",
                "language": "Idioma",
                
                # Mensajes
                "workflow_saved": "Flujo guardado exitosamente",
                "workflow_loaded": "Flujo cargado exitosamente",
                "capture_in_3_seconds": "Capturando en 3 segundos...",
                "click_to_capture": "Haga clic en la posición deseada",
                "coordinates_captured": "Coordenadas capturadas",
                
                # Validación
                "workflow_valid": "Flujo es válido",
                "missing_start": "Actividad de inicio no encontrada",
                "missing_end": "Actividad de fin no encontrada",
                "disconnected_activities": "Actividades desconectadas encontradas",
                
                # Categorías
                "control_flow": "Control de Flujo",
                "ui_automation": "Automatización UI",
                "email_automation": "Automatización Email",
                "database": "Base de Datos", 
                "file_operations": "Operaciones de Archivo",
                "monitoring": "Monitoreo",
                "ai_operations": "Operaciones IA"
            }
        }
    
    def set_language(self, language: Language):
        """Definir idioma atual"""
        self.current_language = language
    
    def t(self, key: str, **kwargs) -> str:
        """Traduzir chave"""
        
        translations = self.translations.get(self.current_language, {})
        text = translations.get(key, key)
        
        # Substituir variáveis se fornecidas
        if kwargs:
            try:
                text = text.format(**kwargs)
            except:
                pass
        
        return text
    
    def get_available_languages(self) -> Dict[Language, str]:
        """Obter idiomas disponíveis"""
        
        return {
            Language.PT_BR: "Português (Brasil)",
            Language.EN_US: "English (US)",
            Language.ES_ES: "Español (España)"
        }

# Instância global
i18n = I18n()