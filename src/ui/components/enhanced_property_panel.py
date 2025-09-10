"""
Enhanced Property Panel - Painel de propriedades com coordenadas e configurações avançadas
Arquivo: src/ui/components/enhanced_property_panel.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import logging
from typing import Optional, Dict, Any

from src.core.models import Activity, get_activity_info

class CoordinateEditor(QWidget):
    """Editor de coordenadas X,Y para cliques"""
    
    coordinates_changed = Signal(int, int)  # x, y
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configurar interface"""
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        # Campo X
        layout.addWidget(QLabel("X:"))
        self.x_spin = QSpinBox()
        self.x_spin.setRange(0, 9999)
        self.x_spin.valueChanged.connect(self.emit_coordinates)
        layout.addWidget(self.x_spin)
        
        # Campo Y  
        layout.addWidget(QLabel("Y:"))
        self.y_spin = QSpinBox()
        self.y_spin.setRange(0, 9999)
        self.y_spin.valueChanged.connect(self.emit_coordinates)
        layout.addWidget(self.y_spin)
        
        # Botão para capturar posição do mouse
        self.capture_btn = QPushButton("📍")
        self.capture_btn.setFixedSize(30, 24)
        self.capture_btn.setToolTip("Capturar posição do mouse")
        self.capture_btn.clicked.connect(self.capture_mouse_position)
        layout.addWidget(self.capture_btn)
        
        # Timer para captura
        self.capture_timer = QTimer()
        self.capture_timer.timeout.connect(self.do_capture)
        
    def set_coordinates(self, x: int, y: int):
        """Definir coordenadas"""
        
        self.x_spin.blockSignals(True)
        self.y_spin.blockSignals(True)
        
        self.x_spin.setValue(x)
        self.y_spin.setValue(y)
        
        self.x_spin.blockSignals(False)
        self.y_spin.blockSignals(False)
    
    def get_coordinates(self) -> tuple:
        """Obter coordenadas"""
        return (self.x_spin.value(), self.y_spin.value())
    
    def emit_coordinates(self):
        """Emitir sinal de mudança"""
        x, y = self.get_coordinates()
        self.coordinates_changed.emit(x, y)
    
    def capture_mouse_position(self):
        """Capturar posição do mouse após delay"""
        
        # Mudar texto do botão
        self.capture_btn.setText("3")
        self.capture_btn.setEnabled(False)
        
        # Countdown
        self.countdown = 3
        self.countdown_timer = QTimer()
        self.countdown_timer.timeout.connect(self.update_countdown)
        self.countdown_timer.start(1000)
        
        # Capturar após 3 segundos
        QTimer.singleShot(3000, self.do_capture)
    
    def update_countdown(self):
        """Atualizar countdown"""
        
        self.countdown -= 1
        
        if self.countdown > 0:
            self.capture_btn.setText(str(self.countdown))
        else:
            self.countdown_timer.stop()
    
    def do_capture(self):
        """Executar captura da posição"""
        
        # Obter posição do cursor
        cursor_pos = QCursor.pos()
        
        # Definir coordenadas
        self.set_coordinates(cursor_pos.x(), cursor_pos.y())
        
        # Restaurar botão
        self.capture_btn.setText("📍")
        self.capture_btn.setEnabled(True)
        
        # Emitir mudança
        self.emit_coordinates()
        
        # Feedback visual
        QToolTip.showText(
            cursor_pos, 
            f"Capturado: X={cursor_pos.x()}, Y={cursor_pos.y()}", 
            None, 
            QRect(), 
            2000
        )

