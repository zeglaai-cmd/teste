"""
Correção do Carregamento de Parâmetros - VERSÃO CORRIGIDA
Arquivo: src/ui/pages/ultimate_designer_params_fixed.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import json
import logging
import traceback
from typing import Dict, List, Any, Optional

# Imports originais mantidos
try:
    from src.core.models_extended_complete import (
        ExtendedWorkflow, get_extended_activity_type, 
        get_extended_activity_info as get_extended_activity_info_orig, 
        get_extended_activity_info_by_string
    )
    EXTENDED_MODELS_AVAILABLE = True
    print("✅ Models estendidos COMPLETOS carregados")
except ImportError:
    from src.core.models import Workflow as ExtendedWorkflow, get_activity_type as get_extended_activity_type, get_activity_info as get_extended_activity_info_orig
    def get_extended_activity_info_by_string(activity_type_str):
        return {'name': activity_type_str, 'icon': '⚙️', 'color': '#4a90e2'}
    EXTENDED_MODELS_AVAILABLE = False
    print("⚠️ Models estendidos não disponíveis, usando básicos")

from src.core.models import Activity, ActivityType, ActivityStatus

# Import do Complete Property Panel
try:
    from src.ui.components.complete_property_panel import CompletePropertyPanel
    COMPLETE_PROPERTY_PANEL_AVAILABLE = True
    print("✅ CompletePropertyPanel carregado")
except ImportError:
    print("❌ CompletePropertyPanel não encontrado")
    COMPLETE_PROPERTY_PANEL_AVAILABLE = False

# Outros componentes originais
try:
    from src.ui.components.workflow_header import WorkflowHeader
    WORKFLOW_HEADER_AVAILABLE = True
except ImportError:
    WORKFLOW_HEADER_AVAILABLE = False

try:
    from src.ui.components.enhanced_activity_palette import EnhancedActivityPalette
    ENHANCED_PALETTE_AVAILABLE = True
except ImportError:
    ENHANCED_PALETTE_AVAILABLE = False

try:
    from src.ui.components.workflow_canvas import WorkflowCanvas
    CANVAS_AVAILABLE = True
except ImportError:
    CANVAS_AVAILABLE = False

class UltimateDesignerPage(QWidget):
    """Ultimate Designer com carregamento CORRETO de parâmetros"""
    
    # Sinais originais
    workflow_changed = Signal()
    activity_selected = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger("ultimate_designer_page")
        self.logger.info("🎨 Ultimate Designer com parâmetros CORRIGIDOS inicializando...")
        
        # Estado original
        self.current_workflow: Optional[ExtendedWorkflow] = None
        self.selected_activity: Optional[Activity] = None
        self.unsaved_changes = False
        
        # === NOVAS FUNCIONALIDADES ===
        self.connection_mode = False
        self.connections = []
        
        # Inicializar atributos
        self.workflow_header = None
        self.activity_palette = None
        self.property_panel = None
        self.canvas = None
        self.simple_name_edit = None
        self.activity_count_label = None
        
        try:
            self.setup_ui()
            self.connect_signals()
            self.new_workflow()
            
            self.logger.info("✅ Ultimate Designer com parâmetros CORRIGIDOS inicializado")
            
        except Exception as e:
            self.logger.error(f"❌ Erro na inicialização: {e}")
            self.show_error_interface(f"Erro na inicialização: {str(e)}")
    
    def show_error_interface(self, error_message: str):
        """Mostrar interface de erro"""
        
        layout = QVBoxLayout(self)
        
        error_icon = QLabel("❌")
        error_icon.setAlignment(Qt.AlignCenter)
        error_icon.setStyleSheet("font-size: 48px; color: #d9534f; margin: 20px;")
        
        error_label = QLabel("Ultimate Designer - Erro")
        error_label.setAlignment(Qt.AlignCenter)
        error_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #d9534f;")
        
        details_label = QLabel(error_message)
        details_label.setAlignment(Qt.AlignCenter)
        details_label.setWordWrap(True)
        details_label.setStyleSheet("color: #7a7a7a; margin: 10px; padding: 20px;")
        
        layout.addStretch()
        layout.addWidget(error_icon)
        layout.addWidget(error_label)
        layout.addWidget(details_label)
        layout.addStretch()
    
    def setup_ui(self):
        """Configurar interface"""
        
        # Layout principal original
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(6)
        
        # === CABEÇALHO MELHORADO ===
        if WORKFLOW_HEADER_AVAILABLE:
            try:
                self.workflow_header = WorkflowHeader()
                custom_header = self.create_enhanced_header()
                main_layout.addWidget(custom_header)
                self.logger.debug("✅ WorkflowHeader carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no WorkflowHeader: {e}")
                custom_header = self.create_enhanced_header()
                main_layout.addWidget(custom_header)
        else:
            custom_header = self.create_enhanced_header()
            main_layout.addWidget(custom_header)
        
        # === ÁREA PRINCIPAL ===
        content_layout = QHBoxLayout()
        content_layout.setSpacing(6)
        
        # Painel esquerdo
        if ENHANCED_PALETTE_AVAILABLE:
            try:
                self.activity_palette = EnhancedActivityPalette()
                left_panel = self.create_left_panel()
                content_layout.addWidget(left_panel)
                self.logger.debug("✅ EnhancedActivityPalette carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no EnhancedActivityPalette: {e}")
                left_panel = self.create_expanded_palette()
                content_layout.addWidget(left_panel)
        else:
            left_panel = self.create_expanded_palette()
            content_layout.addWidget(left_panel)
        
        # Canvas central
        center_frame = QFrame()
        center_frame.setObjectName("centerFrame")
        center_frame.setFrameStyle(QFrame.StyledPanel)
        
        center_layout = QVBoxLayout(center_frame)
        center_layout.setContentsMargins(0, 0, 0, 0)
        
        if CANVAS_AVAILABLE:
            try:
                self.canvas = WorkflowCanvas()
                center_layout.addWidget(self.canvas)
                self.logger.debug("✅ WorkflowCanvas carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no WorkflowCanvas: {e}")
                self.canvas = self.create_enhanced_canvas()
                center_layout.addWidget(self.canvas)
        else:
            self.canvas = self.create_enhanced_canvas()
            center_layout.addWidget(self.canvas)
        
        content_layout.addWidget(center_frame, 1)
        
        # Painel direito
        if COMPLETE_PROPERTY_PANEL_AVAILABLE:
            try:
                self.property_panel = CompletePropertyPanel()
                right_panel = self.create_right_panel()
                content_layout.addWidget(right_panel)
                self.logger.debug("✅ CompletePropertyPanel carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no CompletePropertyPanel: {e}")
                right_panel = self.create_enhanced_property_panel()
                content_layout.addWidget(right_panel)
        else:
            right_panel = self.create_enhanced_property_panel()
            content_layout.addWidget(right_panel)
        
        main_layout.addLayout(content_layout)
        self.apply_styles()
    
    def create_enhanced_header(self):
        """Criar cabeçalho melhorado"""
        
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border: 1px solid #3c3c3c;
                border-radius: 6px;
            }
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(15)
        
        # Info lado a lado
        info_layout = QHBoxLayout()
        
        workflow_icon = QLabel("📋")
        workflow_icon.setStyleSheet("font-size: 20px;")
        info_layout.addWidget(workflow_icon)
        
        name_label = QLabel("Nome:")
        name_label.setStyleSheet("color: #ffffff; font-size: 12px;")
        self.simple_name_edit = QLineEdit("Novo Workflow")
        self.simple_name_edit.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: 1px solid #5a5a5a;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
                color: #ffffff;
                padding: 4px 8px;
                min-width: 200px;
            }
            QLineEdit:focus {
                border-color: #4a90e2;
            }
        """)
        self.simple_name_edit.textChanged.connect(self.on_simple_name_changed)
        
        info_layout.addWidget(name_label)
        info_layout.addWidget(self.simple_name_edit)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.VLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("color: #5a5a5a;")
        info_layout.addWidget(separator)
        
        count_label = QLabel("Atividades:")
        count_label.setStyleSheet("color: #5a5a5a; font-size: 12px;")
        self.activity_count_label = QLabel("0")
        self.activity_count_label.setStyleSheet("""
            QLabel {
                background-color: #4a90e2;
                color: white;
                font-weight: bold;
                padding: 4px 8px;
                border-radius: 10px;
                min-width: 20px;
                text-align: center;
            }
        """)
        
        info_layout.addWidget(count_label)
        info_layout.addWidget(self.activity_count_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        # Controles
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(8)
        
        self.connect_btn = QPushButton("🔗 Conectar")
        self.connect_btn.setCheckable(True)
        self.connect_btn.clicked.connect(self.toggle_connection_mode)
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                font-weight: 600;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
            QPushButton:checked {
                background-color: #007bff;
            }
        """)
        controls_layout.addWidget(self.connect_btn)
        
        run_btn = QPushButton("▶️ Executar")
        run_btn.clicked.connect(self.run_workflow)
        run_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                font-weight: 600;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        controls_layout.addWidget(run_btn)
        
        save_btn = QPushButton("💾 Salvar")
        save_btn.clicked.connect(self.save_workflow)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                font-weight: 600;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #138496;
            }
        """)
        controls_layout.addWidget(save_btn)
        
        layout.addLayout(controls_layout)
        
        return header
    
    def create_expanded_palette(self):
        """Paleta expandida"""
        
        panel = QFrame()
        panel.setMinimumWidth(280)
        panel.setMaximumWidth(350)
        
        layout = QVBoxLayout(panel)
        
        title = QLabel("🎭 Todas as Atividades")
        title.setStyleSheet("font-weight: bold; padding: 8px; background-color: #4a90e2; color: white;")
        layout.addWidget(title)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        buttons_widget = QWidget()
        buttons_layout = QVBoxLayout(buttons_widget)
        
        categories = {
            "🎯 Controle de Fluxo": [
                ("🟢 Início", "start"),
                ("🔴 Fim", "end"), 
                ("💎 Condição", "condition"),
            ],
            
            "🖱️ UI com Coordenadas": [
                ("🖱️ Clique (X,Y)", "ui_click_coords"),
                ("🖱️ Duplo Clique (X,Y)", "ui_double_click_coords"),
                ("🖱️ Clique Direito (X,Y)", "ui_right_click_coords"),
            ],
            
            "🖥️ Interface de Usuário": [
                ("🖱️ UI Click", "ui_click"),
                ("⌨️ UI Type", "ui_type"),
                ("📄 UI Get Text", "ui_get_text"),
                ("👁️ Monitorar Tela", "ui_monitor"),
                ("📸 Capturar Tela", "ui_screenshot"),
            ],
            
            "🌐 Web Automation": [
                ("🌐 Web Navigate", "web_navigate"),
                ("📝 Web Form Fill", "web_form_fill"),
                ("📜 Web Scrape", "web_scrape"),
            ],
            
            "📧 Automação de Email": [
                ("📧 Enviar Email", "email_send"),
                ("📨 Ler Email", "email_read"),
                ("✉️ Verificar Email", "email_check"),
                ("📬 Monitorar Email", "email_monitor"),
            ],
            
            "🗄️ Banco de Dados": [
                ("🗄️ Consulta SQL", "db_query"),
                ("🌐 GET Request", "db_get_request"),
            ],
            
            "🤖 Inteligência Artificial": [
                ("🤖 AI Chat", "ai_chat"),
                ("👁️ AI Analyze Image", "ai_analyze_image"),
                ("📄 Ler Arquivo (IA)", "read_file_ai"),
            ],
            
            "📊 Monitoramento": [
                ("📁 Monitorar Pasta", "monitor_folder"),
                ("⚙️ Monitorar Processo", "monitor_process"),
            ],
            
            "📁 Arquivos": [
                ("📂 Read File", "read_file"),
                ("💾 Write File", "write_file"),
            ],
            
            "📝 Básicas": [
                ("📝 Log Message", "log_message"),
                ("⏱️ Delay", "delay"),
                ("📊 Set Variable", "set_variable"),
                ("🔄 Get Variable", "get_variable"),
            ]
        }
        
        for category_name, activities in categories.items():
            category_header = QLabel(category_name)
            category_header.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    color: #4a90e2;
                    padding: 6px 4px 2px 4px;
                    font-size: 12px;
                }
            """)
            buttons_layout.addWidget(category_header)
            
            for name, activity_type in activities:
                btn = QPushButton(name)
                
                try:
                    activity_info = get_extended_activity_info_by_string(activity_type)
                    btn.setToolTip(activity_info.get('description', f'Atividade {activity_type}'))
                except:
                    btn.setToolTip(f'Atividade {activity_type}')
                
                btn.clicked.connect(lambda checked, t=activity_type: self.safe_add_activity_from_type(t))
                btn.setMinimumHeight(32)
                btn.setStyleSheet("""
                    QPushButton {
                        text-align: left;
                        padding: 6px 12px;
                        border: 1px solid #4c4c4c;
                        border-radius: 4px;
                        background-color: #3c3c3c;
                        color: #ffffff;
                        margin: 1px;
                    }
                    QPushButton:hover {
                        background-color: #4a4a4a;
                        border-color: #4a90e2;
                    }
                    QPushButton:pressed {
                        background-color: #4a90e2;
                    }
                """)
                buttons_layout.addWidget(btn)
        
        buttons_layout.addStretch()
        
        scroll.setWidget(buttons_widget)
        layout.addWidget(scroll)
        
        return panel
    
    def create_enhanced_canvas(self):
        """Canvas melhorado"""
        
        canvas_widget = QWidget()
        canvas_layout = QVBoxLayout(canvas_widget)
        canvas_layout.setContentsMargins(0, 0, 0, 0)
        
        canvas_header = QWidget()
        canvas_header.setFixedHeight(40)
        canvas_header.setStyleSheet("background-color: #f8f9fa; border-bottom: 1px solid #dee2e6;")
        
        header_layout = QHBoxLayout(canvas_header)
        header_layout.setContentsMargins(12, 8, 12, 8)
        
        canvas_title = QLabel("🎨 Canvas do Fluxograma")
        canvas_title.setStyleSheet("font-weight: 600; color: #495057;")
        header_layout.addWidget(canvas_title)
        
        header_layout.addStretch()
        
        self.connection_status = QLabel("")
        self.connection_status.setStyleSheet("color: #007bff; font-weight: 600; font-size: 12px;")
        header_layout.addWidget(self.connection_status)
        
        canvas_layout.addWidget(canvas_header)
        
        self.canvas_area = QScrollArea()
        self.canvas_area.setWidgetResizable(True)
        
        self.flowchart_canvas = EnhancedFlowchartCanvas()
        self.flowchart_canvas.activity_selected.connect(self.on_activity_selected)
        self.flowchart_canvas.connection_requested.connect(self.create_connection)
        self.canvas_area.setWidget(self.flowchart_canvas)
        
        canvas_layout.addWidget(self.canvas_area)
        
        return canvas_widget
    
    def create_enhanced_property_panel(self):
        """Painel de propriedades melhorado"""
        
        panel = QFrame()
        panel.setMinimumWidth(320)
        
        layout = QVBoxLayout(panel)
        
        title = QLabel("⚙️ Propriedades")
        title.setStyleSheet("font-weight: bold; padding: 8px; background-color: #4a90e2; color: white;")
        layout.addWidget(title)
        
        self.properties_scroll = QScrollArea()
        self.properties_scroll.setWidgetResizable(True)
        
        self.properties_widget = QWidget()
        self.properties_layout = QVBoxLayout(self.properties_widget)
        
        self.empty_properties_label = QLabel("Selecione uma atividade\\npara ver suas propriedades")
        self.empty_properties_label.setAlignment(Qt.AlignCenter)
        self.empty_properties_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-style: italic;
                padding: 20px;
                border: 2px dashed #dee2e6;
                border-radius: 8px;
                background-color: #f8f9fa;
            }
        """)
        self.properties_layout.addWidget(self.empty_properties_label)
        
        self.properties_scroll.setWidget(self.properties_widget)
        layout.addWidget(self.properties_scroll)
        
        return panel
    
    def create_left_panel(self):
        """Painel esquerdo original"""
        
        panel = QFrame()
        panel.setObjectName("leftPanel")
        panel.setMinimumWidth(280)
        panel.setMaximumWidth(350)
        panel.setFrameStyle(QFrame.StyledPanel)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(6, 6, 6, 6)
        
        title_label = QLabel("🎭 Atividades Expandidas")
        title_label.setObjectName("panelTitle")
        layout.addWidget(title_label)
        
        if self.activity_palette:
            layout.addWidget(self.activity_palette)
        
        return panel
    
    def create_right_panel(self):
        """Painel direito original"""
        
        panel = QFrame()
        panel.setObjectName("rightPanel")
        panel.setMinimumWidth(320)
        panel.setMaximumWidth(450)
        panel.setFrameStyle(QFrame.StyledPanel)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        if self.property_panel:
            layout.addWidget(self.property_panel)
        
        return panel
    
    def apply_styles(self):
        """Aplicar estilos originais"""
        
        self.setStyleSheet("""
            QFrame#leftPanel, QFrame#rightPanel, QFrame#centerFrame {
                background-color: #3c3c3c;
                border: 1px solid #4c4c4c;
                border-radius: 6px;
            }
            
            QLabel#panelTitle {
                font-size: 14px;
                font-weight: bold;
                color: #ffffff;
                padding: 10px;
                background-color: #4a90e2;
                border-radius: 6px;
                margin-bottom: 6px;
            }
        """)
    
    # === MÉTODOS DE PARÂMETROS CORRIGIDOS ===
    
    def get_default_parameters_for_activity_type(self, activity_type: str) -> Dict[str, str]:
        """Obter parâmetros padrão CORRETOS - FUNÇÃO CORRIGIDA"""
        
        self.logger.info(f"🔧 Obtendo parâmetros para: {activity_type}")
        
        # Parâmetros COMPLETOS para cada tipo
        defaults = {
            # === CONTROLE DE FLUXO ===
            'start': {
                'message': 'Início do workflow',
                'description': 'Ponto de entrada do fluxo'
            },
            
            'end': {
                'message': 'Fim do workflow',
                'success_message': 'Workflow concluído com sucesso',
                'cleanup_actions': 'true'
            },
            
            'condition': {
                'condition_type': 'file_exists',
                'condition_value': 'arquivo.txt',
                'true_path_label': 'Sim',
                'false_path_label': 'Não',
                'timeout': '30'
            },
            
            # === UI COM COORDENADAS ===
            'ui_click_coords': {
                'x_coordinate': '100',
                'y_coordinate': '100',
                'button': 'left',
                'wait_before': '0',
                'wait_after': '500',
                'double_click': 'false'
            },
            
            'ui_double_click_coords': {
                'x_coordinate': '100',
                'y_coordinate': '100',
                'wait_before': '0',
                'wait_after': '500',
                'button': 'left'
            },
            
            'ui_right_click_coords': {
                'x_coordinate': '100',
                'y_coordinate': '100',
                'wait_before': '0',
                'wait_after': '500',
                'context_menu': 'true'
            },
            
            # === INTERFACE DE USUÁRIO ===
            'ui_click': {
                'selector': '#elemento',
                'wait_timeout': '5000',
                'scroll_to_element': 'true',
                'highlight': 'false'
            },
            
            'ui_type': {
                'selector': '#campo',
                'text': 'Texto para digitar',
                'clear_first': 'true',
                'type_speed': 'normal'
            },
            
            'ui_get_text': {
                'selector': '#texto',
                'output_variable': '${texto_obtido}',
                'trim_whitespace': 'true',
                'wait_timeout': '5000'
            },
            
            'ui_monitor': {
                'monitor_type': 'text_change',
                'target_text': 'texto esperado',
                'region_x': '0',
                'region_y': '0',
                'region_width': '0',
                'region_height': '0',
                'timeout': '30',
                'check_interval': '1'
            },
            
            'ui_screenshot': {
                'save_path': 'screenshot.png',
                'screenshot_type': 'full_screen',
                'region_x': '0',
                'region_y': '0',
                'region_width': '0',
                'region_height': '0',
                'image_format': 'png',
                'quality': '95'
            },
            
            # === WEB AUTOMATION ===
            'web_navigate': {
                'url': 'https://exemplo.com',
                'wait_for_load': 'true',
                'timeout': '30',
                'maximize_window': 'false'
            },
            
            'web_form_fill': {
                'form_selector': 'form',
                'fields': '{"nome": "João", "email": "joao@email.com"}',
                'submit_after': 'true',
                'wait_timeout': '5000',
                'clear_fields': 'true'
            },
            
            'web_scrape': {
                'selector': '.content',
                'output_variable': '${dados_extraidos}',
                'multiple': 'false',
                'attributes': 'text',
                'wait_timeout': '10'
            },
            
            # === EMAIL ===
            'email_send': {
                'to': 'destinatario@email.com',
                'cc': '',
                'bcc': '',
                'subject': 'Assunto do email',
                'body': 'Conteúdo do email aqui...',
                'attachments': '',
                'priority': 'normal',
                'send_as_html': 'false'
            },
            
            'email_read': {
                'folder': 'INBOX',
                'read_option': 'unread_only',
                'limit': '10',
                'mark_as_read': 'true',
                'download_attachments': 'false',
                'output_variable': '${emails}'
            },
            
            'email_check': {
                'check_criteria': 'subject_contains',
                'criteria_value': 'palavra-chave',
                'folder': 'INBOX',
                'timeout': '60',
                'output_variable': '${email_found}'
            },
            
            'email_monitor': {
                'monitor_interval': '60',
                'folder': 'INBOX',
                'filter_sender': '',
                'filter_subject': '',
                'action_on_receive': 'continue'
            },
            
            # === BANCO DE DADOS ===
            'db_query': {
                'query_type': 'select',
                'query': 'SELECT * FROM tabela WHERE id = 1',
                'parameters': '{}',
                'timeout': '30',
                'fetch_mode': 'all',
                'output_variable': '${query_result}'
            },
            
            'db_get_request': {
                'url': 'https://api.exemplo.com/dados',
                'method': 'GET',
                'headers': '{"Content-Type": "application/json"}',
                'parameters': '{}',
                'body': '{}',
                'timeout': '30',
                'verify_ssl': 'true',
                'output_variable': '${api_response}'
            },
            
            # === INTELIGÊNCIA ARTIFICIAL ===
            'ai_chat': {
                'prompt': 'Qual é o significado da vida?',
                'model': 'gpt-3.5-turbo',
                'max_tokens': '150',
                'temperature': '0.7',
                'output_variable': '${resposta_ia}'
            },
            
            'ai_analyze_image': {
                'image_path': 'imagem.jpg',
                'prompt': 'Descreva esta imagem em detalhes',
                'model': 'gpt-4-vision',
                'max_tokens': '300',
                'output_variable': '${descricao_imagem}'
            },
            
            'read_file_ai': {
                'file_path': 'documento.pdf',
                'extraction_type': 'specific_data',
                'ai_prompt': 'Extrair nome, email e telefone deste documento',
                'output_format': 'json',
                'model_temperature': '0.3',
                'max_tokens': '1000',
                'output_variable': '${extracted_data}'
            },
            
            # === MONITORAMENTO ===
            'monitor_folder': {
                'folder_path': 'C:\\\\Pasta\\\\Monitorada',
                'monitor_type': 'file_created',
                'file_filter': '*.*',
                'recursive': 'false',
                'ignore_hidden': 'true',
                'timeout': '300',
                'action_on_change': 'continue'
            },
            
            'monitor_process': {
                'process_name': 'notepad.exe',
                'monitor_action': 'wait_start',
                'timeout': '60',
                'check_interval': '5',
                'match_partial': 'false',
                'case_sensitive': 'false',
                'output_variable': '${process_info}'
            },
            
            # === ARQUIVOS ===
            'read_file': {
                'file_path': 'arquivo.txt',
                'encoding': 'utf-8',
                'output_variable': '${conteudo_arquivo}',
                'read_mode': 'all'
            },
            
            'write_file': {
                'file_path': 'arquivo.txt',
                'content': 'Conteúdo do arquivo',
                'encoding': 'utf-8',
                'mode': 'write',
                'create_backup': 'false'
            },
            
            # === BÁSICAS ===
            'log_message': {
                'message': 'Mensagem de log personalizada',
                'level': 'INFO',
                'include_timestamp': 'true',
                'console_output': 'true'
            },
            
            'delay': {
                'seconds': '1',
                'milliseconds': '0',
                'random_variation': '0'
            },
            
            'set_variable': {
                'variable_name': 'minha_variavel',
                'value': 'valor da variável',
                'data_type': 'string',
                'global_scope': 'false'
            },
            
            'get_variable': {
                'variable_name': 'minha_variavel',
                'output_variable': '${resultado}',
                'default_value': '',
                'fail_if_not_exists': 'false'
            }
        }
        
        # Obter parâmetros específicos
        params = defaults.get(activity_type, {
            'message': f'Atividade {activity_type}',
            'description': f'Parâmetros para {activity_type}'
        })
        
        self.logger.info(f"✅ Parâmetros carregados para {activity_type}: {len(params)} parâmetros")
        self.logger.debug(f"📝 Parâmetros detalhados: {params}")
        
        return params
    
    def safe_create_activity(self, activity_type: str, position: QPoint) -> bool:
        """Criar atividade com parâmetros GARANTIDOS"""
        
        try:
            self.logger.info(f"🎯 Criando atividade: {activity_type}")
            
            # Usar mapeamento completo
            try:
                mapped_type = get_extended_activity_type(activity_type)
                self.logger.debug(f"✅ Tipo mapeado: {activity_type} -> {mapped_type.value}")
            except Exception as e:
                self.logger.error(f"❌ Erro no mapeamento: {e}")
                mapped_type = ActivityType.LOG_MESSAGE
            
            # Obter informações da atividade
            try:
                activity_info = get_extended_activity_info_by_string(activity_type)
                self.logger.debug(f"✅ Info obtida: {activity_info.get('name', 'Unknown')}")
            except Exception as e:
                self.logger.error(f"❌ Erro ao obter info: {e}")
                activity_info = {'name': activity_type, 'icon': '⚙️', 'color': '#4a90e2'}
            
            # Criar atividade
            activity = Activity(
                type=mapped_type,
                name=activity_info.get('name', activity_type),
                position={"x": float(position.x()), "y": float(position.y())},
                color=activity_info.get('color', '#4a90e2')
            )
            
            # === GARANTIR PARÂMETROS ===
            activity.parameters = self.get_default_parameters_for_activity_type(activity_type)
            
            # Verificar se os parâmetros foram realmente adicionados
            if not activity.parameters:
                self.logger.warning(f"⚠️ Nenhum parâmetro encontrado para {activity_type}, criando básicos")
                activity.parameters = {
                    'message': f'Atividade {activity_type}',
                    'description': f'Configuração para {activity_type}',
                    'timeout': '30'
                }
            
            # Propriedades especiais
            activity._activity_type = activity_type
            activity._is_start = activity_type == "start"
            activity._is_end = activity_type == "end"
            activity._has_properties = not (activity_type in ["start", "end"])
            activity._fixed_name = activity_type in ["start", "end"]
            
            self.logger.info(f"📝 Atividade criada com {len(activity.parameters)} parâmetros")
            for param_name, param_value in activity.parameters.items():
                self.logger.debug(f"   🔧 {param_name} = {param_value}")
            
            # Adicionar ao workflow
            self.current_workflow.add_activity(activity)
            
            # Atualizar canvas
            if self.canvas and hasattr(self.canvas, 'add_activity_item'):
                self.canvas.add_activity_item(activity)
            elif hasattr(self, 'flowchart_canvas'):
                self.flowchart_canvas.add_activity(activity)
            
            # Selecionar atividade
            self.safe_select_activity(activity.id)
            
            # Atualizar contador
            self.update_activity_count()
            
            # Marcar como modificado
            self.mark_as_modified()
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro na criação: {e}")
            self.logger.error(f"📊 Traceback: {traceback.format_exc()}")
            return False
    
    # === RESTO DOS MÉTODOS ORIGINAIS ===
    
    def toggle_connection_mode(self):
        """Alternar modo de conexão"""
        
        self.connection_mode = self.connect_btn.isChecked()
        
        if self.connection_mode:
            self.connect_btn.setText("🔗 Conectando...")
            if hasattr(self, 'connection_status'):
                self.connection_status.setText("Clique em duas atividades para conectar")
            if hasattr(self, 'flowchart_canvas'):
                self.flowchart_canvas.set_connection_mode(True)
        else:
            self.connect_btn.setText("🔗 Conectar")
            if hasattr(self, 'connection_status'):
                self.connection_status.setText("")
            if hasattr(self, 'flowchart_canvas'):
                self.flowchart_canvas.set_connection_mode(False)
    
    def create_connection(self, source_id: str, target_id: str):
        """Criar conexão entre atividades"""
        
        connection = {
            'source': source_id,
            'target': target_id,
            'id': f"{source_id}->{target_id}"
        }
        
        if not any(c['id'] == connection['id'] for c in self.connections):
            self.connections.append(connection)
            if hasattr(self, 'flowchart_canvas'):
                self.flowchart_canvas.add_connection(connection)
            self.mark_as_modified()
            
            if hasattr(self, 'connection_status'):
                self.connection_status.setText("✅ Conexão criada!")
                QTimer.singleShot(2000, lambda: self.connection_status.setText(""))
    
    def update_activity_count(self):
        """Atualizar contador de atividades"""
        
        if not hasattr(self, 'activity_count_label') or not self.activity_count_label:
            return
        
        try:
            count = len(self.current_workflow.activities) if self.current_workflow else 0
            self.activity_count_label.setText(str(count))
        except Exception as e:
            self.logger.error(f"❌ Erro ao atualizar contador: {e}")
    
    def connect_signals(self):
        """Conectar sinais"""
        
        try:
            if self.workflow_header and hasattr(self.workflow_header, 'workflow_changed'):
                self.workflow_header.workflow_changed.connect(self.mark_as_modified)
            
            if self.activity_palette and hasattr(self.activity_palette, 'activity_dragged'):
                self.activity_palette.activity_dragged.connect(self.handle_activity_drag)
            
            if self.canvas and hasattr(self.canvas, 'activity_dropped'):
                self.canvas.activity_dropped.connect(self.safe_handle_activity_drop)
            if self.canvas and hasattr(self.canvas, 'activity_selected'):
                self.canvas.activity_selected.connect(self.safe_handle_activity_selected)
            
            if self.property_panel and hasattr(self.property_panel, 'property_changed'):
                self.property_panel.property_changed.connect(self.safe_handle_property_changed)
            
            if self.simple_name_edit:
                self.simple_name_edit.textChanged.connect(self.on_simple_name_changed)
            
            self.logger.debug("✅ Sinais conectados")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao conectar sinais: {e}")
    
    def handle_activity_drag(self, activity_type: str, mime_data: QMimeData):
        """Tratar drag de atividade"""
        self.logger.debug(f"🖱️ Drag iniciado: {activity_type}")
    
    def safe_handle_activity_drop(self, activity_type: str, position: QPoint):
        """Tratar drop de atividade"""
        
        try:
            self.logger.info(f"🎯 Drop de atividade: {activity_type} em {position.x()}, {position.y()}")
            
            if not self.current_workflow:
                self.new_workflow()
            
            success = self.safe_create_activity(activity_type, position)
            
            if success:
                self.logger.info("✅ Atividade criada com sucesso")
                self.update_workflow_display()
            else:
                self.logger.warning("⚠️ Falha na criação da atividade")
            
        except Exception as e:
            self.logger.error(f"❌ Erro no drop: {e}")
            QMessageBox.critical(self, "Erro", f"Erro ao adicionar atividade:\\n{str(e)}")
    
    def safe_add_activity_from_type(self, activity_type: str):
        """Adicionar atividade por tipo (botão)"""
        
        try:
            if not self.current_workflow:
                self.new_workflow()
            
            y_offset = len(self.current_workflow.activities) * 80 + 50
            position = QPoint(100, y_offset)
            
            self.safe_handle_activity_drop(activity_type, position)
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar por tipo: {e}")
    
    def safe_select_activity(self, activity_id: str):
        """Selecionar atividade"""
        
        try:
            if not self.current_workflow:
                return
            
            activity = self.current_workflow.get_activity(activity_id)
            if activity:
                self.selected_activity = activity
                
                if self.property_panel and hasattr(self.property_panel, 'load_activity'):
                    self.property_panel.load_activity(activity)
                    self.logger.debug(f"✅ Propriedades carregadas para: {activity.name}")
                    self.logger.debug(f"📝 Parâmetros carregados: {len(activity.parameters)} parâmetros")
                else:
                    self.load_activity_properties_enhanced(activity)
                
                self.activity_selected.emit(activity_id)
                self.logger.info(f"✅ Atividade selecionada: {activity.name}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao selecionar atividade: {e}")
    
    def load_activity_properties_enhanced(self, activity: Activity):
        """Carregar propriedades melhoradas"""
        
        if not hasattr(self, 'properties_layout') or not self.properties_layout:
            return
        
        self.logger.info(f"🔧 Carregando propriedades para: {activity.name}")
        self.logger.info(f"📝 Parâmetros disponíveis: {len(activity.parameters)}")
        
        # Limpar propriedades anteriores
        for i in reversed(range(self.properties_layout.count())):
            item = self.properties_layout.itemAt(i)
            if item and item.widget():
                item.widget().deleteLater()
        
        # Verificar se é atividade sem propriedades
        activity_type = getattr(activity, '_activity_type', None)
        if activity_type in ['start', 'end']:
            no_props_label = QLabel(f"{activity.name}\\n\\nEsta atividade não possui\\npropriedades editáveis")
            no_props_label.setAlignment(Qt.AlignCenter)
            no_props_label.setStyleSheet("""
                QLabel {
                    color: #6c757d;
                    font-style: italic;
                    font-size: 14px;
                    padding: 20px;
                    border: 2px dashed #dee2e6;
                    border-radius: 8px;
                    background-color: #f8f9fa;
                }
            """)
            self.properties_layout.addWidget(no_props_label)
            return
        
        # Propriedades básicas
        if not getattr(activity, '_fixed_name', False):
            basic_group = QGroupBox("📝 Propriedades Básicas")
            basic_layout = QFormLayout(basic_group)
            
            name_edit = QLineEdit(activity.name)
            name_edit.textChanged.connect(
                lambda text: setattr(activity, 'name', text) or self.mark_as_modified()
            )
            basic_layout.addRow("Nome:", name_edit)
            
            self.properties_layout.addWidget(basic_group)
        
        # Parâmetros específicos
        if activity.parameters:
            params_group = QGroupBox(f"🔧 Parâmetros ({len(activity.parameters)} parâmetros)")
            params_layout = QFormLayout(params_group)
            
            self.logger.info(f"📋 Criando editores para {len(activity.parameters)} parâmetros")
            
            for param_name, param_value in activity.parameters.items():
                self.logger.debug(f"   🔧 Criando editor para: {param_name} = {param_value}")
                
                editor = self.create_enhanced_parameter_editor(param_name, param_value, activity)
                
                label_text = param_name.replace('_', ' ').title()
                params_layout.addRow(label_text + ":", editor)
            
            self.properties_layout.addWidget(params_group)
            self.logger.info("✅ Todos os editores de parâmetros criados")
        else:
            self.logger.warning("⚠️ Nenhum parâmetro encontrado na atividade!")
        
        self.properties_layout.addStretch()
    
    def create_enhanced_parameter_editor(self, param_name: str, param_value: Any, activity: Activity):
        """Criar editor melhorado para parâmetros"""
        
        # Coordenadas com captura
        if param_name in ['x_coordinate', 'y_coordinate']:
            coord_widget = QWidget()
            coord_layout = QHBoxLayout(coord_widget)
            coord_layout.setContentsMargins(0, 0, 0, 0)
            
            coord_spin = QSpinBox()
            coord_spin.setRange(0, 9999)
            coord_spin.setValue(int(param_value) if str(param_value).isdigit() else 0)
            coord_spin.valueChanged.connect(
                lambda val: self.update_parameter(activity, param_name, str(val))
            )
            coord_layout.addWidget(coord_spin)
            
            if param_name == 'x_coordinate':
                capture_btn = QPushButton("📍")
                capture_btn.setFixedSize(30, 25)
                capture_btn.setToolTip("Capturar posição real do mouse na tela")
                capture_btn.clicked.connect(lambda: self.start_coordinate_capture(activity))
                capture_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #ffc107;
                        color: white;
                        border: none;
                        border-radius: 4px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #e0a800;
                    }
                """)
                coord_layout.addWidget(capture_btn)
            
            return coord_widget
        
        # Booleanos - checkbox + combobox
        elif param_name.lower().endswith(('_enabled', '_required', '_recursive', '_headless', 'continue_on_error', 'clear_first', 'double_click')):
            bool_widget = QWidget()
            bool_layout = QHBoxLayout(bool_widget)
            bool_layout.setContentsMargins(0, 0, 0, 0)
            
            checkbox = QCheckBox("Sim")
            checkbox.setChecked(str(param_value).lower() in ['true', '1', 'yes'])
            checkbox.toggled.connect(
                lambda checked: self.update_parameter(activity, param_name, checked)
            )
            bool_layout.addWidget(checkbox)
            
            combo = QComboBox()
            combo.addItems(['Não', 'Sim'])
            combo.setCurrentIndex(1 if str(param_value).lower() in ['true', '1', 'yes'] else 0)
            combo.currentIndexChanged.connect(
                lambda idx: self.update_parameter(activity, param_name, idx == 1)
            )
            bool_layout.addWidget(combo)
            
            return bool_widget
        
        # Condições predefinidas
        elif param_name == 'condition_type':
            combo = QComboBox()
            conditions = [
                ("file_exists", "Se arquivo existir"),
                ("text_screen", "Se texto na tela"),
                ("specific_time", "Se horário específico"),
                ("email_received", "Se email recebido"),
                ("folder_changed", "Se pasta alterada"),
                ("process_running", "Se processo executando")
            ]
            
            for cond_id, cond_name in conditions:
                combo.addItem(cond_name, cond_id)
            
            current_index = 0
            for i, (cond_id, _) in enumerate(conditions):
                if cond_id == param_value:
                    current_index = i
                    break
            combo.setCurrentIndex(current_index)
            
            combo.currentIndexChanged.connect(
                lambda idx: self.update_parameter(activity, param_name, combo.itemData(idx))
            )
            return combo
        
        # Números
        elif param_name.lower().endswith(('_timeout', '_interval', '_limit', '_port', '_count', 'seconds', 'milliseconds')):
            spin = QSpinBox()
            spin.setRange(0, 999999)
            spin.setValue(int(param_value) if str(param_value).isdigit() else 0)
            spin.valueChanged.connect(
                lambda val: self.update_parameter(activity, param_name, str(val))
            )
            return spin
        
        # Texto longo
        elif len(str(param_value)) > 50 or param_name.lower() in ['query', 'body', 'prompt', 'ai_prompt', 'message', 'description']:
            text_edit = QTextEdit()
            text_edit.setMaximumHeight(80)
            text_edit.setPlainText(str(param_value))
            text_edit.textChanged.connect(
                lambda: self.update_parameter(activity, param_name, text_edit.toPlainText())
            )
            return text_edit
        
        # Texto simples
        else:
            line_edit = QLineEdit(str(param_value))
            line_edit.textChanged.connect(
                lambda text: self.update_parameter(activity, param_name, text)
            )
            return line_edit
    
    def start_coordinate_capture(self, activity: Activity):
        """Iniciar captura de coordenadas"""
        
        self.capturing_activity = activity
        
        QMessageBox.information(
            self, "Captura de Coordenadas",
            "A aplicação será minimizada.\\n\\n"
            "Clique na posição desejada na tela\\n"
            "para capturar as coordenadas exatas."
        )
        
        # Mock da captura (substitua pela implementação real)
        import random
        x, y = random.randint(100, 800), random.randint(100, 600)
        
        self.capturing_activity.parameters['x_coordinate'] = str(x)
        self.capturing_activity.parameters['y_coordinate'] = str(y)
        
        self.load_activity_properties_enhanced(self.capturing_activity)
        
        QMessageBox.information(
            self, "✅ Coordenadas Capturadas!",
            f"Coordenadas capturadas:\\nX: {x}, Y: {y}"
        )
        
        self.mark_as_modified()
        del self.capturing_activity
    
    def update_parameter(self, activity: Activity, param_name: str, value: Any):
        """Atualizar parâmetro"""
        activity.parameters[param_name] = value
        self.mark_as_modified()
        self.logger.debug(f"🔧 Parâmetro atualizado: {param_name} = {value}")
    
    def on_activity_selected(self, activity_id: str):
        """Atividade selecionada no canvas"""
        self.safe_select_activity(activity_id)
    
    def safe_handle_activity_selected(self, activity_id: str):
        """Tratar seleção de atividade"""
        self.safe_select_activity(activity_id)
    
    def safe_handle_property_changed(self, property_name: str, value: Any):
        """Tratar mudança de propriedade"""
        
        try:
            if not self.selected_activity:
                return
            
            if property_name == 'name':
                self.selected_activity.name = str(value)
            elif property_name in ['timeout', 'retry_count']:
                setattr(self.selected_activity, property_name, int(value))
            elif property_name == 'continue_on_error':
                self.selected_activity.continue_on_error = bool(value)
            elif property_name == 'description':
                self.selected_activity.description = str(value)
            else:
                self.selected_activity.parameters[property_name] = value
            
            if self.canvas and hasattr(self.canvas, 'update_activity_item'):
                self.canvas.update_activity_item(self.selected_activity.id)
            
            self.mark_as_modified()
            self.logger.debug(f"🔧 Propriedade alterada: {property_name} = {value}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao alterar propriedade: {e}")
    
    def on_simple_name_changed(self, text: str):
        """Nome alterado"""
        if self.current_workflow:
            self.current_workflow.name = text
            self.mark_as_modified()
    
    def mark_as_modified(self):
        """Marcar como modificado"""
        if not self.unsaved_changes:
            self.unsaved_changes = True
            self.workflow_changed.emit()
    
    def update_workflow_display(self):
        """Atualizar display"""
        if self.workflow_header and hasattr(self.workflow_header, 'load_workflow'):
            try:
                self.workflow_header.load_workflow(self.current_workflow)
            except Exception as e:
                self.logger.error(f"❌ Erro ao carregar workflow no header: {e}")
        
        self.update_activity_count()
    
    def new_workflow(self):
        """Novo workflow"""
        
        try:
            if EXTENDED_MODELS_AVAILABLE:
                self.current_workflow = ExtendedWorkflow(name="Novo Workflow")
            else:
                self.current_workflow = ExtendedWorkflow(name="Novo Workflow")
            
            self.selected_activity = None
            self.unsaved_changes = False
            self.connections = []
            
            if self.canvas and hasattr(self.canvas, 'clear'):
                self.canvas.clear()
            if self.canvas and hasattr(self.canvas, 'load_workflow'):
                self.canvas.load_workflow(self.current_workflow)
            
            if hasattr(self, 'flowchart_canvas'):
                self.flowchart_canvas.clear()
            
            if self.property_panel and hasattr(self.property_panel, 'clear'):
                self.property_panel.clear()
            elif hasattr(self, 'properties_layout'):
                for i in reversed(range(self.properties_layout.count())):
                    item = self.properties_layout.itemAt(i)
                    if item and item.widget():
                        item.widget().deleteLater()
                
                if hasattr(self, 'empty_properties_label'):
                    self.properties_layout.addWidget(self.empty_properties_label)
            
            self.update_workflow_display()
            self.logger.info("✅ Novo workflow criado")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar workflow: {e}")
    
    def save_workflow(self):
        """Salvar workflow"""
        
        try:
            if not self.current_workflow:
                QMessageBox.information(self, "Info", "Nenhum workflow para salvar")
                return
            
            filename, _ = QFileDialog.getSaveFileName(
                self, "Salvar Workflow",
                f"{self.current_workflow.name}.json",
                "JSON Files (*.json);;All Files (*)"
            )
            
            if filename:
                workflow_data = self.current_workflow.to_dict()
                workflow_data['connections'] = self.connections
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(workflow_data, f, indent=2, ensure_ascii=False)
                
                self.unsaved_changes = False
                self.logger.info(f"💾 Workflow salvo: {filename}")
                QMessageBox.information(self, "Sucesso", "Workflow salvo com sucesso!")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar: {e}")
            QMessageBox.critical(self, "Erro", f"Erro ao salvar: {str(e)}")
    
    def run_workflow(self):
        """Executar workflow"""
        
        try:
            if not self.current_workflow or not self.current_workflow.activities:
                QMessageBox.information(self, "Info", "Nenhum workflow ou atividades para executar")
                return
            
            start_activities = [a for a in self.current_workflow.activities if getattr(a, '_is_start', False)]
            end_activities = [a for a in self.current_workflow.activities if getattr(a, '_is_end', False)]
            
            warnings = []
            if not start_activities:
                warnings.append("• Não há atividade de INÍCIO")
            if not end_activities:
                warnings.append("• Não há atividade de FIM")
            if len(self.current_workflow.activities) > 1 and not self.connections:
                warnings.append("• Atividades não estão conectadas")
            
            message = f"Executar workflow '{self.current_workflow.name}' com {len(self.current_workflow.activities)} atividades?"
            if self.connections:
                message += f"\\n\\nConexões: {len(self.connections)}"
            
            if warnings:
                message += "\\n\\nAvisos encontrados:\\n" + "\\n".join(warnings)
                message += "\\n\\nDeseja executar mesmo assim?"
            else:
                message += "\\n\\nNota: Motor de execução em desenvolvimento."
            
            reply = QMessageBox.question(
                self, "Executar Workflow", message,
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                QMessageBox.information(self, "Info", "Execução simulada concluída!")
        
        except Exception as e:
            self.logger.error(f"❌ Erro na execução: {e}")
            QMessageBox.critical(self, "Erro", f"Erro na execução: {str(e)}")
    
    def get_current_workflow(self) -> Optional[ExtendedWorkflow]:
        """Obter workflow atual"""
        return self.current_workflow
    
    def set_current_workflow(self, workflow: ExtendedWorkflow):
        """Definir workflow atual"""
        
        self.current_workflow = workflow
        self.selected_activity = None
        self.unsaved_changes = False
        
        if self.canvas and hasattr(self.canvas, 'load_workflow'):
            self.canvas.load_workflow(workflow)
        
        self.update_workflow_display()
        self.workflow_changed.emit()
    
    def has_unsaved_changes(self) -> bool:
        """Verificar mudanças não salvas"""
        return self.unsaved_changes

# Canvas melhorado
class EnhancedFlowchartCanvas(QWidget):
    """Canvas com conexões visuais"""
    
    activity_selected = Signal(str)
    connection_requested = Signal(str, str)
    
    def __init__(self):
        super().__init__()
        
        self.activities = []
        self.connections = []
        self.connection_mode = False
        self.selected_activity = None
        self.connection_source = None
        
        self.setMinimumSize(800, 600)
        self.setStyleSheet("background-color: #ffffff; border: 1px solid #dee2e6;")
    
    def set_connection_mode(self, enabled: bool):
        """Modo de conexão"""
        self.connection_mode = enabled
        if not enabled:
            self.connection_source = None
        self.update()
    
    def add_activity(self, activity: Activity):
        """Adicionar atividade"""
        self.activities.append(activity)
        self.update()
    
    def add_connection(self, connection: Dict):
        """Adicionar conexão"""
        self.connections.append(connection)
        self.update()
    
    def clear(self):
        """Limpar canvas"""
        self.activities = []
        self.connections = []
        self.selected_activity = None
        self.connection_source = None
        self.update()
    
    def paintEvent(self, event):
        """Desenhar fluxograma"""
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        for connection in self.connections:
            self.draw_connection(painter, connection)
        
        for activity in self.activities:
            self.draw_activity(painter, activity)
    
    def draw_activity(self, painter: QPainter, activity: Activity):
        """Desenhar atividade"""
        
        x = activity.position.get('x', 0)
        y = activity.position.get('y', 0)
        width = 150
        height = 70
        
        if hasattr(activity, 'color'):
            color = QColor(activity.color)
        else:
            color = QColor("#4a90e2")
        
        rect = QRect(x, y, width, height)
        
        # Sombra
        shadow_rect = QRect(x + 2, y + 2, width, height)
        painter.setBrush(QBrush(QColor(0, 0, 0, 30)))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(shadow_rect, 8, 8)
        
        # Corpo
        if self.selected_activity and self.selected_activity.id == activity.id:
            painter.setPen(QPen(QColor("#007bff"), 3))
        else:
            painter.setPen(QPen(color.darker(120), 2))
        
        gradient = QLinearGradient(0, y, 0, y + height)
        gradient.setColorAt(0, color.lighter(130))
        gradient.setColorAt(1, color)
        painter.setBrush(QBrush(gradient))
        
        painter.drawRoundedRect(rect, 8, 8)
        
        # Texto
        painter.setPen(QPen(QColor("#ffffff")))
        painter.setFont(QFont("Arial", 10, QFont.Bold))
        painter.drawText(rect, Qt.AlignCenter | Qt.TextWordWrap, activity.name)
        
        # Indicadores de conexão
        if self.connection_mode:
            if self.connection_source == activity.id:
                painter.setBrush(QBrush(QColor("#ffc107")))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(x + width - 12, y - 6, 12, 12)
            else:
                painter.setBrush(QBrush(QColor("#28a745")))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(x - 6, y + height - 6, 12, 12)
    
    def draw_connection(self, painter: QPainter, connection: Dict):
        """Desenhar conexão"""
        
        source_activity = next((a for a in self.activities if a.id == connection['source']), None)
        target_activity = next((a for a in self.activities if a.id == connection['target']), None)
        
        if not source_activity or not target_activity:
            return
        
        source_x = source_activity.position.get('x', 0) + 75
        source_y = source_activity.position.get('y', 0) + 70
        
        target_x = target_activity.position.get('x', 0) + 75
        target_y = target_activity.position.get('y', 0)
        
        painter.setPen(QPen(QColor("#28a745"), 3))
        painter.drawLine(source_x, source_y, target_x, target_y)
        
        # Seta
        dx = target_x - source_x
        dy = target_y - source_y
        length = (dx*dx + dy*dy)**0.5
        
        if length > 0:
            dx /= length
            dy /= length
            
            arrow_length = 15
            arrow_x = target_x - dx * arrow_length
            arrow_y = target_y - dy * arrow_length
            
            perp_x = -dy
            perp_y = dx
            
            x1 = arrow_x + perp_x * arrow_length * 0.4
            y1 = arrow_y + perp_y * arrow_length * 0.4
            
            x2 = arrow_x - perp_x * arrow_length * 0.4
            y2 = arrow_y - perp_y * arrow_length * 0.4
            
            arrow_points = [
                QPoint(int(target_x), int(target_y)),
                QPoint(int(x1), int(y1)),
                QPoint(int(x2), int(y2))
            ]
            
            painter.setBrush(QBrush(QColor("#28a745")))
            painter.setPen(Qt.NoPen)
            painter.drawPolygon(arrow_points)
    
    def mousePressEvent(self, event):
        """Clique no canvas"""
        
        if event.button() == Qt.LeftButton:
            clicked_activity = None
            for activity in self.activities:
                x = activity.position.get('x', 0)
                y = activity.position.get('y', 0)
                rect = QRect(x, y, 150, 70)
                
                if rect.contains(event.pos()):
                    clicked_activity = activity
                    break
            
            if clicked_activity:
                if self.connection_mode:
                    if not self.connection_source:
                        self.connection_source = clicked_activity.id
                        self.update()
                    else:
                        if self.connection_source != clicked_activity.id:
                            self.connection_requested.emit(self.connection_source, clicked_activity.id)
                        self.connection_source = None
                        self.update()
                else:
                    self.selected_activity = clicked_activity
                    self.activity_selected.emit(clicked_activity.id)
                    self.update()
            else:
                if not self.connection_mode:
                    self.selected_activity = None
                    self.update()
                else:
                    self.connection_source = None
                    self.update()