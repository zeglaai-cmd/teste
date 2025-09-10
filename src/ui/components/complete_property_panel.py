"""
Complete Property Panel - CORRIGIDO sem dependências que não existem
Arquivo: src/ui/components/complete_property_panel_fixed.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime

from src.core.models import Activity, get_activity_info, ActivityType

class CompletePropertyPanel(QScrollArea):
    """Painel de propriedades COMPLETO e CORRIGIDO"""
    
    property_changed = Signal(str, object)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("complete_property_panel")
        self.current_activity: Optional[Activity] = None
        self._updating = False
        
        self.setup_ui()
        
        self.logger.info("✅ CompletePropertyPanel CORRIGIDO inicializado")
    
    def setup_ui(self):
        """Configurar interface com abas"""
        
        self.setWidgetResizable(True)
        self.setMinimumWidth(320)
        self.setMaximumWidth(450)
        
        # Widget principal
        main_widget = QWidget()
        self.main_layout = QVBoxLayout(main_widget)
        self.main_layout.setSpacing(4)
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        
        # Cabeçalho com info da atividade
        self.header_widget = self.create_header()
        self.main_layout.addWidget(self.header_widget)
        
        # Abas para organizar propriedades
        self.tab_widget = QTabWidget()
        self.main_layout.addWidget(self.tab_widget)
        
        # Aba 1: Propriedades Básicas
        self.basic_tab = QWidget()
        self.basic_layout = QVBoxLayout(self.basic_tab)
        self.tab_widget.addTab(self.basic_tab, "📝 Básicas")
        
        # Aba 2: Parâmetros Específicos
        self.params_tab = QWidget()
        self.params_layout = QVBoxLayout(self.params_tab)
        self.tab_widget.addTab(self.params_tab, "🔧 Parâmetros")
        
        # Aba 3: Configurações Avançadas
        self.advanced_tab = QWidget()
        self.advanced_layout = QVBoxLayout(self.advanced_tab)
        self.tab_widget.addTab(self.advanced_tab, "⚙️ Avançado")
        
        # Mensagem inicial
        self.empty_label = QLabel("Selecione uma atividade\npara ver suas propriedades")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("""
            QLabel {
                color: #7a7a7a;
                font-style: italic;
                padding: 30px;
                border: 2px dashed #4c4c4c;
                border-radius: 8px;
                background-color: rgba(60, 60, 60, 0.3);
            }
        """)
        self.main_layout.addWidget(self.empty_label)
        
        # Esconder abas inicialmente
        self.tab_widget.hide()
        
        self.setWidget(main_widget)
    
    def create_header(self):
        """Criar cabeçalho com informações da atividade"""
        
        header = QFrame()
        header.setFrameStyle(QFrame.StyledPanel)
        header.setStyleSheet("""
            QFrame {
                background-color: #4a90e2;
                border-radius: 6px;
                padding: 4px;
            }
        """)
        
        layout = QVBoxLayout(header)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)
        
        # Título
        self.header_title = QLabel("⚙️ Propriedades")
        self.header_title.setStyleSheet("""
            QLabel {
                color: white;
                font-weight: bold;
                font-size: 14px;
                background: transparent;
            }
        """)
        layout.addWidget(self.header_title)
        
        # Info da atividade
        self.activity_info = QLabel("")
        self.activity_info.setStyleSheet("""
            QLabel {
                color: rgba(255, 255, 255, 0.9);
                font-size: 11px;
                background: transparent;
            }
        """)
        self.activity_info.setWordWrap(True)
        layout.addWidget(self.activity_info)
        
        return header
    
    def load_activity(self, activity: Activity):
        """Carregar atividade - SUPORTE COMPLETO sem erros"""
        
        if self._updating or not activity:
            return
        
        if self.current_activity and self.current_activity.id == activity.id:
            return
        
        self._updating = True
        
        try:
            print(f"📋 Carregando propriedades COMPLETAS (CORRIGIDO): {activity.name}")
            
            self.current_activity = activity
            
            # Atualizar cabeçalho
            self.update_header()
            
            # Esconder mensagem vazia e mostrar abas
            self.empty_label.hide()
            self.tab_widget.show()
            
            # Limpar conteúdo anterior
            self.clear_tabs()
            
            # Carregar cada aba
            self.load_basic_properties()
            self.load_specific_parameters()
            self.load_advanced_settings()
            
            # Ir para primeira aba
            self.tab_widget.setCurrentIndex(0)
            
            print(f"✅ Propriedades carregadas com sucesso para {activity.name}")
            
        except Exception as e:
            print(f"❌ Erro ao carregar propriedades: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            self._updating = False
    
    def update_header(self):
        """Atualizar informações do cabeçalho"""
        
        if not self.current_activity:
            return
        
        # Obter informações da atividade
        activity_info = get_activity_info(self.current_activity.type)
        
        # Título com ícone
        icon = activity_info.get('icon', '⚙️')
        name = activity_info.get('name', self.current_activity.type.value)
        self.header_title.setText(f"{icon} {name}")
        
        # Informações detalhadas
        category = activity_info.get('category', 'Other')
        description = activity_info.get('description', 'Atividade do workflow')
        
        self.activity_info.setText(
            f"Categoria: {category}\n"
            f"{description}\n"
            f"ID: {self.current_activity.id[:8]}..."
        )
    
    def clear_tabs(self):
        """Limpar conteúdo das abas"""
        
        for layout in [self.basic_layout, self.params_layout, self.advanced_layout]:
            while layout.count():
                item = layout.takeAt(0)
                if item and item.widget():
                    item.widget().deleteLater()
    
    def load_basic_properties(self):
        """Carregar propriedades básicas - SEM atributos que não existem"""
        
        # Scroll area para propriedades básicas
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        basic_widget = QWidget()
        form_layout = QFormLayout(basic_widget)
        form_layout.setSpacing(8)
        
        # Nome da atividade
        self.name_edit = QLineEdit(self.current_activity.name)
        self.name_edit.textChanged.connect(lambda text: self.emit_change('name', text))
        form_layout.addRow("📝 Nome:", self.name_edit)
        
        # Tipo (readonly) com cor
        activity_info = get_activity_info(self.current_activity.type)
        type_label = QLabel(self.current_activity.type.value)
        type_color = activity_info.get('color', '#4a90e2')
        type_label.setStyleSheet(f"""
            QLabel {{
                color: white;
                font-weight: bold;
                padding: 6px 12px;
                background-color: {type_color};
                border-radius: 4px;
            }}
        """)
        form_layout.addRow("🏷️ Tipo:", type_label)
        
        # Status com cores
        status_colors = {
            'pending': '#6c757d',
            'running': '#f0ad4e',
            'completed': '#5cb85c',
            'failed': '#d9534f',
            'skipped': '#17a2b8'
        }
        status_label = QLabel(self.current_activity.status.value.title())
        status_color = status_colors.get(self.current_activity.status.value, '#6c757d')
        status_label.setStyleSheet(f"""
            QLabel {{
                color: white;
                font-weight: bold;
                padding: 6px 12px;
                background-color: {status_color};
                border-radius: 4px;
            }}
        """)
        form_layout.addRow("📊 Status:", status_label)
        
        # Descrição editável (CORRIGIDO - verificar se existe)
        description = getattr(self.current_activity, 'description', '') or ""
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        self.description_edit.setPlainText(description)
        self.description_edit.textChanged.connect(
            lambda: self.emit_change('description', self.description_edit.toPlainText())
        )
        form_layout.addRow("📄 Descrição:", self.description_edit)
        
        # Posição (CORRIGIDO - verificar se existe)
        position = getattr(self.current_activity, 'position', {})
        pos_x = position.get('x', 0) if position else 0
        pos_y = position.get('y', 0) if position else 0
        position_label = QLabel(f"X: {pos_x}, Y: {pos_y}")
        position_label.setStyleSheet("color: #7a7a7a; font-family: monospace;")
        form_layout.addRow("📍 Posição:", position_label)
        
        # ID da atividade
        id_label = QLabel(self.current_activity.id)
        id_label.setStyleSheet("color: #7a7a7a; font-family: monospace; font-size: 10px;")
        form_layout.addRow("🆔 ID:", id_label)
        
        # Quantidade de parâmetros
        param_count = len(self.current_activity.parameters) if self.current_activity.parameters else 0
        param_label = QLabel(str(param_count))
        param_label.setStyleSheet("color: #7a7a7a;")
        form_layout.addRow("🔧 Parâmetros:", param_label)
        
        scroll.setWidget(basic_widget)
        self.basic_layout.addWidget(scroll)
    
    def load_specific_parameters(self):
        """Carregar parâmetros específicos baseado no tipo de atividade"""
        
        if not self.current_activity.parameters:
            no_params_label = QLabel("Esta atividade não possui parâmetros específicos")
            no_params_label.setAlignment(Qt.AlignCenter)
            no_params_label.setStyleSheet("color: #7a7a7a; font-style: italic; padding: 20px;")
            self.params_layout.addWidget(no_params_label)
            return
        
        # Scroll area para parâmetros
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        params_widget = QWidget()
        params_main_layout = QVBoxLayout(params_widget)
        
        # Obter informações da atividade para categorizar parâmetros
        activity_info = get_activity_info(self.current_activity.type)
        required_params = activity_info.get('required_params', [])
        
        # Agrupar parâmetros por categoria
        param_groups = self.categorize_parameters()
        
        for group_name, params in param_groups.items():
            if not params:
                continue
                
            # Criar grupo
            group_box = QGroupBox(group_name)
            group_layout = QFormLayout(group_box)
            group_layout.setSpacing(6)
            
            for param_name in params:
                param_value = self.current_activity.parameters[param_name]
                
                # Criar editor baseado no tipo de parâmetro
                editor = self.create_parameter_editor(param_name, param_value)
                
                # Marcar obrigatórios
                label_text = param_name
                if param_name in required_params:
                    label_text += " *"
                    if hasattr(editor, 'setStyleSheet'):
                        editor.setStyleSheet("""
                            QLineEdit, QTextEdit, QSpinBox, QComboBox {
                                border: 2px solid #f0ad4e;
                                border-radius: 4px;
                            }
                        """)
                
                group_layout.addRow(f"{label_text}:", editor)
            
            params_main_layout.addWidget(group_box)
        
        # Botão para adicionar parâmetro customizado
        add_param_btn = QPushButton("➕ Adicionar Parâmetro Customizado")
        add_param_btn.clicked.connect(self.add_custom_parameter)
        add_param_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 8px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        params_main_layout.addWidget(add_param_btn)
        
        params_main_layout.addStretch()
        
        scroll.setWidget(params_widget)
        self.params_layout.addWidget(scroll)
    
    def categorize_parameters(self) -> Dict[str, List[str]]:
        """Categorizar parâmetros por tipo/funcionalidade"""
        
        categories = {
            "🖱️ Coordenadas e UI": [],
            "🌐 Web e Navegação": [],
            "📁 Arquivos e Dados": [],
            "⏱️ Tempo e Delays": [],
            "🤖 IA e Automação": [],
            "🔧 Configurações Gerais": []
        }
        
        for param_name in self.current_activity.parameters.keys():
            param_lower = param_name.lower()
            
            if any(coord in param_lower for coord in ['x_coordinate', 'y_coordinate', 'selector', 'button', 'click', 'type']):
                categories["🖱️ Coordenadas e UI"].append(param_name)
            elif any(web in param_lower for web in ['url', 'browser', 'web', 'http', 'html', 'css']):
                categories["🌐 Web e Navegação"].append(param_name)
            elif any(file in param_lower for file in ['file', 'path', 'directory', 'folder', 'csv', 'json', 'xml']):
                categories["📁 Arquivos e Dados"].append(param_name)
            elif any(time in param_lower for time in ['wait', 'delay', 'timeout', 'seconds', 'minutes']):
                categories["⏱️ Tempo e Delays"].append(param_name)
            elif any(ai in param_lower for ai in ['prompt', 'model', 'ai', 'chat', 'gpt', 'llm']):
                categories["🤖 IA e Automação"].append(param_name)
            else:
                categories["🔧 Configurações Gerais"].append(param_name)
        
        # Remover categorias vazias
        return {k: v for k, v in categories.items() if v}
    
    def create_parameter_editor(self, param_name: str, param_value: Any) -> QWidget:
        """Criar editor específico para cada tipo de parâmetro"""
        
        param_lower = param_name.lower()
        
        # Coordenadas X,Y
        if param_name.lower() in ['x_coordinate', 'y_coordinate']:
            return self.create_coordinate_editor(param_name, param_value)
        
        # Números (timeout, delays, etc.)
        elif any(num in param_lower for num in ['timeout', 'retry', 'wait', 'delay', 'seconds', 'minutes', 'port', 'count']):
            return self.create_number_editor(param_name, param_value, 0, 99999)
        
        # Booleanos
        elif any(bool_param in param_lower for bool_param in ['continue_on_error', 'enabled', 'headless', 'wait_for', 'required']):
            return self.create_boolean_editor(param_name, param_value)
        
        # Seleção de botão do mouse
        elif param_lower == 'button':
            return self.create_choice_editor(param_name, param_value, ['left', 'right', 'middle'])
        
        # Método HTTP
        elif param_lower in ['method', 'http_method']:
            return self.create_choice_editor(param_name, param_value, ['GET', 'POST', 'PUT', 'DELETE', 'PATCH'])
        
        # Arquivos
        elif any(file in param_lower for file in ['file_path', 'path', 'input_file', 'output_file']):
            return self.create_file_editor(param_name, param_value)
        
        # URLs
        elif any(url in param_lower for url in ['url', 'link', 'href']):
            return self.create_url_editor(param_name, param_value)
        
        # Texto longo (mensagens, conteúdo, scripts)
        elif any(long_text in param_lower for long_text in ['message', 'content', 'text', 'script', 'code', 'prompt', 'description']) or len(str(param_value)) > 50:
            return self.create_text_area_editor(param_name, param_value)
        
        # Senha
        elif any(pwd in param_lower for pwd in ['password', 'pwd', 'secret', 'key', 'token']):
            return self.create_password_editor(param_name, param_value)
        
        # Texto simples (padrão)
        else:
            return self.create_text_editor(param_name, param_value)
    
    def create_coordinate_editor(self, param_name: str, param_value: Any) -> QWidget:
        """Editor de coordenadas X,Y"""
        
        coord_widget = QWidget()
        layout = QHBoxLayout(coord_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Campo numérico
        spin = QSpinBox()
        spin.setRange(0, 9999)
        spin.setValue(int(param_value) if str(param_value).isdigit() else 0)
        spin.valueChanged.connect(lambda val: self.emit_change(param_name, str(val)))
        layout.addWidget(spin)
        
        # Botão de captura (só para X coordinate)
        if param_name.lower() == 'x_coordinate':
            capture_btn = QPushButton("📍")
            capture_btn.setFixedSize(30, 24)
            capture_btn.setToolTip("Capturar posição do mouse")
            capture_btn.clicked.connect(self.capture_mouse_position)
            layout.addWidget(capture_btn)
        
        return coord_widget
    
    def create_number_editor(self, param_name: str, param_value: Any, min_val: int = 0, max_val: int = 9999) -> QSpinBox:
        """Editor numérico"""
        
        spin = QSpinBox()
        spin.setRange(min_val, max_val)
        spin.setValue(int(param_value) if str(param_value).isdigit() else 0)
        spin.valueChanged.connect(lambda val: self.emit_change(param_name, str(val)))
        
        # Sufixos para diferentes tipos
        if any(time in param_name.lower() for time in ['seconds', 'timeout', 'delay']):
            spin.setSuffix(" seg")
        elif 'minutes' in param_name.lower():
            spin.setSuffix(" min")
        elif 'retry' in param_name.lower():
            spin.setSuffix(" tentativas")
        
        return spin
    
    def create_boolean_editor(self, param_name: str, param_value: Any) -> QCheckBox:
        """Editor booleano"""
        
        checkbox = QCheckBox()
        checkbox.setChecked(str(param_value).lower() in ['true', '1', 'yes', 'on'])
        checkbox.toggled.connect(lambda checked: self.emit_change(param_name, checked))
        return checkbox
    
    def create_choice_editor(self, param_name: str, param_value: Any, choices: List[str]) -> QComboBox:
        """Editor de escolha múltipla"""
        
        combo = QComboBox()
        combo.addItems(choices)
        combo.setCurrentText(str(param_value))
        combo.currentTextChanged.connect(lambda text: self.emit_change(param_name, text))
        return combo
    
    def create_file_editor(self, param_name: str, param_value: Any) -> QWidget:
        """Editor de arquivo com botão de navegação"""
        
        file_widget = QWidget()
        layout = QHBoxLayout(file_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        line_edit = QLineEdit(str(param_value))
        line_edit.textChanged.connect(lambda text: self.emit_change(param_name, text))
        layout.addWidget(line_edit)
        
        browse_btn = QPushButton("📁")
        browse_btn.setFixedSize(30, 24)
        browse_btn.clicked.connect(lambda: self.browse_file(line_edit))
        layout.addWidget(browse_btn)
        
        return file_widget
    
    def create_url_editor(self, param_name: str, param_value: Any) -> QLineEdit:
        """Editor de URL com placeholder"""
        
        line_edit = QLineEdit(str(param_value))
        line_edit.setPlaceholderText("https://example.com")
        line_edit.textChanged.connect(lambda text: self.emit_change(param_name, text))
        return line_edit
    
    def create_text_area_editor(self, param_name: str, param_value: Any) -> QTextEdit:
        """Editor de texto multi-linha"""
        
        text_edit = QTextEdit()
        text_edit.setMaximumHeight(100)
        text_edit.setPlainText(str(param_value))
        text_edit.textChanged.connect(
            lambda: self.emit_change(param_name, text_edit.toPlainText())
        )
        return text_edit
    
    def create_password_editor(self, param_name: str, param_value: Any) -> QWidget:
        """Editor de senha com opção de mostrar/ocultar"""
        
        pwd_widget = QWidget()
        layout = QHBoxLayout(pwd_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        line_edit = QLineEdit(str(param_value))
        line_edit.setEchoMode(QLineEdit.Password)
        line_edit.textChanged.connect(lambda text: self.emit_change(param_name, text))
        layout.addWidget(line_edit)
        
        show_btn = QPushButton("👁️")
        show_btn.setFixedSize(30, 24)
        show_btn.setCheckable(True)
        show_btn.toggled.connect(
            lambda checked: line_edit.setEchoMode(QLineEdit.Normal if checked else QLineEdit.Password)
        )
        layout.addWidget(show_btn)
        
        return pwd_widget
    
    def create_text_editor(self, param_name: str, param_value: Any) -> QLineEdit:
        """Editor de texto simples"""
        
        line_edit = QLineEdit(str(param_value))
        line_edit.textChanged.connect(lambda text: self.emit_change(param_name, text))
        return line_edit
    
    def load_advanced_settings(self):
        """Carregar configurações avançadas - CORRIGIDO sem atributos inexistentes"""
        
        # Scroll area para configurações avançadas
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        advanced_widget = QWidget()
        layout = QVBoxLayout(advanced_widget)
        
        # Grupo de Execução
        exec_group = QGroupBox("⚙️ Configurações de Execução")
        exec_layout = QFormLayout(exec_group)
        
        # Timeout (CORRIGIDO - verificar se existe)
        timeout_value = getattr(self.current_activity, 'timeout', 30)
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(1, 3600)
        self.timeout_spin.setValue(timeout_value)
        self.timeout_spin.setSuffix(" segundos")
        self.timeout_spin.valueChanged.connect(lambda val: self.emit_change('timeout', val))
        exec_layout.addRow("⏱️ Timeout:", self.timeout_spin)
        
        # Retry Count (CORRIGIDO - verificar se existe)
        retry_value = getattr(self.current_activity, 'retry_count', 0)
        self.retry_spin = QSpinBox()
        self.retry_spin.setRange(0, 10)
        self.retry_spin.setValue(retry_value)
        self.retry_spin.setSuffix(" tentativas")
        self.retry_spin.valueChanged.connect(lambda val: self.emit_change('retry_count', val))
        exec_layout.addRow("🔄 Tentativas:", self.retry_spin)
        
        # Continue on Error (CORRIGIDO - verificar se existe)
        continue_value = getattr(self.current_activity, 'continue_on_error', False)
        self.continue_check = QCheckBox("Continuar execução mesmo se esta atividade falhar")
        self.continue_check.setChecked(continue_value)
        self.continue_check.toggled.connect(lambda checked: self.emit_change('continue_on_error', checked))
        exec_layout.addRow("❗ Erro:", self.continue_check)
        
        layout.addWidget(exec_group)
        
        # Grupo de Debug
        debug_group = QGroupBox("🔍 Debug")
        debug_layout = QFormLayout(debug_group)
        
        # Log Level
        log_combo = QComboBox()
        log_combo.addItems(['DEBUG', 'INFO', 'WARNING', 'ERROR'])
        log_combo.setCurrentText('INFO')
        log_combo.currentTextChanged.connect(lambda text: self.emit_change('log_level', text))
        debug_layout.addRow("📝 Nível de Log:", log_combo)
        
        # Screenshot on Error
        screenshot_check = QCheckBox("Capturar screenshot em caso de erro")
        screenshot_check.setChecked(True)
        screenshot_check.toggled.connect(lambda checked: self.emit_change('screenshot_on_error', checked))
        debug_layout.addRow("📸 Screenshot:", screenshot_check)
        
        layout.addWidget(debug_group)
        
        layout.addStretch()
        
        scroll.setWidget(advanced_widget)
        self.advanced_layout.addWidget(scroll)
    
    def capture_mouse_position(self):
        """Capturar posição do mouse com countdown"""
        
        try:
            button = self.sender()
            original_text = button.text()
            
            # Countdown visual
            for i in range(3, 0, -1):
                button.setText(f"{i}")
                QApplication.processEvents()
                
                # Sleep usando QTimer para não bloquear UI
                loop = QEventLoop()
                QTimer.singleShot(1000, loop.quit)
                loop.exec()
            
            # Capturar posição
            cursor_pos = QCursor.pos()
            
            # Atualizar coordenadas da atividade
            if self.current_activity:
                self.current_activity.parameters['x_coordinate'] = str(cursor_pos.x())
                self.current_activity.parameters['y_coordinate'] = str(cursor_pos.y())
                
                # Emitir mudanças
                self.emit_change('x_coordinate', str(cursor_pos.x()))
                self.emit_change('y_coordinate', str(cursor_pos.y()))
                
                # Recarregar para atualizar campos
                temp_activity = self.current_activity
                self.current_activity = None
                self.load_activity(temp_activity)
                
                # Mostrar feedback
                QToolTip.showText(
                    cursor_pos,
                    f"📍 Capturado!\nX: {cursor_pos.x()}\nY: {cursor_pos.y()}",
                    None,
                    QRect(),
                    3000
                )
            
            # Restaurar botão
            button.setText(original_text)
            
        except Exception as e:
            print(f"❌ Erro ao capturar posição: {e}")
    
    def browse_file(self, line_edit: QLineEdit):
        """Navegar para selecionar arquivo"""
        
        filename, _ = QFileDialog.getOpenFileName(
            self, "Selecionar Arquivo", 
            line_edit.text() or "", 
            "Todos os Arquivos (*)"
        )
        
        if filename:
            line_edit.setText(filename)
    
    def add_custom_parameter(self):
        """Adicionar parâmetro customizado"""
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Adicionar Parâmetro")
        dialog.setModal(True)
        dialog.resize(350, 200)
        
        layout = QFormLayout(dialog)
        
        # Nome do parâmetro
        name_edit = QLineEdit()
        name_edit.setPlaceholderText("nome_do_parametro")
        layout.addRow("Nome:", name_edit)
        
        # Valor padrão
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
                if param_name in self.current_activity.parameters:
                    QMessageBox.warning(self, "Aviso", f"Parâmetro '{param_name}' já existe!")
                    return
                
                # Adicionar parâmetro
                self.current_activity.parameters[param_name] = param_value
                self.emit_change(param_name, param_value)
                
                # Recarregar para mostrar novo parâmetro
                temp_activity = self.current_activity
                self.current_activity = None
                self.load_activity(temp_activity)
                
                print(f"➕ Parâmetro adicionado: {param_name} = {param_value}")
    
    def emit_change(self, property_name: str, value):
        """Emitir mudança de propriedade"""
        
        if not self._updating and self.current_activity:
            try:
                self.property_changed.emit(property_name, value)
                print(f"🔧 {property_name} = {value}")
            except Exception as e:
                print(f"❌ Erro ao emitir mudança: {e}")
    
    def clear(self):
        """Limpar painel"""
        
        self._updating = True
        
        try:
            self.current_activity = None
            self.clear_tabs()
            self.tab_widget.hide()
            self.empty_label.show()
            
            # Resetar cabeçalho
            self.header_title.setText("⚙️ Propriedades")
            self.activity_info.setText("")
        
        finally:
            self._updating = False
    
    def load_workflow(self, workflow):
        """Carregar workflow (compatibilidade)"""
        pass
    
    def get_current_activity(self):
        """Obter atividade atual"""
        return self.current_activity