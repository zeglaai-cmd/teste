"""
Ultimate Designer - VERSÃO FINAL com mapeamento COMPLETO de atividades
Arquivo: src/ui/pages/ultimate_designer_final_fixed.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import json
import logging
import traceback
from typing import Dict, List, Any, Optional

# Import do mapeamento COMPLETO
try:
    from src.core.models_extended_complete import (
        ExtendedWorkflow, get_extended_activity_type, 
        get_extended_activity_info, get_extended_activity_info_by_string
    )
    EXTENDED_MODELS_AVAILABLE = True
    print("✅ Models estendidos COMPLETOS carregados")
except ImportError:
    from src.core.models import Workflow as ExtendedWorkflow, get_activity_type as get_extended_activity_type, get_activity_info as get_extended_activity_info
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

# Outros componentes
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
    """Ultimate Designer com mapeamento COMPLETO de todas as atividades"""
    
    # Sinais
    workflow_changed = Signal()
    activity_selected = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger("ultimate_designer_page")
        self.logger.info("🎨 Ultimate Designer FINAL (com mapeamento COMPLETO) inicializando...")
        
        # Estado
        self.current_workflow: Optional[ExtendedWorkflow] = None
        self.selected_activity: Optional[Activity] = None
        self.unsaved_changes = False
        
        # Inicializar atributos
        self.workflow_header = None
        self.activity_palette = None
        self.property_panel = None
        self.canvas = None
        self.simple_name_edit = None
        
        try:
            self.setup_ui()
            self.connect_signals()
            
            # Inicializar com workflow vazio
            self.new_workflow()
            
            self.logger.info("✅ Ultimate Designer FINAL inicializado com sucesso")
            
        except Exception as e:
            self.logger.error(f"❌ Erro na inicialização: {e}")
            self.logger.error(f"📊 Traceback: {traceback.format_exc()}")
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
        
        # Layout principal
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(6)
        
        # === CABEÇALHO DO WORKFLOW ===
        if WORKFLOW_HEADER_AVAILABLE:
            try:
                self.workflow_header = WorkflowHeader()
                main_layout.addWidget(self.workflow_header)
                self.logger.debug("✅ WorkflowHeader carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no WorkflowHeader: {e}")
                self.workflow_header = self.create_simple_header()
                main_layout.addWidget(self.workflow_header)
        else:
            self.workflow_header = self.create_simple_header()
            main_layout.addWidget(self.workflow_header)
        
        # === ÁREA PRINCIPAL (3 PAINÉIS) ===
        content_layout = QHBoxLayout()
        content_layout.setSpacing(6)
        
        # === PAINEL ESQUERDO - PALETA ===
        if ENHANCED_PALETTE_AVAILABLE:
            try:
                self.activity_palette = EnhancedActivityPalette()
                left_panel = self.create_left_panel()
                content_layout.addWidget(left_panel)
                self.logger.debug("✅ EnhancedActivityPalette carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no EnhancedActivityPalette: {e}")
                self.activity_palette = None
                left_panel = self.create_comprehensive_palette()
                content_layout.addWidget(left_panel)
        else:
            self.activity_palette = None
            left_panel = self.create_comprehensive_palette()
            content_layout.addWidget(left_panel)
        
        # === ÁREA CENTRAL - CANVAS ===
        center_frame = QFrame()
        center_frame.setObjectName("centerFrame")
        center_frame.setFrameStyle(QFrame.StyledPanel)
        
        center_layout = QVBoxLayout(center_frame)
        center_layout.setContentsMargins(0, 0, 0, 0)
        
        # Toolbar do canvas
        canvas_toolbar = self.create_canvas_toolbar()
        center_layout.addWidget(canvas_toolbar)
        
        # Canvas
        if CANVAS_AVAILABLE:
            try:
                self.canvas = WorkflowCanvas()
                center_layout.addWidget(self.canvas)
                self.logger.debug("✅ WorkflowCanvas carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no WorkflowCanvas: {e}")
                self.canvas = self.create_simple_canvas()
                center_layout.addWidget(self.canvas)
        else:
            self.canvas = self.create_simple_canvas()
            center_layout.addWidget(self.canvas)
        
        content_layout.addWidget(center_frame, 1)
        
        # === PAINEL DIREITO - COMPLETE PROPERTY PANEL ===
        if COMPLETE_PROPERTY_PANEL_AVAILABLE:
            try:
                self.property_panel = CompletePropertyPanel()
                right_panel = self.create_right_panel()
                content_layout.addWidget(right_panel)
                self.logger.debug("✅ CompletePropertyPanel carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no CompletePropertyPanel: {e}")
                right_panel = self.create_fallback_property_panel()
                content_layout.addWidget(right_panel)
        else:
            right_panel = self.create_fallback_property_panel()
            content_layout.addWidget(right_panel)
        
        main_layout.addLayout(content_layout)
        
        # Aplicar estilos
        self.apply_styles()
    
    def create_simple_header(self):
        """Criar cabeçalho simples"""
        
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
        
        # Nome do workflow
        self.simple_name_edit = QLineEdit("Novo Workflow")
        self.simple_name_edit.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                font-size: 16px;
                font-weight: bold;
                color: #ffffff;
            }
        """)
        layout.addWidget(QLabel("📋"))
        layout.addWidget(self.simple_name_edit, 1)
        
        # Botões
        schedule_btn = QPushButton("📅 Agendar")
        schedule_btn.clicked.connect(self.open_simple_schedule_dialog)
        layout.addWidget(schedule_btn)
        
        return header
    
    def create_comprehensive_palette(self):
        """Criar paleta abrangente com TODAS as atividades RECONHECIDAS"""
        
        panel = QFrame()
        panel.setMinimumWidth(280)
        panel.setMaximumWidth(350)
        
        layout = QVBoxLayout(panel)
        
        title = QLabel("🎭 Todas as Atividades")
        title.setStyleSheet("font-weight: bold; padding: 8px; background-color: #4a90e2; color: white;")
        layout.addWidget(title)
        
        # Scroll area para botões
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        buttons_widget = QWidget()
        buttons_layout = QVBoxLayout(buttons_widget)
        
        # Todas as categorias com atividades RECONHECIDAS
        categories = {
            "🎯 Controle de Fluxo": [
                ("🟢 Início", "start"),
                ("🔴 Fim", "end"),
                ("💎 Decisão", "decision"),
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
            ],
            
            "🌐 Web Automation": [
                ("🌐 Web Navigate", "web_navigate"),
                ("📝 Web Form Fill", "web_form_fill"),
                ("📜 Web Scrape", "web_scrape"),
            ],
            
            "📁 Arquivos": [
                ("📂 Read File", "read_file"),
                ("💾 Write File", "write_file"),
            ],
            
            "🗄️ Base de Dados": [
                ("🗄️ DB Query", "db_query"),
            ],
            
            "📧 Email": [
                ("📧 Send Email", "send_email"),
            ],
            
            "🌐 API": [
                ("🌐 HTTP Request", "http_request"),
            ],
            
            "🤖 Inteligência Artificial": [
                ("🤖 AI Chat", "ai_chat"),
                ("👁️ AI Analyze Image", "ai_analyze_image"),
            ],
            
            "📝 Básicas": [
                ("📝 Log Message", "log_message"),
                ("⏱️ Delay", "delay"),
                ("📊 Set Variable", "set_variable"),
                ("🔄 Get Variable", "get_variable"),
            ]
        }
        
        for category_name, activities in categories.items():
            # Cabeçalho da categoria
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
            
            # Atividades da categoria
            for name, activity_type in activities:
                btn = QPushButton(name)
                
                # Obter descrição para tooltip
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
    
    def create_simple_canvas(self):
        """Criar canvas simples"""
        
        canvas_widget = QWidget()
        canvas_layout = QVBoxLayout(canvas_widget)
        
        # Info
        info_label = QLabel("Canvas com Mapeamento Completo")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setStyleSheet("color: #7a7a7a; font-style: italic; padding: 10px;")
        canvas_layout.addWidget(info_label)
        
        # Área de texto para mostrar workflow
        self.simple_canvas_text = QTextEdit()
        self.simple_canvas_text.setReadOnly(True)
        self.simple_canvas_text.setStyleSheet("""
            QTextEdit {
                background-color: #353535;
                color: #ffffff;
                border: 1px solid #4c4c4c;
                border-radius: 4px;
                font-family: 'Consolas', monospace;
                font-size: 12px;
            }
        """)
        canvas_layout.addWidget(self.simple_canvas_text)
        
        return canvas_widget
    
    def create_left_panel(self):
        """Criar painel esquerdo"""
        
        panel = QFrame()
        panel.setObjectName("leftPanel")
        panel.setMinimumWidth(280)
        panel.setMaximumWidth(350)
        panel.setFrameStyle(QFrame.StyledPanel)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(6, 6, 6, 6)
        
        title_label = QLabel("🎭 Atividades Reconhecidas")
        title_label.setObjectName("panelTitle")
        layout.addWidget(title_label)
        
        if self.activity_palette:
            layout.addWidget(self.activity_palette)
        
        return panel
    
    def create_right_panel(self):
        """Criar painel direito"""
        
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
    
    def create_fallback_property_panel(self):
        """Criar painel fallback"""
        
        panel = QFrame()
        panel.setMinimumWidth(320)
        
        layout = QVBoxLayout(panel)
        
        title = QLabel("⚙️ Propriedades")
        title.setStyleSheet("font-weight: bold; padding: 8px; background-color: #4a90e2; color: white;")
        layout.addWidget(title)
        
        self.fallback_label = QLabel("CompletePropertyPanel não disponível")
        self.fallback_label.setAlignment(Qt.AlignCenter)
        self.fallback_label.setStyleSheet("color: #d9534f; padding: 20px;")
        layout.addWidget(self.fallback_label)
        
        layout.addStretch()
        
        return panel
    
    def create_canvas_toolbar(self):
        """Criar toolbar do canvas"""
        
        toolbar = QToolBar()
        toolbar.setObjectName("canvasToolbar")
        toolbar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        
        # Ações principais
        toolbar.addAction("🆕 Novo", self.new_workflow)
        toolbar.addAction("📂 Abrir", self.load_workflow)
        toolbar.addAction("💾 Salvar", self.save_workflow)
        toolbar.addSeparator()
        
        # Execução
        toolbar.addAction("▶️ Executar", self.run_workflow)
        toolbar.addAction("📅 Agendar", self.schedule_workflow)
        toolbar.addSeparator()
        
        # Validação
        toolbar.addAction("🔍 Validar", self.validate_workflow)
        
        return toolbar
    
    def apply_styles(self):
        """Aplicar estilos"""
        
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
            
            QToolBar#canvasToolbar {
                background-color: #2b2b2b;
                border: 1px solid #3c3c3c;
                border-radius: 4px;
                padding: 6px;
            }
            
            QToolBar#canvasToolbar QToolButton {
                background-color: #4a4a4a;
                border: 1px solid #5a5a5a;
                border-radius: 4px;
                padding: 6px 10px;
                color: #ffffff;
                font-weight: 500;
                margin: 1px;
            }
            
            QToolBar#canvasToolbar QToolButton:hover {
                background-color: #5a5a5a;
            }
        """)
    
    def connect_signals(self):
        """Conectar sinais"""
        
        try:
            # Sinais do cabeçalho
            if self.workflow_header and hasattr(self.workflow_header, 'workflow_changed'):
                self.workflow_header.workflow_changed.connect(self.mark_as_modified)
            
            # Sinais da paleta
            if self.activity_palette and hasattr(self.activity_palette, 'activity_dragged'):
                self.activity_palette.activity_dragged.connect(self.handle_activity_drag)
            
            # Sinais do canvas
            if self.canvas and hasattr(self.canvas, 'activity_dropped'):
                self.canvas.activity_dropped.connect(self.safe_handle_activity_drop)
            if self.canvas and hasattr(self.canvas, 'activity_selected'):
                self.canvas.activity_selected.connect(self.safe_handle_activity_selected)
            
            # Sinais do property panel
            if self.property_panel and hasattr(self.property_panel, 'property_changed'):
                self.property_panel.property_changed.connect(self.safe_handle_property_changed)
                self.logger.debug("✅ Sinal property_changed conectado")
            
            # Sinal do nome simples
            if self.simple_name_edit:
                self.simple_name_edit.textChanged.connect(self.on_simple_name_changed)
            
            self.logger.debug("✅ Sinais conectados")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao conectar sinais: {e}")
    
    def handle_activity_drag(self, activity_type: str, mime_data: QMimeData):
        """Tratar drag de atividade"""
        self.logger.debug(f"🖱️ Drag iniciado: {activity_type}")
    
    def safe_handle_activity_drop(self, activity_type: str, position: QPoint):
        """Tratar drop de atividade com mapeamento COMPLETO"""
        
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
            QMessageBox.critical(self, "Erro", f"Erro ao adicionar atividade:\n{str(e)}")
    
    def safe_create_activity(self, activity_type: str, position: QPoint) -> bool:
        """Criar atividade com mapeamento COMPLETO e parâmetros corretos"""
        
        try:
            # Usar mapeamento completo
            try:
                mapped_type = get_extended_activity_type(activity_type)
                self.logger.debug(f"✅ Tipo mapeado: {activity_type} -> {mapped_type.value}")
            except Exception as e:
                self.logger.error(f"❌ Erro no mapeamento: {e}")
                mapped_type = ActivityType.LOG_MESSAGE
            
            # Obter informações da atividade (usando string diretamente)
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
            
            # Adicionar parâmetros ESPECÍFICOS por tipo de atividade
            activity.parameters = self.get_default_parameters_for_activity_type(activity_type)
            
            # Log dos parâmetros criados
            self.logger.debug(f"📝 Parâmetros criados: {activity.parameters}")
            
            # Adicionar ao workflow
            self.current_workflow.add_activity(activity)
            
            # Atualizar canvas
            if self.canvas and hasattr(self.canvas, 'add_activity_item'):
                self.canvas.add_activity_item(activity)
            else:
                self.update_simple_canvas()
            
            # Selecionar atividade
            self.safe_select_activity(activity.id)
            
            # Marcar como modificado
            self.mark_as_modified()
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Erro na criação: {e}")
            return False
    
    def get_default_parameters_for_activity_type(self, activity_type: str) -> Dict[str, str]:
        """Obter parâmetros padrão CORRETOS para cada tipo de atividade"""
        
        defaults = {
            # Controle de Fluxo
            'start': {'message': 'Início do workflow'},
            'end': {'message': 'Fim do workflow', 'success_message': 'Workflow concluído com sucesso'},
            'decision': {'condition': '${variavel} == "valor"', 'true_path_label': 'Sim', 'false_path_label': 'Não'},
            
            # UI com Coordenadas
            'ui_click_coords': {
                'x_coordinate': '100', 'y_coordinate': '100', 'button': 'left',
                'wait_before': '0', 'wait_after': '0', 'selector': ''
            },
            'ui_double_click_coords': {
                'x_coordinate': '100', 'y_coordinate': '100',
                'wait_before': '0', 'wait_after': '0', 'selector': ''
            },
            'ui_right_click_coords': {
                'x_coordinate': '100', 'y_coordinate': '100',
                'wait_before': '0', 'wait_after': '0', 'selector': ''
            },
            
            # Interface de Usuário
            'ui_click': {'selector': '#elemento', 'wait_timeout': '5000'},
            'ui_type': {'selector': '#campo', 'text': 'Texto para digitar', 'clear_first': 'true'},
            'ui_get_text': {'selector': '#texto', 'output_variable': '${texto_obtido}'},
            
            # Web Automation
            'web_navigate': {'url': 'https://example.com', 'wait_for_load': 'true'},
            'web_form_fill': {
                'form_selector': 'form', 
                'fields': '{"campo1": "valor1", "campo2": "valor2"}',
                'submit_after': 'true',
                'wait_timeout': '5000'
            },
            'web_scrape': {
                'selector': '.content', 
                'output_variable': '${dados_extraidos}',
                'multiple': 'false',
                'attributes': 'text'
            },
            
            # Arquivos
            'read_file': {
                'file_path': 'arquivo.txt', 
                'encoding': 'utf-8', 
                'output_variable': '${conteudo}'
            },
            'write_file': {
                'file_path': 'arquivo.txt', 
                'content': 'Conteúdo do arquivo', 
                'encoding': 'utf-8',
                'mode': 'write'
            },
            
            # Base de Dados
            'db_query': {
                'query': 'SELECT * FROM tabela', 
                'output_variable': '${resultados}',
                'connection_string': 'sqlite:///database.db'
            },
            
            # Email
            'send_email': {
                'to': 'destinatario@email.com', 
                'subject': 'Assunto do email', 
                'body': 'Corpo do email',
                'smtp_server': 'smtp.gmail.com', 
                'smtp_port': '587', 
                'username': '', 
                'password': ''
            },
            
            # API
            'http_request': {
                'url': 'https://api.example.com/data', 
                'method': 'GET',
                'headers': '{"Content-Type": "application/json"}', 
                'output_variable': '${resposta}',
                'timeout': '30'
            },
            
            # IA
            'ai_chat': {
                'prompt': 'Qual é o significado da vida?', 
                'model': 'gpt-3.5-turbo', 
                'output_variable': '${resposta_ia}',
                'max_tokens': '150',
                'temperature': '0.7'
            },
            'ai_analyze_image': {
                'image_path': 'imagem.jpg', 
                'prompt': 'Descreva esta imagem', 
                'output_variable': '${descricao}',
                'model': 'gpt-4-vision'
            },
            
            # Básicas
            'log_message': {'message': 'Mensagem de log', 'level': 'INFO'},
            'delay': {'seconds': '1'},
            'set_variable': {'variable_name': 'minha_variavel', 'value': 'valor'},
            'get_variable': {'variable_name': 'minha_variavel', 'output_variable': '${resultado}'}
        }
        
        return defaults.get(activity_type, {'message': f'Atividade {activity_type}'})
    
    def safe_add_activity_from_type(self, activity_type: str):
        """Adicionar atividade por tipo (botão)"""
        
        try:
            if not self.current_workflow:
                self.new_workflow()
            
            # Posição automática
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
                
                # Carregar no CompletePropertyPanel
                if self.property_panel and hasattr(self.property_panel, 'load_activity'):
                    self.property_panel.load_activity(activity)
                    self.logger.debug(f"✅ Propriedades carregadas para: {activity.name}")
                elif hasattr(self, 'fallback_label'):
                    self.fallback_label.setText(f"Atividade: {activity.name}\nTipo: {activity.type.value}")
                
                self.activity_selected.emit(activity_id)
                
                self.logger.info(f"✅ Atividade selecionada: {activity.name}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao selecionar atividade: {e}")
    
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
                # Parâmetro
                self.selected_activity.parameters[property_name] = value
            
            # Atualizar canvas
            if self.canvas and hasattr(self.canvas, 'update_activity_item'):
                self.canvas.update_activity_item(self.selected_activity.id)
            else:
                self.update_simple_canvas()
            
            self.mark_as_modified()
            
            self.logger.debug(f"🔧 Propriedade alterada: {property_name} = {value}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao alterar propriedade: {e}")
    
    def on_simple_name_changed(self, text: str):
        """Tratar mudança do nome simples"""
        
        if self.current_workflow:
            self.current_workflow.name = text
            self.mark_as_modified()
    
    def mark_as_modified(self):
        """Marcar como modificado"""
        
        if not self.unsaved_changes:
            self.unsaved_changes = True
            self.workflow_changed.emit()
    
    def update_workflow_display(self):
        """Atualizar display do workflow"""
        
        # Atualizar cabeçalho
        if self.workflow_header and hasattr(self.workflow_header, 'load_workflow'):
            self.workflow_header.load_workflow(self.current_workflow)
        
        # Atualizar canvas simples
        if hasattr(self, 'simple_canvas_text'):
            self.update_simple_canvas()
    
    def update_simple_canvas(self):
        """Atualizar canvas simples com mapeamento correto"""
        
        if not hasattr(self, 'simple_canvas_text') or not self.simple_canvas_text:
            return
        
        if not self.current_workflow:
            self.simple_canvas_text.setText("Nenhum workflow carregado")
            return
        
        text_parts = [
            f"📋 Workflow: {self.current_workflow.name}",
            f"📊 Atividades: {len(self.current_workflow.activities)}",
            "",
            "🎭 ATIVIDADES (com mapeamento COMPLETO):",
            "=" * 60
        ]
        
        for i, activity in enumerate(self.current_workflow.activities, 1):
            # Usar get_extended_activity_info para obter info correta
            try:
                activity_info = get_extended_activity_info(activity.type)
                icon = activity_info.get('icon', '⚙️')
            except:
                icon = '⚙️'
            
            text_parts.extend([
                f"{i:2d}. {icon} {activity.name}",
                f"    🏷️ Tipo: {activity.type.value}",
                f"    📊 Status: {activity.status.value}",
            ])
            
            # Mostrar parâmetros principais
            if activity.parameters:
                key_params = []
                for param, value in list(activity.parameters.items())[:3]:  # Primeiros 3 parâmetros
                    if len(str(value)) > 30:
                        value = str(value)[:27] + "..."
                    key_params.append(f"{param}={value}")
                
                if key_params:
                    text_parts.append(f"    🔧 {', '.join(key_params)}")
                    
                if len(activity.parameters) > 3:
                    text_parts.append(f"    ... e mais {len(activity.parameters) - 3} parâmetros")
            
            text_parts.append("")
        
        self.simple_canvas_text.setText("\n".join(text_parts))
    
    # === AÇÕES DO TOOLBAR ===
    
    def new_workflow(self):
        """Criar novo workflow"""
        
        try:
            if EXTENDED_MODELS_AVAILABLE:
                self.current_workflow = ExtendedWorkflow(name="Novo Workflow")
            else:
                self.current_workflow = ExtendedWorkflow(name="Novo Workflow")
            
            self.selected_activity = None
            self.unsaved_changes = False
            
            # Limpar canvas
            if self.canvas and hasattr(self.canvas, 'clear'):
                self.canvas.clear()
            if self.canvas and hasattr(self.canvas, 'load_workflow'):
                self.canvas.load_workflow(self.current_workflow)
            
            # Limpar propriedades
            if self.property_panel and hasattr(self.property_panel, 'clear'):
                self.property_panel.clear()
            
            # Atualizar display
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
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.current_workflow.to_dict(), f, indent=2, ensure_ascii=False)
                
                self.unsaved_changes = False
                self.logger.info(f"💾 Workflow salvo: {filename}")
                QMessageBox.information(self, "Sucesso", "Workflow salvo com sucesso!")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar: {e}")
            QMessageBox.critical(self, "Erro", f"Erro ao salvar: {str(e)}")
    
    def load_workflow(self):
        """Carregar workflow"""
        
        try:
            filename, _ = QFileDialog.getOpenFileName(
                self, "Abrir Workflow", "",
                "JSON Files (*.json);;All Files (*)"
            )
            
            if filename:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                if EXTENDED_MODELS_AVAILABLE:
                    self.current_workflow = ExtendedWorkflow.from_dict(data)
                else:
                    self.current_workflow = ExtendedWorkflow.from_dict(data)
                
                self.selected_activity = None
                self.unsaved_changes = False
                
                # Atualizar canvas
                if self.canvas and hasattr(self.canvas, 'load_workflow'):
                    self.canvas.load_workflow(self.current_workflow)
                
                # Atualizar display
                self.update_workflow_display()
                
                self.logger.info(f"📂 Workflow carregado: {filename}")
                QMessageBox.information(self, "Sucesso", "Workflow carregado com sucesso!")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar: {e}")
            QMessageBox.critical(self, "Erro", f"Erro ao carregar: {str(e)}")
    
    def run_workflow(self):
        """Executar workflow"""
        
        try:
            if not self.current_workflow or not self.current_workflow.activities:
                QMessageBox.information(self, "Info", "Nenhum workflow ou atividades para executar")
                return
            
            reply = QMessageBox.question(
                self, "Executar Workflow",
                f"Executar workflow '{self.current_workflow.name}' com {len(self.current_workflow.activities)} atividades?\n\n"
                "Nota: Motor de execução em desenvolvimento.",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                QMessageBox.information(self, "Info", "Execução simulada concluída!")
        
        except Exception as e:
            self.logger.error(f"❌ Erro na execução: {e}")
            QMessageBox.critical(self, "Erro", f"Erro na execução: {str(e)}")
    
    def schedule_workflow(self):
        """Agendar workflow"""
        
        if self.workflow_header and hasattr(self.workflow_header, 'open_schedule_dialog'):
            self.workflow_header.open_schedule_dialog()
        else:
            self.open_simple_schedule_dialog()
    
    def open_simple_schedule_dialog(self):
        """Abrir diálogo simples de agendamento"""
        
        QMessageBox.information(
            self, "Agendamento",
            "📅 Funcionalidade de agendamento disponível!\n\n"
            "Para usar o agendamento completo, instale os\n"
            "componentes estendidos do sistema."
        )
    
    def validate_workflow(self):
        """Validar workflow"""
        
        if not self.current_workflow:
            QMessageBox.information(self, "Info", "Nenhum workflow para validar")
            return
        
        try:
            errors = []
            warnings = []
            
            # Validação básica
            if not self.current_workflow.activities:
                errors.append("Workflow não possui atividades")
            
            # Validar cada atividade com informações corretas
            for activity in self.current_workflow.activities:
                # Usar ActivityType para obter informações
                try:
                    activity_info = get_extended_activity_info(activity.type)
                    required_params = activity_info.get('required_params', [])
                    
                    # Verificar parâmetros obrigatórios
                    for param in required_params:
                        if param not in activity.parameters or not activity.parameters[param]:
                            errors.append(f"Atividade '{activity.name}': parâmetro obrigatório '{param}' não definido")
                    
                except Exception as e:
                    warnings.append(f"Atividade '{activity.name}': não foi possível validar completamente")
                
                # Validações específicas por tipo
                if 'x_coordinate' in activity.parameters and 'y_coordinate' in activity.parameters:
                    x = activity.parameters.get('x_coordinate', '0')
                    y = activity.parameters.get('y_coordinate', '0')
                    
                    try:
                        x_val = int(x)
                        y_val = int(y)
                        if x_val < 0 or y_val < 0:
                            warnings.append(f"Atividade '{activity.name}': coordenadas inválidas (X={x_val}, Y={y_val})")
                    except ValueError:
                        errors.append(f"Atividade '{activity.name}': coordenadas não numéricas")
                
                elif 'url' in activity.parameters:
                    url = activity.parameters['url']
                    if url and not url.startswith(('http://', 'https://')):
                        warnings.append(f"Atividade '{activity.name}': URL pode estar mal formada: {url}")
            
            # Mostrar resultados
            if errors:
                error_text = "\n".join([f"❌ {error}" for error in errors[:10]])
                if len(errors) > 10:
                    error_text += f"\n... e mais {len(errors) - 10} erro(s)"
                
                QMessageBox.critical(self, "Validação - Erros", f"Workflow inválido:\n\n{error_text}")
            elif warnings:
                warning_text = "\n".join([f"⚠️ {warning}" for warning in warnings[:10]])
                if len(warnings) > 10:
                    warning_text += f"\n... e mais {len(warnings) - 10} aviso(s)"
                
                QMessageBox.warning(self, "Validação - Avisos", f"Workflow com avisos:\n\n{warning_text}")
            else:
                QMessageBox.information(self, "Validação", "✅ Workflow válido!\n\nTodas as verificações passaram.")
        
        except Exception as e:
            self.logger.error(f"❌ Erro na validação: {e}")
            QMessageBox.critical(self, "Erro", f"Erro na validação: {str(e)}")
    
    # === MÉTODOS PÚBLICOS ===
    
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