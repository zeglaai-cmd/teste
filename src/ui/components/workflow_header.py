"""
Workflow Header - CORRIGIDO sem dependências indefinidas
Arquivo: src/ui/components/workflow_header_fixed.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from typing import Optional, Dict, Any
import logging
from datetime import datetime, timedelta

class WorkflowHeader(QWidget):
    """Cabeçalho do workflow com informações e controles"""
    
    # Sinais
    workflow_changed = Signal()
    schedule_changed = Signal(dict)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("workflow_header")
        self.current_workflow = None
        self.schedule_config = {}
        
        self.setup_ui()
        self.logger.info("✅ WorkflowHeader inicializado")
    
    def setup_ui(self):
        """Configurar interface do cabeçalho"""
        
        self.setFixedHeight(80)
        
        # Layout principal
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 8, 12, 8)
        main_layout.setSpacing(16)
        
        # === SEÇÃO ESQUERDA - INFO DO WORKFLOW ===
        info_section = self.create_info_section()
        main_layout.addWidget(info_section)
        
        # === SEÇÃO CENTRAL - ESTATÍSTICAS ===
        stats_section = self.create_stats_section()
        main_layout.addWidget(stats_section)
        
        # === SEÇÃO DIREITA - CONTROLES ===
        controls_section = self.create_controls_section()
        main_layout.addWidget(controls_section)
        
        # Aplicar estilos
        self.apply_styles()
    
    def create_info_section(self):
        """Criar seção de informações do workflow"""
        
        info_widget = QWidget()
        layout = QVBoxLayout(info_widget)
        layout.setSpacing(4)
        
        # Nome do workflow (editável)
        self.name_edit = QLineEdit("Novo Workflow")
        self.name_edit.setStyleSheet("""
            QLineEdit {
                font-size: 18px;
                font-weight: bold;
                background: transparent;
                border: none;
                color: #333333;
            }
            QLineEdit:focus {
                border-bottom: 2px solid #4a90e2;
            }
        """)
        self.name_edit.textChanged.connect(self.on_name_changed)
        layout.addWidget(self.name_edit)
        
        # Descrição do workflow
        self.description_label = QLabel("Clique para adicionar descrição...")
        self.description_label.setStyleSheet("""
            QLabel {
                color: #666666;
                font-size: 12px;
                font-style: italic;
            }
        """)
        self.description_label.mousePressEvent = self.edit_description
        layout.addWidget(self.description_label)
        
        return info_widget
    
    def create_stats_section(self):
        """Criar seção de estatísticas"""
        
        stats_widget = QFrame()
        stats_widget.setFrameStyle(QFrame.StyledPanel)
        stats_widget.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                padding: 8px;
            }
        """)
        
        layout = QHBoxLayout(stats_widget)
        layout.setSpacing(16)
        
        # Contador de atividades
        self.activities_stat = self.create_stat_item("📊", "Atividades", "0")
        layout.addWidget(self.activities_stat)
        
        # Separador
        separator1 = self.create_separator()
        layout.addWidget(separator1)
        
        # Status do workflow
        self.status_stat = self.create_stat_item("🔄", "Status", "Pronto")
        layout.addWidget(self.status_stat)
        
        # Separador
        separator2 = self.create_separator()
        layout.addWidget(separator2)
        
        # Última execução
        self.last_run_stat = self.create_stat_item("⏰", "Última Execução", "Nunca")
        layout.addWidget(self.last_run_stat)
        
        return stats_widget
    
    def create_stat_item(self, icon: str, label: str, value: str):
        """Criar item de estatística"""
        
        stat_widget = QWidget()
        layout = QVBoxLayout(stat_widget)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignCenter)
        
        # Ícone e valor
        value_layout = QHBoxLayout()
        value_layout.setSpacing(4)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 16px;")
        value_layout.addWidget(icon_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #333333;
            }
        """)
        value_layout.addWidget(value_label)
        
        value_layout.addStretch()
        layout.addLayout(value_layout)
        
        # Label
        label_widget = QLabel(label)
        label_widget.setStyleSheet("""
            QLabel {
                font-size: 11px;
                color: #666666;
            }
        """)
        layout.addWidget(label_widget)
        
        # Armazenar referências para atualização
        if label == "Atividades":
            self.activities_value_label = value_label
        elif label == "Status":
            self.status_value_label = value_label
        elif label == "Última Execução":
            self.last_run_value_label = value_label
        
        return stat_widget
    
    def create_separator(self):
        """Criar separador vertical"""
        
        separator = QFrame()
        separator.setFrameShape(QFrame.VLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setStyleSheet("color: #dee2e6;")
        return separator
    
    def create_controls_section(self):
        """Criar seção de controles"""
        
        controls_widget = QWidget()
        layout = QHBoxLayout(controls_widget)
        layout.setSpacing(8)
        
        # Botão de agendamento
        self.schedule_btn = QPushButton("📅 Agendar")
        self.schedule_btn.setToolTip("Agendar execução do workflow")
        self.schedule_btn.clicked.connect(self.open_schedule_dialog)
        layout.addWidget(self.schedule_btn)
        
        # Botão de configurações
        self.settings_btn = QPushButton("⚙️ Config")
        self.settings_btn.setToolTip("Configurações do workflow")
        self.settings_btn.clicked.connect(self.open_workflow_settings)
        layout.addWidget(self.settings_btn)
        
        # Botão de execução rápida
        self.quick_run_btn = QPushButton("▶️ Executar")
        self.quick_run_btn.setToolTip("Executar workflow agora")
        self.quick_run_btn.clicked.connect(self.quick_run)
        self.quick_run_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                font-weight: bold;
                padding: 8px 16px;
                border-radius: 6px;
                border: none;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:pressed {
                background-color: #1e7e34;
            }
        """)
        layout.addWidget(self.quick_run_btn)
        
        return controls_widget
    
    def apply_styles(self):
        """Aplicar estilos gerais"""
        
        self.setStyleSheet("""
            WorkflowHeader {
                background-color: white;
                border: 1px solid #e9ecef;
                border-radius: 8px;
            }
            
            QPushButton {
                background-color: #6c757d;
                color: white;
                font-weight: 500;
                padding: 8px 12px;
                border-radius: 6px;
                border: none;
                min-width: 80px;
            }
            
            QPushButton:hover {
                background-color: #5a6268;
            }
            
            QPushButton:pressed {
                background-color: #495057;
            }
        """)
    
    def load_workflow(self, workflow):
        """Carregar informações do workflow"""
        
        if not workflow:
            return
        
        self.current_workflow = workflow
        
        try:
            # Atualizar nome
            self.name_edit.setText(workflow.name)
            
            # Atualizar descrição
            description = getattr(workflow, 'description', '') or "Clique para adicionar descrição..."
            self.description_label.setText(description)
            
            # Atualizar estatísticas
            self.update_activity_count(len(workflow.activities) if workflow.activities else 0)
            
            # Atualizar status
            if hasattr(workflow, 'status'):
                self.update_status(workflow.status)
            else:
                self.update_status("Pronto")
            
            # Atualizar última execução
            if hasattr(workflow, 'last_execution'):
                self.update_last_run(workflow.last_execution)
            
            self.logger.debug(f"✅ Workflow carregado no header: {workflow.name}")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar workflow no header: {e}")
    
    def update_activity_count(self, count: int):
        """Atualizar contador de atividades"""
        
        if hasattr(self, 'activities_value_label'):
            self.activities_value_label.setText(str(count))
    
    def update_status(self, status: str):
        """Atualizar status do workflow"""
        
        if hasattr(self, 'status_value_label'):
            self.status_value_label.setText(status)
            
            # Aplicar cor baseada no status
            colors = {
                'Pronto': '#28a745',
                'Executando': '#ffc107',
                'Concluído': '#28a745',
                'Erro': '#dc3545',
                'Pausado': '#6c757d'
            }
            
            color = colors.get(status, '#333333')
            self.status_value_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 16px;
                    font-weight: bold;
                    color: {color};
                }}
            """)
    
    def update_last_run(self, timestamp):
        """Atualizar última execução"""
        
        if hasattr(self, 'last_run_value_label'):
            if timestamp:
                if isinstance(timestamp, str):
                    self.last_run_value_label.setText(timestamp)
                else:
                    formatted = timestamp.strftime("%d/%m %H:%M")
                    self.last_run_value_label.setText(formatted)
            else:
                self.last_run_value_label.setText("Nunca")
    
    def on_name_changed(self, text: str):
        """Tratar mudança do nome"""
        
        if self.current_workflow:
            self.current_workflow.name = text
            self.workflow_changed.emit()
    
    def edit_description(self, event):
        """Editar descrição do workflow"""
        
        current_desc = self.description_label.text()
        if current_desc == "Clique para adicionar descrição...":
            current_desc = ""
        
        text, ok = QInputDialog.getMultiLineText(
            self, "Descrição do Workflow",
            "Digite a descrição do workflow:",
            current_desc
        )
        
        if ok:
            if text.strip():
                self.description_label.setText(text.strip())
                if self.current_workflow:
                    self.current_workflow.description = text.strip()
            else:
                self.description_label.setText("Clique para adicionar descrição...")
                if self.current_workflow:
                    self.current_workflow.description = ""
            
            self.workflow_changed.emit()
    
    def open_schedule_dialog(self):
        """Abrir diálogo de agendamento"""
        
        try:
            dialog = ScheduleDialog(self.schedule_config, self)
            if dialog.exec() == QDialog.Accepted:
                self.schedule_config = dialog.get_schedule_config()
                self.schedule_changed.emit(self.schedule_config)
                
                # Atualizar botão de agendamento
                if self.schedule_config.get('enabled', False):
                    self.schedule_btn.setText("📅 Agendado")
                    self.schedule_btn.setStyleSheet("""
                        QPushButton {
                            background-color: #17a2b8;
                            color: white;
                        }
                        QPushButton:hover {
                            background-color: #138496;
                        }
                    """)
                else:
                    self.schedule_btn.setText("📅 Agendar")
                    self.schedule_btn.setStyleSheet("")
        
        except Exception as e:
            self.logger.error(f"❌ Erro no diálogo de agendamento: {e}")
            # Fallback simples
            QMessageBox.information(
                self, "Agendamento",
                "📅 Funcionalidade de agendamento em desenvolvimento.\n\n"
                "Em breve você poderá agendar a execução dos workflows!"
            )
    
    def open_workflow_settings(self):
        """Abrir configurações do workflow"""
        
        QMessageBox.information(
            self, "Configurações",
            "⚙️ Configurações do workflow:\n\n"
            "• Timeout global: 30 segundos\n"
            "• Retry automático: Habilitado\n"
            "• Log detalhado: Ativo\n"
            "• Screenshots: Em caso de erro\n\n"
            "Configurações avançadas em desenvolvimento!"
        )
    
    def quick_run(self):
        """Execução rápida do workflow"""
        
        if not self.current_workflow:
            QMessageBox.warning(self, "Aviso", "Nenhum workflow carregado!")
            return
        
        if not self.current_workflow.activities:
            QMessageBox.warning(self, "Aviso", "Workflow não possui atividades!")
            return
        
        reply = QMessageBox.question(
            self, "Executar Workflow",
            f"Executar '{self.current_workflow.name}' agora?\n\n"
            f"Atividades: {len(self.current_workflow.activities)}\n"
            "Esta é uma execução de teste.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Simular execução
            self.update_status("Executando")
            
            # Timer para simular conclusão
            QTimer.singleShot(2000, lambda: [
                self.update_status("Concluído"),
                self.update_last_run(datetime.now()),
                QMessageBox.information(self, "Sucesso", "✅ Workflow executado com sucesso!\n\n(Simulação)")
            ])

class ScheduleDialog(QDialog):
    """Diálogo SIMPLES de agendamento sem dependências externas"""
    
    def __init__(self, schedule_config: Optional[Dict[str, Any]] = None, parent=None):
        super().__init__(parent)
        
        self.schedule_config = schedule_config or {}
        
        self.setWindowTitle("📅 Agendar Workflow")
        self.setModal(True)
        self.resize(400, 350)
        
        self.setup_ui()
        self.load_config()
    
    def setup_ui(self):
        """Configurar interface do diálogo"""
        
        layout = QVBoxLayout(self)
        
        # Título
        title = QLabel("📅 Agendamento do Workflow")
        title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                padding: 10px;
                color: #333333;
            }
        """)
        layout.addWidget(title)
        
        # Habilitado
        self.enabled_check = QCheckBox("Habilitar agendamento")
        layout.addWidget(self.enabled_check)
        
        # Grupo de configurações
        config_group = QGroupBox("Configurações")
        config_layout = QFormLayout(config_group)
        
        # Tipo de agendamento
        self.schedule_type = QComboBox()
        self.schedule_type.addItems(["Uma vez", "Diário", "Semanal", "Mensal"])
        config_layout.addRow("Tipo:", self.schedule_type)
        
        # Data e hora
        self.datetime_edit = QDateTimeEdit()
        self.datetime_edit.setDateTime(datetime.now() + timedelta(hours=1))
        self.datetime_edit.setCalendarPopup(True)
        config_layout.addRow("Data/Hora:", self.datetime_edit)
        
        # Repetição (para tipos recorrentes)
        self.repeat_spin = QSpinBox()
        self.repeat_spin.setRange(1, 365)
        self.repeat_spin.setValue(1)
        config_layout.addRow("Repetir a cada:", self.repeat_spin)
        
        # Observações
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(80)
        self.notes_edit.setPlaceholderText("Observações sobre o agendamento...")
        config_layout.addRow("Observações:", self.notes_edit)
        
        layout.addWidget(config_group)
        
        # Botões
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        # Conectar sinal para habilitar/desabilitar
        self.enabled_check.toggled.connect(config_group.setEnabled)
        
        # Inicialmente desabilitado
        config_group.setEnabled(False)
    
    def load_config(self):
        """Carregar configuração existente"""
        
        if not self.schedule_config:
            return
        
        self.enabled_check.setChecked(self.schedule_config.get('enabled', False))
        
        schedule_type = self.schedule_config.get('type', 'Uma vez')
        index = self.schedule_type.findText(schedule_type)
        if index >= 0:
            self.schedule_type.setCurrentIndex(index)
        
        if 'datetime' in self.schedule_config:
            self.datetime_edit.setDateTime(self.schedule_config['datetime'])
        
        self.repeat_spin.setValue(self.schedule_config.get('repeat', 1))
        self.notes_edit.setText(self.schedule_config.get('notes', ''))
    
    def get_schedule_config(self) -> Dict[str, Any]:
        """Obter configuração do agendamento"""
        
        return {
            'enabled': self.enabled_check.isChecked(),
            'type': self.schedule_type.currentText(),
            'datetime': self.datetime_edit.dateTime().toPython(),
            'repeat': self.repeat_spin.value(),
            'notes': self.notes_edit.toPlainText().strip()
        }