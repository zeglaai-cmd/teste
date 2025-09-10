"""
Property Panel - CORRIGIDO para evitar loops infinitos
Arquivo: src/ui/components/property_panel.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import logging
from typing import Dict, Any, Optional, List

from src.core.models import Activity, get_activity_info, ActivityType

class PropertyEditor(QWidget):
    """Editor base para propriedades"""
    
    value_changed = Signal(object)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger("property_editor")
        self._updating = False  # Flag para evitar loops
    
    def set_value(self, value: Any):
        """Definir valor (implementar nas subclasses)"""
        pass
    
    def get_value(self) -> Any:
        """Obter valor (implementar nas subclasses)"""
        return None
    
    def _emit_value_changed(self, value):
        """Emitir sinal apenas se não estiver atualizando"""
        if not self._updating:
            self.value_changed.emit(value)

class TextEditor(PropertyEditor):
    """Editor de texto simples"""
    
    def __init__(self, multiline: bool = False, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        if multiline:
            self.editor = QTextEdit()
            self.editor.setMaximumHeight(80)
            self.editor.textChanged.connect(self._on_text_changed)
        else:
            self.editor = QLineEdit()
            self.editor.textChanged.connect(self._on_text_changed)
        
        layout.addWidget(self.editor)
    
    def _on_text_changed(self):
        """Tratar mudança de texto"""
        self._emit_value_changed(self.get_value())
    
    def set_value(self, value: Any):
        self._updating = True
        try:
            if isinstance(self.editor, QTextEdit):
                self.editor.setPlainText(str(value))
            else:
                self.editor.setText(str(value))
        finally:
            self._updating = False
    
    def get_value(self) -> str:
        if isinstance(self.editor, QTextEdit):
            return self.editor.toPlainText()
        else:
            return self.editor.text()

class NumberEditor(PropertyEditor):
    """Editor numérico"""
    
    def __init__(self, minimum: int = 0, maximum: int = 999999, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.editor = QSpinBox()
        self.editor.setRange(minimum, maximum)
        self.editor.valueChanged.connect(self._on_value_changed)
        
        layout.addWidget(self.editor)
    
    def _on_value_changed(self, value):
        """Tratar mudança de valor"""
        self._emit_value_changed(value)
    
    def set_value(self, value: Any):
        self._updating = True
        try:
            self.editor.setValue(int(value) if str(value).isdigit() else 0)
        finally:
            self._updating = False
    
    def get_value(self) -> int:
        return self.editor.value()

class BooleanEditor(PropertyEditor):
    """Editor booleano"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.editor = QCheckBox()
        self.editor.toggled.connect(self._on_toggled)
        
        layout.addWidget(self.editor)
    
    def _on_toggled(self, checked):
        """Tratar mudança de estado"""
        self._emit_value_changed(checked)
    
    def set_value(self, value: Any):
        self._updating = True
        try:
            self.editor.setChecked(bool(value))
        finally:
            self._updating = False
    
    def get_value(self) -> bool:
        return self.editor.isChecked()

class ChoiceEditor(PropertyEditor):
    """Editor de escolha (ComboBox)"""
    
    def __init__(self, choices: List[str], parent=None):
        super().__init__(parent)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.editor = QComboBox()
        self.editor.addItems(choices)
        self.editor.currentTextChanged.connect(self._on_text_changed)
        
        layout.addWidget(self.editor)
    
    def _on_text_changed(self, text):
        """Tratar mudança de texto"""
        self._emit_value_changed(text)
    
    def set_value(self, value: Any):
        self._updating = True
        try:
            self.editor.setCurrentText(str(value))
        finally:
            self._updating = False
    
    def get_value(self) -> str:
        return self.editor.currentText()

class FilePathEditor(PropertyEditor):
    """Editor de caminho de arquivo"""
    
    def __init__(self, file_filter: str = "All Files (*)", parent=None):
        super().__init__(parent)
        
        self.file_filter = file_filter
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.editor = QLineEdit()
        self.editor.textChanged.connect(self._on_text_changed)
        
        self.browse_btn = QPushButton("📁")
        self.browse_btn.setFixedSize(30, 24)
        self.browse_btn.clicked.connect(self.browse_file)
        
        layout.addWidget(self.editor)
        layout.addWidget(self.browse_btn)
    
    def _on_text_changed(self, text):
        """Tratar mudança de texto"""
        self._emit_value_changed(text)
    
    def browse_file(self):
        """Navegar para selecionar arquivo"""
        
        filename, _ = QFileDialog.getOpenFileName(
            self, "Selecionar Arquivo", 
            self.editor.text() or "", 
            self.file_filter
        )
        
        if filename:
            self.set_value(filename)
    
    def set_value(self, value: Any):
        self._updating = True
        try:
            self.editor.setText(str(value))
        finally:
            self._updating = False
    
    def get_value(self) -> str:
        return self.editor.text()