class StartEndSelector(QWidget):
    """Seletor para atividades de início/fim"""
    
    start_activity_changed = Signal(str)
    end_activity_added = Signal(str)
    end_activity_removed = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.current_workflow = None
        self.setup_ui()
    
    def setup_ui(self):
        """Configurar interface"""
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        # Grupo de início
        start_group = QGroupBox("🟢 Atividade de Início")
        start_layout = QVBoxLayout(start_group)
        
        self.start_combo = QComboBox()
        self.start_combo.addItem("Nenhuma selecionada", "")
        self.start_combo.currentDataChanged.connect(self.on_start_changed)
        start_layout.addWidget(self.start_combo)
        
        layout.addWidget(start_group)
        
        # Grupo de fim
        end_group = QGroupBox("🔴 Atividades de Fim")
        end_layout = QVBoxLayout(end_group)
        
        # Lista de atividades de fim
        self.end_list = QListWidget()
        self.end_list.setMaximumHeight(100)
        end_layout.addWidget(self.end_list)
        
        # Botões para gerenciar fim
        end_buttons_layout = QHBoxLayout()
        
        self.add_end_btn = QPushButton("➕ Adicionar")
        self.add_end_btn.clicked.connect(self.add_end_activity)
        end_buttons_layout.addWidget(self.add_end_btn)
        
        self.remove_end_btn = QPushButton("➖ Remover")
        self.remove_end_btn.clicked.connect(self.remove_end_activity)
        end_buttons_layout.addWidget(self.remove_end_btn)
        
        end_layout.addLayout(end_buttons_layout)
        
        layout.addWidget(end_group)
    
    def load_workflow(self, workflow):
        """Carregar workflow"""
        
        self.current_workflow = workflow
        
        # Limpar combos
        self.start_combo.clear()
        self.start_combo.addItem("Nenhuma selecionada", "")
        
        self.end_list.clear()
        
        # Adicionar atividades
        for activity in workflow.activities:
            self.start_combo.addItem(f"{activity.name}", activity.id)
        
        # Selecionar início atual
        if hasattr(workflow, 'start_activity_id') and workflow.start_activity_id:
            index = self.start_combo.findData(workflow.start_activity_id)
            if index >= 0:
                self.start_combo.setCurrentIndex(index)
        
        # Carregar atividades de fim
        if hasattr(workflow, 'end_activity_ids'):
            for end_id in workflow.end_activity_ids:
                activity = workflow.get_activity(end_id)
                if activity:
                    self.end_list.addItem(f"🔴 {activity.name}")
                    self.end_list.item(self.end_list.count() - 1).setData(Qt.UserRole, end_id)
    
    def on_start_changed(self, activity_id):
        """Tratar mudança de atividade de início"""
        
        if activity_id:
            self.start_activity_changed.emit(activity_id)
    
    def add_end_activity(self):
        """Adicionar atividade de fim"""
        
        if not self.current_workflow:
            return
        
        # Diálogo para seleção
        dialog = QDialog(self)
        dialog.setWindowTitle("Selecionar Atividade de Fim")
        dialog.resize(300, 200)
        
        layout = QVBoxLayout(dialog)
        
        combo = QComboBox()
        for activity in self.current_workflow.activities:
            combo.addItem(activity.name, activity.id)
        
        layout.addWidget(QLabel("Atividade:"))
        layout.addWidget(combo)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        
        if dialog.exec() == QDialog.Accepted:
            activity_id = combo.currentData()
            activity = self.current_workflow.get_activity(activity_id)
            
            if activity:
                # Verificar se já não está na lista
                for i in range(self.end_list.count()):
                    if self.end_list.item(i).data(Qt.UserRole) == activity_id:
                        QMessageBox.information(self, "Info", "Atividade já está na lista de fim")
                        return
                
                # Adicionar à lista
                self.end_list.addItem(f"🔴 {activity.name}")
                self.end_list.item(self.end_list.count() - 1).setData(Qt.UserRole, activity_id)
                
                # Emitir sinal
                self.end_activity_added.emit(activity_id)
    
    def remove_end_activity(self):
        """Remover atividade de fim"""
        
        current_item = self.end_list.currentItem()
        if current_item:
            activity_id = current_item.data(Qt.UserRole)
            
            # Remover da lista
            self.end_list.takeItem(self.end_list.row(current_item))
            
            # Emitir sinal
            self.end_activity_removed.emit(activity_id)

