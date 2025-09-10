"""
Main Window - CORRIGIDA com Ultimate Designer
Arquivo: src/ui/main_window.py
"""

import logging
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

# Imports seguros dos modelos
try:
    from src.core.models import Workflow, JobExecution, JobStatus
    MODELS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"⚠️ Models não disponível: {e}")
    MODELS_AVAILABLE = False

# Import do Ultimate Designer com fallback
try:
    from src.ui.pages.ultimate_designer_page import UltimateDesignerPage
    DESIGNER_AVAILABLE = True
    DESIGNER_CLASS = UltimateDesignerPage
    print("✅ Ultimate Designer carregado")
except ImportError as e:
    print(f"⚠️ Ultimate Designer não disponível: {e}")
    try:
        from src.ui.pages.designer_page import DesignerPage
        DESIGNER_AVAILABLE = True
        DESIGNER_CLASS = DesignerPage
        print("✅ Designer básico carregado")
    except ImportError as e2:
        print(f"❌ Nenhum designer disponível: {e2}")
        DESIGNER_AVAILABLE = False
        DESIGNER_CLASS = None

class MainWindow(QMainWindow):
    """Janela principal do RPA Studio - COM ULTIMATE DESIGNER"""
    
    def __init__(self, settings=None, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("main_window")
        self.logger.info("🏠 MainWindow inicializando...")
        
        # Armazenar settings separadamente
        self.settings = settings
        
        # Estado da aplicação
        self.current_workflow = None
        
        # Inicializar interface
        self.setup_ui()
        self.setup_menu_bar()
        self.setup_status_bar()
        self.setup_toolbar()
        
        # Aplicar configurações
        if self.settings:
            self.apply_settings()
        
        self.logger.info("✅ MainWindow inicializado")
    
    def setup_ui(self):
        """Configurar interface principal"""
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Criar abas principais
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)
        self.tab_widget.setMovable(True)
        
        # Adicionar páginas
        self.add_pages()
        
        main_layout.addWidget(self.tab_widget)
        
        # Configurações da janela
        self.setWindowTitle("RPA Studio - Automação Robótica de Processos")
        self.setWindowIcon(QIcon())
        self.resize(1400, 900)
    
    def add_pages(self):
        """Adicionar páginas/abas à interface"""
        
        # === ABA 1: DESIGNER (ULTIMATE OU BÁSICO) ===
        if DESIGNER_AVAILABLE and DESIGNER_CLASS:
            try:
                # Criar designer usando a classe disponível
                self.designer_page = DESIGNER_CLASS(parent=self)
                
                # Determinar nome da aba
                if 'Ultimate' in str(DESIGNER_CLASS):
                    tab_name = "🎨 Ultimate Designer"
                else:
                    tab_name = "🎨 Designer"
                
                self.tab_widget.addTab(self.designer_page, tab_name)
                
                # Conectar sinais se disponível
                if hasattr(self.designer_page, 'workflow_changed'):
                    self.designer_page.workflow_changed.connect(self.on_workflow_changed)
                if hasattr(self.designer_page, 'activity_selected'):
                    self.designer_page.activity_selected.connect(self.on_activity_selected)
                
                self.logger.info(f"✅ {tab_name} adicionado")
                
            except Exception as e:
                self.logger.error(f"❌ Erro ao criar Designer: {e}")
                self.add_error_page("Designer", f"Erro ao carregar Designer: {str(e)}")
        else:
            self.add_placeholder_page("Designer", "🎨 Designer não disponível")
        
        # === ABA 2: EXECUÇÃO ===
        self.execution_page = self.create_execution_page()
        self.tab_widget.addTab(self.execution_page, "▶️ Execução")
        
        # === ABA 3: MONITORAMENTO ===
        self.monitoring_page = self.create_monitoring_page()
        self.tab_widget.addTab(self.monitoring_page, "📊 Monitoramento")
        
        # === ABA 4: CONFIGURAÇÕES ===
        self.settings_page = self.create_settings_page()
        self.tab_widget.addTab(self.settings_page, "⚙️ Configurações")
    
    def add_error_page(self, title: str, error_message: str):
        """Adicionar página de erro"""
        
        error_widget = QWidget()
        error_layout = QVBoxLayout(error_widget)
        
        # Ícone de erro
        error_icon = QLabel("❌")
        error_icon.setAlignment(Qt.AlignCenter)
        error_icon.setStyleSheet("font-size: 48px; color: #d9534f; margin: 20px;")
        
        # Mensagem
        error_label = QLabel(f"{title} Indisponível")
        error_label.setAlignment(Qt.AlignCenter)
        error_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #d9534f; margin: 10px;")
        
        # Detalhes
        details_label = QLabel(error_message)
        details_label.setAlignment(Qt.AlignCenter)
        details_label.setWordWrap(True)
        details_label.setStyleSheet("color: #7a7a7a; margin: 10px; padding: 20px;")
        
        # Botão de retry
        retry_btn = QPushButton("🔄 Tentar Novamente")
        retry_btn.clicked.connect(lambda: self.retry_load_page(title))
        retry_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a90e2;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #357abd;
            }
        """)
        
        error_layout.addStretch()
        error_layout.addWidget(error_icon)
        error_layout.addWidget(error_label)
        error_layout.addWidget(details_label)
        error_layout.addWidget(retry_btn, 0, Qt.AlignCenter)
        error_layout.addStretch()
        
        self.tab_widget.addTab(error_widget, f"❌ {title}")
    
    def add_placeholder_page(self, title: str, message: str):
        """Adicionar página placeholder"""
        
        placeholder_widget = QWidget()
        placeholder_layout = QVBoxLayout(placeholder_widget)
        
        # Ícone
        icon_label = QLabel("🚧")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 48px; margin: 20px;")
        
        # Mensagem
        message_label = QLabel(message)
        message_label.setAlignment(Qt.AlignCenter)
        message_label.setStyleSheet("font-size: 16px; color: #7a7a7a; margin: 10px;")
        
        placeholder_layout.addStretch()
        placeholder_layout.addWidget(icon_label)
        placeholder_layout.addWidget(message_label)
        placeholder_layout.addStretch()
        
        self.tab_widget.addTab(placeholder_widget, title)
    
    def retry_load_page(self, page_name: str):
        """Tentar recarregar página"""
        
        self.logger.info(f"🔄 Tentando recarregar página: {page_name}")
        
        if page_name == "Designer":
            # Remover aba atual
            for i in range(self.tab_widget.count()):
                if "Designer" in self.tab_widget.tabText(i):
                    self.tab_widget.removeTab(i)
                    break
            
            # Tentar recriar
            try:
                if DESIGNER_CLASS:
                    self.designer_page = DESIGNER_CLASS(parent=self)
                    
                    tab_name = "🎨 Ultimate Designer" if 'Ultimate' in str(DESIGNER_CLASS) else "🎨 Designer"
                    self.tab_widget.insertTab(0, self.designer_page, tab_name)
                    self.tab_widget.setCurrentIndex(0)
                    
                    # Conectar sinais
                    if hasattr(self.designer_page, 'workflow_changed'):
                        self.designer_page.workflow_changed.connect(self.on_workflow_changed)
                    if hasattr(self.designer_page, 'activity_selected'):
                        self.designer_page.activity_selected.connect(self.on_activity_selected)
                    
                    self.logger.info("✅ Designer recarregado com sucesso")
                    QMessageBox.information(self, "Sucesso", "Designer recarregado com sucesso!")
                else:
                    QMessageBox.critical(self, "Erro", "Nenhuma classe de Designer disponível!")
                
            except Exception as e:
                self.logger.error(f"❌ Falha ao recarregar Designer: {e}")
                QMessageBox.critical(self, "Erro", f"Falha ao recarregar Designer:\n{str(e)}")
    
    def create_execution_page(self):
        """Criar página de execução"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Cabeçalho
        header = QLabel("▶️ Execução de Workflows")
        header.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px; background-color: #4a90e2; color: white; border-radius: 6px;")
        layout.addWidget(header)
        
        # Lista de execuções
        execution_list = QListWidget()
        execution_list.addItem("📋 Nenhuma execução ativa")
        layout.addWidget(execution_list)
        
        # Botões de controle
        controls_layout = QHBoxLayout()
        
        start_btn = QPushButton("▶️ Iniciar")
        pause_btn = QPushButton("⏸️ Pausar")
        stop_btn = QPushButton("⏹️ Parar")
        
        for btn in [start_btn, pause_btn, stop_btn]:
            btn.setMinimumHeight(40)
            controls_layout.addWidget(btn)
        
        layout.addLayout(controls_layout)
        
        return widget
    
    def create_monitoring_page(self):
        """Criar página de monitoramento"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Cabeçalho
        header = QLabel("📊 Monitoramento de Performance")
        header.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px; background-color: #4a90e2; color: white; border-radius: 6px;")
        layout.addWidget(header)
        
        # Métricas
        metrics_layout = QHBoxLayout()
        
        metrics = [
            ("🎯 Workflows", "0", "#5cb85c"),
            ("▶️ Execuções", "0", "#f0ad4e"),
            ("✅ Sucessos", "0", "#5cb85c"),
            ("❌ Falhas", "0", "#d9534f")
        ]
        
        for title, value, color in metrics:
            metric_widget = QFrame()
            metric_widget.setFrameStyle(QFrame.StyledPanel)
            metric_layout = QVBoxLayout(metric_widget)
            
            title_label = QLabel(title)
            title_label.setAlignment(Qt.AlignCenter)
            title_label.setStyleSheet("font-weight: bold; color: #7a7a7a;")
            
            value_label = QLabel(value)
            value_label.setAlignment(Qt.AlignCenter)
            value_label.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {color};")
            
            metric_layout.addWidget(title_label)
            metric_layout.addWidget(value_label)
            
            metrics_layout.addWidget(metric_widget)
        
        layout.addLayout(metrics_layout)
        
        # Logs
        logs_label = QLabel("📋 Logs do Sistema")
        logs_label.setStyleSheet("font-weight: bold; margin-top: 20px;")
        layout.addWidget(logs_label)
        
        logs_text = QTextEdit()
        logs_text.setReadOnly(True)
        logs_text.append("Sistema iniciado com sucesso")
        if DESIGNER_AVAILABLE:
            logs_text.append("✅ Designer carregado com sucesso")
        layout.addWidget(logs_text)
        
        return widget
    
    def create_settings_page(self):
        """Criar página de configurações"""
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Cabeçalho
        header = QLabel("⚙️ Configurações do Sistema")
        header.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px; background-color: #4a90e2; color: white; border-radius: 6px;")
        layout.addWidget(header)
        
        # Scroll area para configurações
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        settings_widget = QWidget()
        settings_layout = QFormLayout(settings_widget)
        
        # Configurações básicas
        settings_layout.addRow("Tema:", QComboBox())
        settings_layout.addRow("Idioma:", QComboBox())
        settings_layout.addRow("Auto-salvar:", QCheckBox())
        settings_layout.addRow("Logs verbosos:", QCheckBox())
        
        # Status dos componentes
        status_group = QGroupBox("📊 Status dos Componentes")
        status_layout = QFormLayout(status_group)
        
        status_layout.addRow("Modelos:", QLabel("✅ Carregado" if MODELS_AVAILABLE else "❌ Indisponível"))
        
        if DESIGNER_AVAILABLE:
            designer_name = "Ultimate Designer" if 'Ultimate' in str(DESIGNER_CLASS) else "Designer Básico"
            status_layout.addRow("Designer:", QLabel(f"✅ {designer_name}"))
        else:
            status_layout.addRow("Designer:", QLabel("❌ Indisponível"))
        
        settings_layout.addRow(status_group)
        
        scroll.setWidget(settings_widget)
        layout.addWidget(scroll)
        
        # Botões
        buttons_layout = QHBoxLayout()
        
        save_btn = QPushButton("💾 Salvar")
        reset_btn = QPushButton("🔄 Restaurar Padrão")
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(save_btn)
        buttons_layout.addWidget(reset_btn)
        
        layout.addLayout(buttons_layout)
        
        return widget
    
    def setup_menu_bar(self):
        """Configurar barra de menu"""
        
        menubar = self.menuBar()
        
        # Menu Arquivo
        file_menu = menubar.addMenu("📁 Arquivo")
        file_menu.addAction("🆕 Novo Workflow", self.new_workflow)
        file_menu.addAction("📂 Abrir Workflow", self.open_workflow)
        file_menu.addAction("💾 Salvar Workflow", self.save_workflow)
        file_menu.addSeparator()
        file_menu.addAction("🚪 Sair", self.close)
        
        # Menu Editar
        edit_menu = menubar.addMenu("✏️ Editar")
        edit_menu.addAction("↩️ Desfazer", lambda: None)
        edit_menu.addAction("↪️ Refazer", lambda: None)
        edit_menu.addSeparator()
        edit_menu.addAction("📋 Copiar", lambda: None)
        edit_menu.addAction("📄 Colar", lambda: None)
        
        # Menu Execução
        run_menu = menubar.addMenu("▶️ Execução")
        run_menu.addAction("▶️ Executar Workflow", self.run_workflow)
        run_menu.addAction("⏸️ Pausar Execução", lambda: None)
        run_menu.addAction("⏹️ Parar Execução", lambda: None)
        
        # Menu Ajuda
        help_menu = menubar.addMenu("❓ Ajuda")
        help_menu.addAction("📚 Documentação", lambda: None)
        help_menu.addAction("ℹ️ Sobre", self.show_about)
    
    def setup_status_bar(self):
        """Configurar barra de status"""
        
        self.status_bar = self.statusBar()
        
        # Labels de status
        self.status_label = QLabel("📊 Pronto")
        self.workflow_label = QLabel("📋 Nenhum workflow")
        
        # Status do designer
        if DESIGNER_AVAILABLE:
            designer_name = "Ultimate" if 'Ultimate' in str(DESIGNER_CLASS) else "Básico"
            self.designer_status_label = QLabel(f"🎨 {designer_name}")
        else:
            self.designer_status_label = QLabel("❌ Designer indisponível")
        
        self.status_bar.addWidget(self.status_label)
        self.status_bar.addWidget(self.designer_status_label)
        self.status_bar.addPermanentWidget(self.workflow_label)
    
    def setup_toolbar(self):
        """Configurar toolbar principal"""
        
        toolbar = self.addToolBar("Principal")
        toolbar.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        
        # Ações principais
        toolbar.addAction("🆕 Novo", self.new_workflow)
        toolbar.addAction("📂 Abrir", self.open_workflow)
        toolbar.addAction("💾 Salvar", self.save_workflow)
        toolbar.addSeparator()
        toolbar.addAction("▶️ Executar", self.run_workflow)
        toolbar.addAction("⏸️ Pausar", lambda: None)
        toolbar.addAction("⏹️ Parar", lambda: None)
    
    def apply_settings(self):
        """Aplicar configurações"""
        
        if not self.settings:
            return
        
        try:
            # Tema
            theme = getattr(self.settings, 'ui_theme', 'dark')
            if theme == 'dark':
                self.apply_dark_theme()
            
            # Tamanho da janela
            width = getattr(self.settings, 'window_width', 1400)
            height = getattr(self.settings, 'window_height', 900)
            self.resize(width, height)
            
            self.logger.debug("⚙️ Configurações aplicadas")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao aplicar configurações: {e}")
    
    def apply_dark_theme(self):
        """Aplicar tema escuro"""
        
        try:
            # Tentar carregar CSS customizado
            from pathlib import Path
            
            theme_file = Path("src/ui/themes/dark.qss")
            if theme_file.exists():
                with open(theme_file, 'r', encoding='utf-8') as f:
                    self.setStyleSheet(f.read())
                self.logger.debug("🎨 Tema dark carregado do arquivo")
            else:
                # Tema básico inline
                self.setStyleSheet("""
                    QMainWindow {
                        background-color: #2b2b2b;
                        color: #ffffff;
                    }
                    QTabWidget::pane {
                        background-color: #3c3c3c;
                        border: 1px solid #4c4c4c;
                    }
                    QTabBar::tab {
                        background-color: #4a4a4a;
                        color: #ffffff;
                        padding: 8px 16px;
                        margin: 2px;
                        border-radius: 4px;
                    }
                    QTabBar::tab:selected {
                        background-color: #4a90e2;
                    }
                """)
                self.logger.debug("🎨 Tema dark básico aplicado")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao aplicar tema: {e}")
    
    # === SLOTS DE EVENTOS ===
    
    def on_workflow_changed(self):
        """Tratar mudança no workflow"""
        
        if hasattr(self, 'designer_page'):
            workflow = None
            
            # Tentar obter workflow do designer
            if hasattr(self.designer_page, 'get_current_workflow'):
                workflow = self.designer_page.get_current_workflow()
            
            if workflow:
                self.current_workflow = workflow
                self.workflow_label.setText(f"📋 {workflow.name}")
                self.status_label.setText("📝 Workflow modificado")
    
    def on_activity_selected(self, activity_id: str):
        """Tratar seleção de atividade"""
        
        self.status_label.setText(f"🎯 Atividade selecionada: {activity_id[:8]}")
    
    def new_workflow(self):
        """Criar novo workflow"""
        
        if hasattr(self, 'designer_page') and hasattr(self.designer_page, 'new_workflow'):
            self.designer_page.new_workflow()
        else:
            QMessageBox.information(self, "Info", "Designer não disponível")
    
    def open_workflow(self):
        """Abrir workflow"""
        
        if hasattr(self, 'designer_page') and hasattr(self.designer_page, 'load_workflow'):
            self.designer_page.load_workflow()
        else:
            QMessageBox.information(self, "Info", "Designer não disponível")
    
    def save_workflow(self):
        """Salvar workflow"""
        
        if hasattr(self, 'designer_page') and hasattr(self.designer_page, 'save_workflow'):
            self.designer_page.save_workflow()
        else:
            QMessageBox.information(self, "Info", "Designer não disponível")
    
    def run_workflow(self):
        """Executar workflow"""
        
        if hasattr(self, 'designer_page') and hasattr(self.designer_page, 'run_workflow'):
            self.designer_page.run_workflow()
        else:
            QMessageBox.information(self, "Info", "Designer não disponível")
    
    def show_about(self):
        """Mostrar diálogo sobre"""
        
        about_text = "🤖 RPA Studio v2.0.0\n\n"
        about_text += "Plataforma Avançada de Automação Robótica de Processos\n\n"
        
        if DESIGNER_AVAILABLE:
            designer_name = "Ultimate Designer" if 'Ultimate' in str(DESIGNER_CLASS) else "Designer Básico"
            about_text += f"🎨 {designer_name} ativo\n"
        else:
            about_text += "❌ Designer indisponível\n"
        
        about_text += "\nDesenvolvido com PySide6 e Python\n"
        about_text += "© 2024 RPA Studio Team"
        
        QMessageBox.about(self, "Sobre RPA Studio", about_text)
    
    def closeEvent(self, event):
        """Tratar fechamento da janela"""
        
        # Verificar se há mudanças não salvas
        if hasattr(self, 'designer_page') and hasattr(self.designer_page, 'has_unsaved_changes'):
            if self.designer_page.has_unsaved_changes():
                reply = QMessageBox.question(
                    self, "Confirmar Saída",
                    "Há mudanças não salvas. Deseja salvar antes de sair?",
                    QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel
                )
                
                if reply == QMessageBox.Cancel:
                    event.ignore()
                    return
                elif reply == QMessageBox.Yes:
                    self.save_workflow()
        
        # Salvar configurações da janela
        if self.settings:
            try:
                self.settings.window_width = self.width()
                self.settings.window_height = self.height()
            except:
                pass
        
        self.logger.info("🏠 RPA Studio fechado")
        event.accept()