class PropertyGroup(QGroupBox):
    """Grupo de propriedades"""
    
    def __init__(self, title: str, parent=None):
        super().__init__(title, parent)
        
        self.form_layout = QFormLayout(self)
        self.form_layout.setSpacing(8)
        self.property_editors: Dict[str, PropertyEditor] = {}
    
    def add_property(self, name: str, label: str, editor: PropertyEditor, 
                    is_required: bool = False) -> PropertyEditor:
        """Adicionar propriedade ao grupo"""
        
        # Marcar campos obrigatórios
        if is_required:
            label += " *"
            editor.setStyleSheet("""
                QLineEdit, QTextEdit, QSpinBox, QComboBox {
                    border: 2px solid #f0ad4e;
                    border-radius: 4px;
                }
            """)
        
        self.form_layout.addRow(label, editor)
        self.property_editors[name] = editor
        
        return editor
    
    def get_editor(self, name: str) -> Optional[PropertyEditor]:
        """Obter editor por nome"""
        return self.property_editors.get(name)
    
    def clear_properties(self):
        """Limpar todas as propriedades"""
        
        # Remover todos os widgets do layout
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.property_editors.clear()

class PropertyPanel(QScrollArea):
    """Painel de propriedades das atividades - CORRIGIDO"""
    
    # Sinal emitido quando propriedade é alterada
    property_changed = Signal(str, object)  # property_name, value
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("property_panel")
        self.logger.info("⚙️ PropertyPanel inicializando...")
        
        # Estado
        self.current_activity: Optional[Activity] = None
        self.property_groups: Dict[str, PropertyGroup] = {}
        self._loading = False  # CRÍTICO: Flag para evitar loops
        
        self.setup_ui()
        
        self.logger.info("✅ PropertyPanel inicializado")
    
    def setup_ui(self):
        """Configurar interface"""
        
        # Configurações da scroll area
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setMinimumWidth(280)
        self.setMaximumWidth(400)
        
        # Widget principal
        self.main_widget = QWidget()
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        self.main_layout.setSpacing(12)
        
        # Cabeçalho
        self.setup_header()
        
        # Mensagem inicial
        self.empty_label = QLabel("Selecione uma atividade\npara ver suas propriedades")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.empty_label.setStyleSheet("""
            QLabel {
                color: #7a7a7a;
                font-style: italic;
                font-size: 11pt;
                padding: 30px 20px;
                border: 2px dashed #4c4c4c;
                border-radius: 8px;
                background-color: rgba(60, 60, 60, 0.3);
            }
        """)
        self.main_layout.addWidget(self.empty_label)
        
        # Espaçador
        self.main_layout.addStretch()
        
        self.setWidget(self.main_widget)
    
    def setup_header(self):
        """Configurar cabeçalho do painel"""
        
        header_frame = QFrame()
        header_frame.setFrameStyle(QFrame.StyledPanel)
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #4a90e2;
                border-radius: 6px;
                margin-bottom: 8px;
            }
        """)
        
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(12, 8, 12, 8)
        
        # Título
        title_label = QLabel("⚙️ Propriedades")
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-weight: bold;
                font-size: 14pt;
                background: transparent;
                border: none;
            }
        """)
        header_layout.addWidget(title_label)
        
        # Info da atividade atual
        self.activity_info_label = QLabel("")
        self.activity_info_label.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.8);
                font-size: 10pt;
                background: transparent;
                border: none;
            }
        """)
        self.activity_info_label.setWordWrap(True)
        header_layout.addWidget(self.activity_info_label)
        
        self.main_layout.addWidget(header_frame)
    
    def load_activity(self, activity: Activity):
        """Carregar propriedades da atividade - CORRIGIDO PARA EVITAR LOOPS"""
        
        if not activity or self._loading:
            return
        
        # CRÍTICO: Evitar loops infinitos
        if self.current_activity and self.current_activity.id == activity.id:
            return  # Já carregada, não recarregar
        
        self._loading = True
        
        try:
            self.logger.debug(f"📋 Carregando propriedades: {activity.name}")
            
            self.current_activity = activity
            
            # Atualizar info da atividade
            activity_info = get_activity_info(activity.type)
            self.activity_info_label.setText(
                f"{activity_info.get('icon', '⚙️')} {activity_info.get('name', activity.type.value)}\n"
                f"Categoria: {activity_info.get('category', 'Other')}"
            )
            
            # Limpar conteúdo atual
            self.clear_properties()
            
            # Esconder mensagem vazia
            self.empty_label.hide()
            
            # Adicionar grupos de propriedades
            self.add_basic_properties_group()
            self.add_execution_properties_group()
            self.add_activity_parameters_group()
            
            # Espaçador
            self.main_layout.addStretch()
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar propriedades: {e}")
        
        finally:
            self._loading = False
    
    def clear_properties(self):
        """Limpar propriedades atuais"""
        
        # Remover grupos de propriedades
        for group in self.property_groups.values():
            group.setParent(None)
            group.deleteLater()
        
        self.property_groups.clear()
    
    def clear(self):
        """Limpar painel completamente"""
        
        self._loading = True
        
        try:
            self.current_activity = None
            self.clear_properties()
            self.activity_info_label.setText("")
            self.empty_label.show()
            
            self.logger.debug("🧹 PropertyPanel limpo")
        
        finally:
            self._loading = False
    
    def add_basic_properties_group(self):
        """Adicionar grupo de propriedades básicas"""
        
        if not self.current_activity:
            return
        
        group = PropertyGroup("📝 Propriedades Básicas")
        
        # Nome
        name_editor = TextEditor()
        name_editor.set_value(self.current_activity.name)
        name_editor.value_changed.connect(lambda value: self._emit_property_changed('name', value))
        group.add_property('name', 'Nome:', name_editor, is_required=True)
        
        # Tipo (somente leitura)
        type_label = QLabel(self.current_activity.type.value)
        type_label.setStyleSheet("""
            QLabel {
                color: #4a90e2;
                font-weight: bold;
                padding: 6px;
                background-color: rgba(74, 144, 226, 0.1);
                border: 1px solid rgba(74, 144, 226, 0.3);
                border-radius: 4px;
            }
        """)
        group.form_layout.addRow("Tipo:", type_label)
        
        # Descrição
        desc_editor = TextEditor(multiline=True)
        desc_editor.set_value(self.current_activity.description)
        desc_editor.value_changed.connect(lambda value: self._emit_property_changed('description', value))
        group.add_property('description', 'Descrição:', desc_editor)
        
        # Status (somente leitura)
        status_label = QLabel(self.current_activity.status.value.title())
        status_colors = {
            'pending': '#6c757d',
            'running': '#f0ad4e',
            'completed': '#5cb85c',
            'failed': '#d9534f',
            'skipped': '#17a2b8'
        }
        status_color = status_colors.get(self.current_activity.status.value, '#6c757d')
        status_label.setStyleSheet(f"""
            QLabel {{
                color: white;
                font-weight: bold;
                padding: 4px 8px;
                background-color: {status_color};
                border-radius: 4px;
            }}
        """)
        group.form_layout.addRow("Status:", status_label)
        
        # Adicionar ao layout
        self.main_layout.addWidget(group)
        self.property_groups['basic'] = group
    
    def add_execution_properties_group(self):
        """Adicionar grupo de propriedades de execução"""
        
        if not self.current_activity:
            return
        
        group = PropertyGroup("⚙️ Configurações de Execução")
        
        # Timeout
        timeout_editor = NumberEditor(minimum=1, maximum=3600)
        timeout_editor.set_value(self.current_activity.timeout)
        timeout_editor.value_changed.connect(lambda value: self._emit_property_changed('timeout', value))
        group.add_property('timeout', 'Timeout (seg):', timeout_editor)
        
        # Retry Count
        retry_editor = NumberEditor(minimum=0, maximum=10)
        retry_editor.set_value(self.current_activity.retry_count)
        retry_editor.value_changed.connect(lambda value: self._emit_property_changed('retry_count', value))
        group.add_property('retry_count', 'Tentativas:', retry_editor)
        
        # Continue on Error
        continue_editor = BooleanEditor()
        continue_editor.set_value(self.current_activity.continue_on_error)
        continue_editor.value_changed.connect(lambda value: self._emit_property_changed('continue_on_error', value))
        group.add_property('continue_on_error', 'Continuar se erro:', continue_editor)
        
        # Adicionar ao layout
        self.main_layout.addWidget(group)
        self.property_groups['execution'] = group
    
    def add_activity_parameters_group(self):
        """Adicionar grupo de parâmetros da atividade"""
        
        if not self.current_activity:
            return
        
        activity_info = get_activity_info(self.current_activity.type)
        required_params = activity_info.get('required_params', [])
        
        group = PropertyGroup(f"🔧 Parâmetros - {activity_info.get('name', 'Atividade')}")
        
        # Adicionar parâmetros obrigatórios primeiro
        for param in required_params:
            self.add_parameter_editor(group, param, True)
        
        # Adicionar outros parâmetros existentes
        for param_name in self.current_activity.parameters:
            if param_name not in required_params:
                self.add_parameter_editor(group, param_name, False)
        
        # Botão para adicionar parâmetro customizado
        add_btn = QPushButton("➕ Adicionar Parâmetro")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 6px 12px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        add_btn.clicked.connect(self.add_custom_parameter)
        group.form_layout.addRow("", add_btn)
        
        # Adicionar ao layout
        self.main_layout.addWidget(group)
        self.property_groups['parameters'] = group
    
    def add_parameter_editor(self, group: PropertyGroup, param_name: str, is_required: bool):
        """Adicionar editor para um parâmetro específico"""
        
        param_value = self.current_activity.parameters.get(param_name, "")
        
        # Criar editor
        editor = self.create_parameter_editor(param_name, param_value)
        
        if editor:
            editor.value_changed.connect(
                lambda value, name=param_name: self._emit_property_changed(name, value)
            )
            
            group.add_property(param_name, f"{param_name}:", editor, is_required=is_required)
    
    def create_parameter_editor(self, param_name: str, param_value: Any) -> Optional[PropertyEditor]:
        """Criar editor apropriado para o parâmetro"""
        
        param_name_lower = param_name.lower()
        
        # Editores específicos por tipo de parâmetro
        if param_name_lower in ['timeout', 'seconds', 'retry_count', 'max_iterations', 'delay', 'port']:
            editor = NumberEditor()
            
        elif param_name_lower in ['continue_on_error', 'headless', 'wait_for_element', 'enabled', 'required']:
            editor = BooleanEditor()
            
        elif param_name_lower in ['method']:
            editor = ChoiceEditor(['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'HEAD', 'OPTIONS'])
            
        elif param_name_lower in ['loop_type']:
            editor = ChoiceEditor(['for', 'while', 'foreach'])
            
        elif param_name_lower in ['file_path', 'input_file', 'output_file', 'path']:
            editor = FilePathEditor()
            
        elif param_name_lower in ['message', 'content', 'description', 'query', 'script', 'code']:
            # Texto longo se o valor atual for longo
            if len(str(param_value)) > 50:
                editor = TextEditor(multiline=True)
            else:
                editor = TextEditor()
                
        else:
            # Texto simples como padrão
            editor = TextEditor()
        
        # Definir valor inicial
        if editor:
            editor.set_value(param_value)
        
        return editor
    
    def _emit_property_changed(self, property_name: str, value: Any):
        """Emitir sinal de mudança de propriedade - apenas se não estiver carregando"""
        
        if not self._loading:
            self.property_changed.emit(property_name, value)
    
    def add_custom_parameter(self):
        """Adicionar parâmetro customizado"""
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Adicionar Parâmetro")
        dialog.setModal(True)
        dialog.resize(300, 150)
        
        layout = QFormLayout(dialog)
        
        # Nome do parâmetro
        name_edit = QLineEdit()
        name_edit.setPlaceholderText("Ex: meu_parametro")
        layout.addRow("Nome:", name_edit)
        
        # Valor do parâmetro
        value_edit = QLineEdit()
        value_edit.setPlaceholderText("Valor inicial")
        layout.addRow("Valor:", value_edit)
        
        # Botões
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        
        if dialog.exec() == QDialog.Accepted:
            param_name = name_edit.text().strip()
            param_value = value_edit.text()
            
            if param_name and self.current_activity:
                # Verificar se já existe
                if param_name in self.current_activity.parameters:
                    QMessageBox.warning(self, "Aviso", f"Parâmetro '{param_name}' já existe!")
                    return
                
                # Adicionar parâmetro
                self.current_activity.parameters[param_name] = param_value
                
                # Emitir sinal
                self._emit_property_changed(param_name, param_value)
                
                # Recarregar propriedades para mostrar o novo parâmetro
                temp_activity = self.current_activity
                self.current_activity = None  # Forçar recarga
                self.load_activity(temp_activity)
                
                self.logger.info(f"➕ Parâmetro adicionado: {param_name} = {param_value}")
    
    def get_current_activity(self) -> Optional[Activity]:
        """Obter atividade atual"""
        return self.current_activity