class EnhancedPropertyPanel(QScrollArea):
    """Painel de propriedades melhorado"""
    
    property_changed = Signal(str, object)
    start_activity_changed = Signal(str)
    end_activity_added = Signal(str)
    end_activity_removed = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("enhanced_property_panel")
        self.current_activity: Optional[Activity] = None
        self.current_workflow = None
        self._updating = False
        
        self.setup_ui()
        
        self.logger.info("✅ Enhanced PropertyPanel inicializado")
    
    def setup_ui(self):
        """Configurar interface"""
        
        self.setWidgetResizable(True)
        self.setMinimumWidth(320)
        self.setMaximumWidth(450)
        
        # Widget principal
        main_widget = QWidget()
        self.main_layout = QVBoxLayout(main_widget)
        self.main_layout.setSpacing(8)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        
        # Cabeçalho
        header_label = QLabel("⚙️ Propriedades Avançadas")
        header_label.setStyleSheet("""
            QLabel {
                background-color: #4a90e2;
                color: white;
                font-weight: bold;
                font-size: 14px;
                padding: 10px;
                border-radius: 6px;
            }
        """)
        self.main_layout.addWidget(header_label)
        
        # Abas
        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)
        
        # Aba de propriedades da atividade
        self.activity_tab = QWidget()
        self.activity_layout = QVBoxLayout(self.activity_tab)
        self.tab_widget.addTab(self.activity_tab, "📝 Atividade")
        
        # Aba de configurações do workflow
        self.workflow_tab = QWidget()
        self.workflow_layout = QVBoxLayout(self.workflow_tab)
        self.tab_widget.addTab(self.workflow_tab, "🎯 Workflow")
        
        # Configurar aba do workflow
        self.setup_workflow_tab()
        
        # Mensagem vazia
        self.empty_label = QLabel("Selecione uma atividade")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("color: #7a7a7a; padding: 20px;")
        self.activity_layout.addWidget(self.empty_label)
        
        self.main_layout.addStretch()
        self.setWidget(main_widget)
    
    def setup_workflow_tab(self):
        """Configurar aba do workflow"""
        
        # Seletor de início/fim
        self.start_end_selector = StartEndSelector()
        self.start_end_selector.start_activity_changed.connect(self.start_activity_changed)
        self.start_end_selector.end_activity_added.connect(self.end_activity_added)
        self.start_end_selector.end_activity_removed.connect(self.end_activity_removed)
        
        self.workflow_layout.addWidget(self.start_end_selector)
        
        # Estatísticas do workflow
        stats_group = QGroupBox("📊 Estatísticas")
        stats_layout = QFormLayout(stats_group)
        
        self.activity_count_label = QLabel("0")
        self.connection_count_label = QLabel("0")
        self.validation_label = QLabel("⚠️ Não validado")
        
        stats_layout.addRow("Atividades:", self.activity_count_label)
        stats_layout.addRow("Conexões:", self.connection_count_label)
        stats_layout.addRow("Status:", self.validation_label)
        
        self.workflow_layout.addWidget(stats_group)
        
        # Botão de validação
        self.validate_btn = QPushButton("🔍 Validar Workflow")
        self.validate_btn.clicked.connect(self.validate_workflow)
        self.workflow_layout.addWidget(self.validate_btn)
        
        self.workflow_layout.addStretch()
    
    def load_activity(self, activity: Activity):
        """Carregar atividade"""
        
        if self._updating or not activity:
            return
        
        if self.current_activity and self.current_activity.id == activity.id:
            return
        
        self._updating = True
        
        try:
            self.current_activity = activity
            
            # Limpar layout da atividade
            self.clear_activity_content()
            
            # Esconder mensagem vazia
            self.empty_label.hide()
            
            # Criar formulário baseado no tipo de atividade
            self.create_activity_form()
            
        finally:
            self._updating = False
    
    def load_workflow(self, workflow):
        """Carregar workflow"""
        
        self.current_workflow = workflow
        
        # Carregar na aba do workflow
        self.start_end_selector.load_workflow(workflow)
        
        # Atualizar estatísticas
        self.update_workflow_stats()
    
    def clear_activity_content(self):
        """Limpar conteúdo da atividade"""
        
        # Remover todos os widgets except empty_label
        for i in reversed(range(self.activity_layout.count())):
            item = self.activity_layout.itemAt(i)
            if item and item.widget() and item.widget() != self.empty_label:
                item.widget().deleteLater()
    
    def create_activity_form(self):
        """Criar formulário da atividade"""
        
        if not self.current_activity:
            return
        
        # Grupo básico
        basic_group = QGroupBox("📝 Propriedades Básicas")
        basic_layout = QFormLayout(basic_group)
        
        # Nome
        self.name_edit = QLineEdit(self.current_activity.name)
        self.name_edit.textChanged.connect(lambda text: self.emit_change('name', text))
        basic_layout.addRow("Nome:", self.name_edit)
        
        # Tipo (readonly)
        type_label = QLabel(self.current_activity.type.value)
        type_label.setStyleSheet("color: #4a90e2; font-weight: bold;")
        basic_layout.addRow("Tipo:", type_label)
        
        self.activity_layout.addWidget(basic_group)
        
        # Grupo de parâmetros específicos baseado no tipo
        self.create_type_specific_form()
        
        # Grupo de configurações avançadas
        advanced_group = QGroupBox("🔧 Configurações Avançadas")
        advanced_layout = QFormLayout(advanced_group)
        
        # Timeout
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 3600)
        self.timeout_spin.setValue(self.current_activity.timeout)
        self.timeout_spin.valueChanged.connect(lambda val: self.emit_change('timeout', val))
        advanced_layout.addRow("Timeout (seg):", self.timeout_spin)
        
        # Continue on error
        self.continue_check = QCheckBox()
        self.continue_check.setChecked(self.current_activity.continue_on_error)
        self.continue_check.toggled.connect(lambda checked: self.emit_change('continue_on_error', checked))
        advanced_layout.addRow("Continuar se erro:", self.continue_check)
        
        self.activity_layout.addWidget(advanced_group)
    
    def create_type_specific_form(self):
        """Criar formulário específico do tipo"""
        
        activity_type = self.current_activity.type.value
        
        # Formulários específicos para tipos com coordenadas
        if 'coords' in activity_type or activity_type in ['ui_click_coords', 'ui_double_click_coords', 'ui_right_click_coords']:
            self.create_coordinates_form()
        
        # Formulário para atividades de UI normais
        elif activity_type.startswith('ui_'):
            self.create_ui_form()
        
        # Formulário para atividades web
        elif activity_type.startswith('web_'):
            self.create_web_form()
        
        # Formulário para atividades de arquivo
        elif activity_type in ['read_file', 'write_file']:
            self.create_file_form()
        
        # Formulário genérico
        else:
            self.create_generic_form()
    
    def create_coordinates_form(self):
        """Criar formulário para atividades com coordenadas"""
        
        coords_group = QGroupBox("🖱️ Coordenadas de Clique")
        coords_layout = QFormLayout(coords_group)
        
        # Editor de coordenadas
        self.coords_editor = CoordinateEditor()
        
        # Carregar coordenadas atuais
        x = int(self.current_activity.parameters.get('x_coordinate', 0))
        y = int(self.current_activity.parameters.get('y_coordinate', 0))
        self.coords_editor.set_coordinates(x, y)
        
        self.coords_editor.coordinates_changed.connect(self.on_coordinates_changed)
        coords_layout.addRow("Posição:", self.coords_editor)
        
        # Seletor opcional (se disponível)
        self.selector_edit = QLineEdit(self.current_activity.parameters.get('selector', ''))
        self.selector_edit.setPlaceholderText("Ex: #button, .class, xpath://...")
        self.selector_edit.textChanged.connect(lambda text: self.emit_change('selector', text))
        coords_layout.addRow("Seletor (opcional):", self.selector_edit)
        
        # Tipo de botão
        if 'right_click' not in self.current_activity.type.value:
            self.button_combo = QComboBox()
            self.button_combo.addItems(['left', 'right', 'middle'])
            self.button_combo.setCurrentText(self.current_activity.parameters.get('button', 'left'))
            self.button_combo.currentTextChanged.connect(lambda text: self.emit_change('button', text))
            coords_layout.addRow("Botão:", self.button_combo)
        
        # Delays
        self.wait_before_spin = QSpinBox()
        self.wait_before_spin.setRange(0, 10000)
        self.wait_before_spin.setValue(int(self.current_activity.parameters.get('wait_before', 0)))
        self.wait_before_spin.valueChanged.connect(lambda val: self.emit_change('wait_before', str(val)))
        coords_layout.addRow("Aguardar antes (ms):", self.wait_before_spin)
        
        self.wait_after_spin = QSpinBox()
        self.wait_after_spin.setRange(0, 10000)
        self.wait_after_spin.setValue(int(self.current_activity.parameters.get('wait_after', 0)))
        self.wait_after_spin.valueChanged.connect(lambda val: self.emit_change('wait_after', str(val)))
        coords_layout.addRow("Aguardar depois (ms):", self.wait_after_spin)
        
        self.activity_layout.addWidget(coords_group)
    
    def create_ui_form(self):
        """Criar formulário para atividades de UI"""
        
        ui_group = QGroupBox("🖥️ Interface de Usuário")
        ui_layout = QFormLayout(ui_group)
        
        # Seletor
        self.selector_edit = QLineEdit(self.current_activity.parameters.get('selector', ''))
        self.selector_edit.setPlaceholderText("Ex: #button, .class, name=campo")
        self.selector_edit.textChanged.connect(lambda text: self.emit_change('selector', text))
        ui_layout.addRow("Seletor:", self.selector_edit)
        
        # Se for UI Type, adicionar campo de texto
        if self.current_activity.type.value == 'ui_type':
            self.text_edit = QLineEdit(self.current_activity.parameters.get('text', ''))
            self.text_edit.setPlaceholderText("Texto para digitar")
            self.text_edit.textChanged.connect(lambda text: self.emit_change('text', text))
            ui_layout.addRow("Texto:", self.text_edit)
        
        self.activity_layout.addWidget(ui_group)
    
    def create_web_form(self):
        """Criar formulário para atividades web"""
        
        web_group = QGroupBox("🌐 Web")
        web_layout = QFormLayout(web_group)
        
        # URL para navegação
        if self.current_activity.type.value == 'web_navigate':
            self.url_edit = QLineEdit(self.current_activity.parameters.get('url', ''))
            self.url_edit.setPlaceholderText("https://example.com")
            self.url_edit.textChanged.connect(lambda text: self.emit_change('url', text))
            web_layout.addRow("URL:", self.url_edit)
        
        self.activity_layout.addWidget(web_group)
    
    def create_file_form(self):
        """Criar formulário para atividades de arquivo"""
        
        file_group = QGroupBox("📁 Arquivo")
        file_layout = QFormLayout(file_group)
        
        # Path do arquivo
        file_widget = QWidget()
        file_widget_layout = QHBoxLayout(file_widget)
        file_widget_layout.setContentsMargins(0, 0, 0, 0)
        
        self.file_path_edit = QLineEdit(self.current_activity.parameters.get('file_path', ''))
        self.file_path_edit.textChanged.connect(lambda text: self.emit_change('file_path', text))
        file_widget_layout.addWidget(self.file_path_edit)
        
        browse_btn = QPushButton("📁")
        browse_btn.setFixedSize(30, 24)
        browse_btn.clicked.connect(self.browse_file)
        file_widget_layout.addWidget(browse_btn)
        
        file_layout.addRow("Caminho:", file_widget)
        
        # Conteúdo para write_file
        if self.current_activity.type.value == 'write_file':
            self.content_edit = QTextEdit()
            self.content_edit.setMaximumHeight(100)
            self.content_edit.setPlainText(self.current_activity.parameters.get('content', ''))
            self.content_edit.textChanged.connect(lambda: self.emit_change('content', self.content_edit.toPlainText()))
            file_layout.addRow("Conteúdo:", self.content_edit)
        
        self.activity_layout.addWidget(file_group)
    
    def create_generic_form(self):
        """Criar formulário genérico"""
        
        if not self.current_activity.parameters:
            return
        
        params_group = QGroupBox("🔧 Parâmetros")
        params_layout = QFormLayout(params_group)
        
        for param_name, param_value in self.current_activity.parameters.items():
            param_edit = QLineEdit(str(param_value))
            param_edit.textChanged.connect(
                lambda text, name=param_name: self.emit_change(name, text)
            )
            params_layout.addRow(f"{param_name}:", param_edit)
        
        self.activity_layout.addWidget(params_group)
    
    def on_coordinates_changed(self, x: int, y: int):
        """Tratar mudança de coordenadas"""
        
        self.emit_change('x_coordinate', str(x))
        self.emit_change('y_coordinate', str(y))
    
    def browse_file(self):
        """Navegar para selecionar arquivo"""
        
        filename, _ = QFileDialog.getOpenFileName(
            self, "Selecionar Arquivo", "", "All Files (*)"
        )
        
        if filename:
            self.file_path_edit.setText(filename)
    
    def emit_change(self, property_name: str, value):
        """Emitir mudança de propriedade"""
        
        if not self._updating and self.current_activity:
            self.property_changed.emit(property_name, value)
    
    def update_workflow_stats(self):
        """Atualizar estatísticas do workflow"""
        
        if not self.current_workflow:
            return
        
        activity_count = len(self.current_workflow.activities)
        self.activity_count_label.setText(str(activity_count))
        
        # Contar conexões se disponível
        connection_count = 0
        if hasattr(self.current_workflow, 'connections'):
            connection_count = len(self.current_workflow.connections)
        
        self.connection_count_label.setText(str(connection_count))
        
        # Status de validação
        if hasattr(self.current_workflow, 'validate_workflow'):
            errors = self.current_workflow.validate_workflow()
            if errors:
                self.validation_label.setText(f"❌ {len(errors)} erro(s)")
                self.validation_label.setStyleSheet("color: #dc3545;")
            else:
                self.validation_label.setText("✅ Válido")
                self.validation_label.setStyleSheet("color: #28a745;")
        else:
            self.validation_label.setText("⚠️ Não validado")
            self.validation_label.setStyleSheet("color: #ffc107;")
    
    def validate_workflow(self):
        """Validar workflow"""
        
        if not self.current_workflow:
            return
        
        if hasattr(self.current_workflow, 'validate_workflow'):
            errors = self.current_workflow.validate_workflow()
            
            if errors:
                error_text = "\n".join([f"• {error}" for error in errors[:10]])
                QMessageBox.warning(
                    self, "Validação do Workflow",
                    f"❌ Encontrados {len(errors)} erro(s):\n\n{error_text}"
                )
            else:
                QMessageBox.information(
                    self, "Validação do Workflow",
                    "✅ Workflow válido!\n\nTodas as verificações passaram."
                )
        else:
            QMessageBox.information(
                self, "Validação",
                "Validação básica: Workflow parece estar configurado corretamente."
            )
        
        # Atualizar stats
        self.update_workflow_stats()
    
    def clear(self):
        """Limpar painel"""
        
        self._updating = True
        
        try:
            self.current_activity = None
            self.clear_activity_content()
            self.empty_label.show()
        
        finally:
            self._updating = False
    
    def get_current_activity(self):
        """Obter atividade atual"""
        return self.current_activity