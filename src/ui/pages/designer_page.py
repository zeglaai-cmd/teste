"""
Designer Page - VERSÃO COM TRATAMENTO ROBUSTO DE ERROS
Arquivo: src/ui/pages/designer_page.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import json
import logging
import traceback
from typing import Dict, List, Any, Optional

from src.core.models import Workflow, Activity, ActivityType, ActivityStatus, get_activity_type, get_activity_info

# Imports seguros dos componentes
try:
    from src.ui.components.workflow_canvas import WorkflowCanvas
    CANVAS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ WorkflowCanvas não disponível: {e}")
    CANVAS_AVAILABLE = False

try:
    from src.ui.components.property_panel import PropertyPanel
    PROPERTY_PANEL_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ PropertyPanel não disponível: {e}")
    PROPERTY_PANEL_AVAILABLE = False

try:
    from src.ui.components.activity_palette import ActivityPalette
    PALETTE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ ActivityPalette não disponível: {e}")
    PALETTE_AVAILABLE = False

class DesignerPage(QWidget):
    """Página do designer com tratamento robusto de erros"""
    
    # Sinais
    workflow_changed = Signal()
    activity_selected = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger("designer_page")
        self.logger.info("🎨 Designer Page SEGURO inicializando...")
        
        # Estado
        self.current_workflow: Optional[Workflow] = None
        self.selected_activity: Optional[Activity] = None
        self.unsaved_changes = False
        
        try:
            self.setup_ui()
            self.connect_signals()
            
            # Inicializar com workflow vazio
            self.new_workflow()
            
            self.logger.info("✅ Designer Page SEGURO inicializado")
            
        except Exception as e:
            self.logger.error(f"❌ Erro na inicialização do Designer: {e}")
            self.logger.error(f"📊 Traceback: {traceback.format_exc()}")
            self.show_error_interface(f"Erro na inicialização: {str(e)}")
    
    def show_error_interface(self, error_message: str):
        """Mostrar interface de erro"""
        
        layout = QVBoxLayout(self)
        
        # Ícone de erro
        error_icon = QLabel("❌")
        error_icon.setAlignment(Qt.AlignCenter)
        error_icon.setStyleSheet("font-size: 48px; color: #d9534f; margin: 20px;")
        
        # Mensagem
        error_label = QLabel("Designer Page - Erro")
        error_label.setAlignment(Qt.AlignCenter)
        error_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #d9534f; margin: 10px;")
        
        # Detalhes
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
        """Configurar interface com fallbacks seguros"""
        
        # Layout principal
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(6)
        
        # === PAINEL ESQUERDO - PALETA ===
        if PALETTE_AVAILABLE:
            try:
                self.activity_palette = ActivityPalette()
                left_panel = self.create_left_panel()
                main_layout.addWidget(left_panel)
                self.logger.debug("✅ ActivityPalette carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no ActivityPalette: {e}")
                left_panel = self.create_simple_palette()
                main_layout.addWidget(left_panel)
        else:
            left_panel = self.create_simple_palette()
            main_layout.addWidget(left_panel)
        
        # === ÁREA CENTRAL - CANVAS ===
        center_frame = QFrame()
        center_frame.setObjectName("centerFrame")
        center_frame.setFrameStyle(QFrame.StyledPanel)
        
        center_layout = QVBoxLayout(center_frame)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)
        
        # Toolbar
        toolbar = self.create_canvas_toolbar()
        center_layout.addWidget(toolbar)
        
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
        
        main_layout.addWidget(center_frame, 1)
        
        # === PAINEL DIREITO - PROPRIEDADES ===
        if PROPERTY_PANEL_AVAILABLE:
            try:
                self.property_panel = PropertyPanel()
                right_panel = self.create_right_panel()
                main_layout.addWidget(right_panel)
                self.logger.debug("✅ PropertyPanel carregado")
            except Exception as e:
                self.logger.error(f"❌ Erro no PropertyPanel: {e}")
                right_panel = self.create_simple_property_panel()
                main_layout.addWidget(right_panel)
        else:
            right_panel = self.create_simple_property_panel()
            main_layout.addWidget(right_panel)
        
        # Aplicar estilos
        self.apply_styles()
    
    def create_simple_palette(self):
        """Criar paleta simples (fallback)"""
        
        panel = QFrame()
        panel.setMinimumWidth(250)
        panel.setMaximumWidth(320)
        
        layout = QVBoxLayout(panel)
        
        title = QLabel("🎭 Atividades")
        title.setStyleSheet("font-weight: bold; padding: 8px; background-color: #4a90e2; color: white;")
        layout.addWidget(title)
        
        # Botões simples para atividades
        activities = [
            ("📝 Log Message", "log_message"),
            ("⏱️ Delay", "delay"),
            ("🖱️ UI Click", "ui_click"),
            ("⌨️ UI Type", "ui_type"),
            ("🌐 Web Navigate", "web_navigate"),
            ("📂 Read File", "read_file"),
            ("💾 Write File", "write_file"),
            ("🤖 AI Chat", "ai_chat")
        ]
        
        for name, activity_type in activities:
            btn = QPushButton(name)
            btn.setMinimumHeight(30)
            btn.clicked.connect(lambda checked, t=activity_type: self.safe_add_activity_from_type(t))
            layout.addWidget(btn)
        
        layout.addStretch()
        
        return panel
    
    def create_simple_canvas(self):
        """Criar canvas simples (fallback)"""
        
        canvas = QTextEdit()
        canvas.setPlaceholderText("Canvas Simples\n\nUse os botões da paleta para adicionar atividades")
        canvas.setReadOnly(True)
        canvas.setStyleSheet("""
            QTextEdit {
                background-color: #353535;
                color: #ffffff;
                border: 1px solid #4c4c4c;
                border-radius: 4px;
                font-family: 'Consolas', monospace;
            }
        """)
        return canvas
    
    def create_simple_property_panel(self):
        """Criar painel simples de propriedades (fallback)"""
        
        panel = QFrame()
        panel.setMinimumWidth(280)
        
        layout = QVBoxLayout(panel)
        
        title = QLabel("⚙️ Propriedades")
        title.setStyleSheet("font-weight: bold; padding: 8px; background-color: #4a90e2; color: white;")
        layout.addWidget(title)
        
        self.simple_property_label = QLabel("Selecione uma atividade\npara ver suas propriedades")
        self.simple_property_label.setAlignment(Qt.AlignCenter)
        self.simple_property_label.setStyleSheet("color: #7a7a7a; padding: 20px;")
        layout.addWidget(self.simple_property_label)
        
        layout.addStretch()
        
        return panel
    
    def create_left_panel(self):
        """Criar painel esquerdo"""
        
        panel = QFrame()
        panel.setObjectName("leftPanel")
        panel.setMinimumWidth(250)
        panel.setMaximumWidth(320)
        panel.setFrameStyle(QFrame.StyledPanel)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(6, 6, 6, 6)
        
        title_label = QLabel("🎭 Atividades")
        title_label.setObjectName("panelTitle")
        layout.addWidget(title_label)
        
        layout.addWidget(self.activity_palette)
        
        return panel
    
    def create_right_panel(self):
        """Criar painel direito"""
        
        panel = QFrame()
        panel.setObjectName("rightPanel")
        panel.setMinimumWidth(280)
        panel.setMaximumWidth(400)
        panel.setFrameStyle(QFrame.StyledPanel)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(6, 6, 6, 6)
        
        title_label = QLabel("⚙️ Propriedades")
        title_label.setObjectName("panelTitle")
        layout.addWidget(title_label)
        
        layout.addWidget(self.property_panel)
        
        return panel
    
    def create_canvas_toolbar(self):
        """Criar toolbar"""
        
        toolbar = QToolBar()
        toolbar.setObjectName("canvasToolbar")
        toolbar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        
        # Ações básicas
        toolbar.addAction("🆕 Novo", self.new_workflow)
        toolbar.addAction("📂 Abrir", self.load_workflow)
        toolbar.addAction("💾 Salvar", self.save_workflow)
        toolbar.addSeparator()
        toolbar.addAction("▶️ Executar", self.run_workflow)
        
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
                padding: 8px 12px;
                color: #ffffff;
                font-weight: 500;
                margin: 1px;
            }
            
            QToolBar#canvasToolbar QToolButton:hover {
                background-color: #5a5a5a;
            }
        """)
    
    def connect_signals(self):
        """Conectar sinais com tratamento seguro"""
        
        try:
            # Sinais da paleta
            if hasattr(self, 'activity_palette') and hasattr(self.activity_palette, 'activity_dragged'):
                self.activity_palette.activity_dragged.connect(self.handle_activity_drag)
            
            # Sinais do canvas
            if hasattr(self.canvas, 'activity_dropped'):
                self.canvas.activity_dropped.connect(self.safe_handle_activity_drop)
            if hasattr(self.canvas, 'activity_selected'):
                self.canvas.activity_selected.connect(self.safe_handle_activity_selected)
            
            # Sinais do painel de propriedades
            if hasattr(self, 'property_panel') and hasattr(self.property_panel, 'property_changed'):
                self.property_panel.property_changed.connect(self.safe_handle_property_changed)
            
            self.logger.debug("✅ Sinais conectados com segurança")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao conectar sinais: {e}")
    
    def safe_handle_activity_drop(self, activity_type: str, position: QPoint):
        """Tratar drop de atividade com segurança TOTAL"""
        
        try:
            self.logger.info(f"🎯 INICIANDO drop seguro: {activity_type} na posição {position.x()}, {position.y()}")
            
            # Verificar se há workflow atual
            if not self.current_workflow:
                self.logger.info("📋 Criando novo workflow para atividade")
                self.new_workflow()
            
            # Tentar criar atividade com múltiplas verificações
            success = self.safe_create_activity(activity_type, position)
            
            if success:
                self.logger.info("✅ Drop de atividade concluído com sucesso")
            else:
                self.logger.warning("⚠️ Drop de atividade falhou, mas sistema continua estável")
            
        except Exception as e:
            self.logger.error(f"❌ ERRO CRÍTICO no drop: {e}")
            self.logger.error(f"📊 Traceback completo: {traceback.format_exc()}")
            
            # Mostrar erro para o usuário
            QMessageBox.critical(
                self, "Erro no Drop",
                f"Erro ao adicionar atividade:\n\n{str(e)}\n\nO sistema continua funcionando."
            )
    
    def safe_create_activity(self, activity_type: str, position: QPoint) -> bool:
        """Criar atividade com todas as verificações de segurança"""
        
        try:
            self.logger.debug(f"🔨 Criando atividade tipo: {activity_type}")
            
            # 1. Verificar e mapear tipo de atividade
            try:
                mapped_type = get_activity_type(activity_type)
                self.logger.debug(f"✅ Tipo mapeado: {activity_type} -> {mapped_type}")
            except Exception as e:
                self.logger.error(f"❌ Erro no mapeamento de tipo: {e}")
                # Fallback para tipo básico
                mapped_type = ActivityType.LOG_MESSAGE
                self.logger.info(f"🔄 Usando tipo fallback: {mapped_type}")
            
            # 2. Obter informações da atividade
            try:
                activity_info = get_activity_info(mapped_type)
                self.logger.debug(f"✅ Info da atividade obtida: {activity_info.get('name', 'Unknown')}")
            except Exception as e:
                self.logger.error(f"❌ Erro ao obter info da atividade: {e}")
                # Fallback para info básica
                activity_info = {
                    'name': activity_type,
                    'required_params': [],
                    'color': '#4a90e2'
                }
                self.logger.info("🔄 Usando info fallback")
            
            # 3. Criar objeto Activity
            try:
                activity = Activity(
                    type=mapped_type,
                    name=activity_info.get('name', activity_type),
                    position={"x": float(position.x()), "y": float(position.y())},
                    color=activity_info.get('color', '#4a90e2')
                )
                self.logger.debug(f"✅ Objeto Activity criado: {activity.id}")
            except Exception as e:
                self.logger.error(f"❌ Erro ao criar objeto Activity: {e}")
                return False
            
            # 4. Adicionar parâmetros padrão
            try:
                required_params = activity_info.get('required_params', [])
                for param in required_params:
                    default_value = self.get_safe_default_parameter_value(param, mapped_type)
                    activity.parameters[param] = default_value
                    self.logger.debug(f"✅ Parâmetro adicionado: {param} = {default_value}")
            except Exception as e:
                self.logger.error(f"❌ Erro ao adicionar parâmetros: {e}")
                # Continuar sem parâmetros padrão
            
            # 5. Adicionar ao workflow
            try:
                self.current_workflow.add_activity(activity)
                self.logger.debug("✅ Atividade adicionada ao workflow")
            except Exception as e:
                self.logger.error(f"❌ Erro ao adicionar ao workflow: {e}")
                return False
            
            # 6. Atualizar canvas
            try:
                if hasattr(self.canvas, 'add_activity_item'):
                    self.canvas.add_activity_item(activity)
                    self.logger.debug("✅ Atividade adicionada ao canvas gráfico")
                else:
                    self.update_simple_canvas()
                    self.logger.debug("✅ Canvas simples atualizado")
            except Exception as e:
                self.logger.error(f"❌ Erro ao atualizar canvas: {e}")
                # Continuar sem atualizar canvas
            
            # 7. Selecionar atividade (opcional)
            try:
                self.safe_select_activity(activity.id)
                self.logger.debug("✅ Atividade selecionada")
            except Exception as e:
                self.logger.error(f"❌ Erro ao selecionar atividade: {e}")
                # Continuar sem selecionar
            
            # 8. Marcar como modificado
            try:
                self.mark_as_modified()
                self.logger.debug("✅ Workflow marcado como modificado")
            except Exception as e:
                self.logger.error(f"❌ Erro ao marcar como modificado: {e}")
            
            self.logger.info(f"🎉 Atividade criada com sucesso: {activity.name} ({activity.id})")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ ERRO GERAL na criação da atividade: {e}")
            self.logger.error(f"📊 Traceback: {traceback.format_exc()}")
            return False
    
    def get_safe_default_parameter_value(self, param: str, activity_type: ActivityType) -> str:
        """Obter valor padrão seguro para parâmetro"""
        
        try:
            defaults = {
                'message': f"Mensagem da atividade {activity_type.value}",
                'seconds': "1",
                'text': "Texto para digitar",
                'url': "https://example.com",
                'selector': "#elemento",
                'file_path': "arquivo.txt",
                'prompt': "Prompt para IA",
                'variable_name': "minha_variavel",
                'value': "valor"
            }
            
            return defaults.get(param, "")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao obter valor padrão para {param}: {e}")
            return ""
    
    def safe_add_activity_from_type(self, activity_type: str):
        """Adicionar atividade por tipo (botão da paleta simples)"""
        
        try:
            if not self.current_workflow:
                self.new_workflow()
            
            # Posição automática
            y_offset = len(self.current_workflow.activities) * 80 + 50
            position = QPoint(100, y_offset)
            
            self.safe_handle_activity_drop(activity_type, position)
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar atividade por tipo: {e}")
            QMessageBox.warning(self, "Erro", f"Erro ao adicionar atividade: {str(e)}")
    
    def safe_select_activity(self, activity_id: str):
        """Selecionar atividade com segurança"""
        
        try:
            if not self.current_workflow:
                return
            
            activity = self.current_workflow.get_activity(activity_id)
            if activity:
                self.selected_activity = activity
                
                # Atualizar painel de propriedades
                if hasattr(self, 'property_panel') and hasattr(self.property_panel, 'load_activity'):
                    self.property_panel.load_activity(activity)
                elif hasattr(self, 'simple_property_label'):
                    self.simple_property_label.setText(f"Atividade: {activity.name}\nTipo: {activity.type.value}")
                
                # Emitir sinal
                self.activity_selected.emit(activity_id)
                
                self.logger.debug(f"✅ Atividade selecionada com segurança: {activity.name}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao selecionar atividade: {e}")
    
    def safe_handle_activity_selected(self, activity_id: str):
        """Tratar seleção de atividade com segurança"""
        
        try:
            self.logger.debug(f"🎯 Seleção de atividade: {activity_id}")
            self.safe_select_activity(activity_id)
        except Exception as e:
            self.logger.error(f"❌ Erro no handle de seleção: {e}")
    
    def safe_handle_property_changed(self, property_name: str, value: Any):
        """Tratar mudança de propriedade com segurança"""
        
        try:
            if not self.selected_activity:
                return
            
            if property_name == 'name':
                self.selected_activity.name = str(value)
            elif property_name in ['timeout', 'retry_count']:
                setattr(self.selected_activity, property_name, int(value))
            elif property_name == 'continue_on_error':
                self.selected_activity.continue_on_error = bool(value)
            else:
                # Parâmetro da atividade
                self.selected_activity.parameters[property_name] = value
            
            # Atualizar canvas
            if hasattr(self.canvas, 'update_activity_item'):
                self.canvas.update_activity_item(self.selected_activity.id)
            else:
                self.update_simple_canvas()
            
            self.mark_as_modified()
            
            self.logger.debug(f"🔧 Propriedade alterada com segurança: {property_name} = {value}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao alterar propriedade: {e}")
    
    def handle_activity_drag(self, activity_type: str, mime_data: QMimeData):
        """Tratar drag de atividade"""
        self.logger.debug(f"🖱️ Drag iniciado: {activity_type}")
    
    def mark_as_modified(self):
        """Marcar como modificado"""
        if not self.unsaved_changes:
            self.unsaved_changes = True
            self.workflow_changed.emit()
    
    def update_simple_canvas(self):
        """Atualizar canvas simples"""
        
        if not hasattr(self.canvas, 'setText'):
            return
        
        if not self.current_workflow:
            self.canvas.setText("Nenhum workflow carregado")
            return
        
        text_parts = [
            f"📋 Workflow: {self.current_workflow.name}",
            f"📊 Atividades: {len(self.current_workflow.activities)}",
            "",
            "🎭 ATIVIDADES:",
            "=" * 50
        ]
        
        for i, activity in enumerate(self.current_workflow.activities, 1):
            activity_info = get_activity_info(activity.type)
            icon = activity_info.get('icon', '⚙️')
            
            text_parts.extend([
                f"{i:2d}. {icon} {activity.name}",
                f"    Tipo: {activity.type.value}",
                f"    Status: {activity.status.value}",
                ""
            ])
        
        self.canvas.setText("\n".join(text_parts))
    
    # === AÇÕES DO TOOLBAR ===
    
    def new_workflow(self):
        """Criar novo workflow"""
        try:
            self.logger.info("🆕 Criando novo workflow...")
            
            self.current_workflow = Workflow(name="Novo Workflow")
            self.selected_activity = None
            self.unsaved_changes = False
            
            if hasattr(self.canvas, 'clear'):
                self.canvas.clear()
            if hasattr(self.canvas, 'load_workflow'):
                self.canvas.load_workflow(self.current_workflow)
            else:
                self.update_simple_canvas()
            
            if hasattr(self, 'property_panel') and hasattr(self.property_panel, 'clear'):
                self.property_panel.clear()
            
            self.logger.info("✅ Novo workflow criado")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar novo workflow: {e}")
    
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
                
                self.current_workflow = Workflow.from_dict(data)
                self.selected_activity = None
                self.unsaved_changes = False
                
                if hasattr(self.canvas, 'load_workflow'):
                    self.canvas.load_workflow(self.current_workflow)
                else:
                    self.update_simple_canvas()
                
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
            
            reply = QMessageBox.information(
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
    
    # === MÉTODOS PÚBLICOS ===
    
    def get_current_workflow(self) -> Optional[Workflow]:
        """Obter workflow atual"""
        return self.current_workflow
    
    def set_current_workflow(self, workflow: Workflow):
        """Definir workflow atual"""
        self.current_workflow = workflow
        self.selected_activity = None
        self.unsaved_changes = False
        
        if hasattr(self.canvas, 'load_workflow'):
            self.canvas.load_workflow(workflow)
        else:
            self.update_simple_canvas()
        
        self.workflow_changed.emit()
    
    def has_unsaved_changes(self) -> bool:
        """Verificar mudanças não salvas"""
        return self.unsaved_changes