"""
Settings Page - Página completa de configurações
Arquivo: src/ui/pages/settings_page.py
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *

from src.app.settings import Settings
from src.security.credential_vault import get_credential_vault
from src.activities.ui_automation import check_ui_automation_requirements
from src.activities.web_automation import check_web_automation_requirements

class ConnectionTestWidget(QWidget):
    """Widget para testar conexões"""
    
    test_completed = Signal(str, bool, str)  # name, success, message
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.logger = logging.getLogger("connection_test")
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Teste de IA
        ai_group = QGroupBox("🤖 Teste de Conexão IA")
        ai_layout = QFormLayout(ai_group)
        
        self.ai_url_edit = QLineEdit("http://localhost:8080/v1")
        ai_layout.addRow("URL da API:", self.ai_url_edit)
        
        self.ai_model_edit = QLineEdit("mistral-7b")
        ai_layout.addRow("Modelo:", self.ai_model_edit)
        
        self.ai_key_edit = QLineEdit("local")
        ai_layout.addRow("API Key:", self.ai_key_edit)
        
        self.test_ai_btn = QPushButton("🧪 Testar IA")
        self.test_ai_btn.clicked.connect(self.test_ai_connection)
        ai_layout.addRow("", self.test_ai_btn)
        
        self.ai_result_label = QLabel("")
        ai_layout.addRow("Resultado:", self.ai_result_label)
        
        layout.addWidget(ai_group)
        
        # Teste de dependências
        deps_group = QGroupBox("📦 Verificação de Dependências")
        deps_layout = QVBoxLayout(deps_group)
        
        self.deps_table = QTableWidget()
        self.deps_table.setColumnCount(3)
        self.deps_table.setHorizontalHeaderLabels(["Biblioteca", "Status", "Versão"])
        self.deps_table.horizontalHeader().setStretchLastSection(True)
        deps_layout.addWidget(self.deps_table)
        
        self.check_deps_btn = QPushButton("🔍 Verificar Dependências")
        self.check_deps_btn.clicked.connect(self.check_dependencies)
        deps_layout.addWidget(self.check_deps_btn)
        
        layout.addWidget(deps_group)
        
        # Verificar dependências ao inicializar
        self.check_dependencies()
    
    def test_ai_connection(self):
        """Testar conexão com IA"""
        
        self.test_ai_btn.setEnabled(False)
        self.ai_result_label.setText("🔄 Testando...")
        
        # Usar QTimer para não bloquear a UI
        QTimer.singleShot(100, self._perform_ai_test)
    
    def _perform_ai_test(self):
        """Executar teste de IA em background"""
        
        try:
            import requests
            
            url = self.ai_url_edit.text().strip()
            model = self.ai_model_edit.text().strip()
            api_key = self.ai_key_edit.text().strip()
            
            if not url:
                raise ValueError("URL da API é obrigatória")
            
            # Preparar requisição de teste
            test_url = f"{url.rstrip('/')}/chat/completions"
            
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": "Hello"}],
                "max_tokens": 10
            }
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}"
            }
            
            # Fazer requisição
            response = requests.post(test_url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                self.ai_result_label.setText("✅ Conexão bem-sucedida")
                self.ai_result_label.setStyleSheet("color: green;")
                self.test_completed.emit("AI", True, "Conexão bem-sucedida")
            else:
                error_msg = f"Erro HTTP {response.status_code}: {response.text[:100]}"
                self.ai_result_label.setText(f"❌ {error_msg}")
                self.ai_result_label.setStyleSheet("color: red;")
                self.test_completed.emit("AI", False, error_msg)
        
        except requests.exceptions.ConnectionError:
            error_msg = "Erro de conexão - verifique se o servidor está rodando"
            self.ai_result_label.setText(f"❌ {error_msg}")
            self.ai_result_label.setStyleSheet("color: red;")
            self.test_completed.emit("AI", False, error_msg)
        
        except Exception as e:
            error_msg = f"Erro: {str(e)}"
            self.ai_result_label.setText(f"❌ {error_msg}")
            self.ai_result_label.setStyleSheet("color: red;")
            self.test_completed.emit("AI", False, error_msg)
        
        finally:
            self.test_ai_btn.setEnabled(True)
    
    def check_dependencies(self):
        """Verificar dependências instaladas"""
        
        dependencies = [
            ("PySide6", "Interface gráfica"),
            ("APScheduler", "Agendamentos"),
            ("requests", "HTTP requests"),
            ("pyautogui", "Automação UI básica"),
            ("pywinauto", "Automação UI Windows"),
            ("selenium", "Automação web"),
            ("openpyxl", "Arquivos Excel"),
            ("PyPDF2", "Arquivos PDF"),
            ("python-docx", "Arquivos Word"),
            ("pandas", "Processamento de dados"),
            ("Pillow", "Processamento de imagens"),
            ("cryptography", "Criptografia"),
            ("pywin32", "APIs Windows"),
        ]
        
        self.deps_table.setRowCount(len(dependencies))
        
        for row, (lib_name, description) in enumerate(dependencies):
            # Nome da biblioteca
            name_item = QTableWidgetItem(f"{lib_name}\n{description}")
            self.deps_table.setItem(row, 0, name_item)
            
            try:
                # Tentar importar
                if lib_name == "PySide6":
                    import PySide6
                    version = PySide6.__version__
                elif lib_name == "APScheduler":
                    import apscheduler
                    version = apscheduler.__version__
                elif lib_name == "requests":
                    import requests
                    version = requests.__version__
                elif lib_name == "pyautogui":
                    import pyautogui
                    version = getattr(pyautogui, '__version__', 'N/A')
                elif lib_name == "pywinauto":
                    import pywinauto
                    version = pywinauto.__version__
                elif lib_name == "selenium":
                    import selenium
                    version = selenium.__version__
                elif lib_name == "openpyxl":
                    import openpyxl
                    version = openpyxl.__version__
                elif lib_name == "PyPDF2":
                    import PyPDF2
                    version = PyPDF2.__version__
                elif lib_name == "python-docx":
                    import docx
                    version = getattr(docx, '__version__', 'N/A')
                elif lib_name == "pandas":
                    import pandas
                    version = pandas.__version__
                elif lib_name == "Pillow":
                    import PIL
                    version = PIL.__version__
                elif lib_name == "cryptography":
                    import cryptography
                    version = cryptography.__version__
                elif lib_name == "pywin32":
                    import win32api
                    version = "Instalado"
                else:
                    __import__(lib_name.lower().replace('-', '_'))
                    version = "Instalado"
                
                # Status: instalado
                status_item = QTableWidgetItem("✅ Instalado")
                status_item.setForeground(QColor("green"))
                self.deps_table.setItem(row, 1, status_item)
                
                # Versão
                version_item = QTableWidgetItem(str(version))
                self.deps_table.setItem(row, 2, version_item)
            
            except ImportError:
                # Status: não instalado
                status_item = QTableWidgetItem("❌ Não instalado")
                status_item.setForeground(QColor("red"))
                self.deps_table.setItem(row, 1, status_item)
                
                # Comando de instalação
                install_cmd = f"pip install {lib_name}"
                version_item = QTableWidgetItem(install_cmd)
                version_item.setForeground(QColor("blue"))
                self.deps_table.setItem(row, 2, version_item)
        
        self.deps_table.resizeColumnsToContents()
        self.deps_table.resizeRowsToContents()

class CredentialVaultWidget(QWidget):
    """Widget para gerenciar cofre de credenciais"""
    
    def __init__(self):
        super().__init__()
        self.vault = get_credential_vault()
        self.setup_ui()
        self.refresh_credentials()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Toolbar
        toolbar = QHBoxLayout()
        
        self.add_btn = QPushButton("➕ Adicionar")
        self.add_btn.clicked.connect(self.add_credential)
        toolbar.addWidget(self.add_btn)
        
        self.edit_btn = QPushButton("✏️ Editar")
        self.edit_btn.clicked.connect(self.edit_credential)
        toolbar.addWidget(self.edit_btn)
        
        self.delete_btn = QPushButton("🗑️ Deletar")
        self.delete_btn.clicked.connect(self.delete_credential)
        toolbar.addWidget(self.delete_btn)
        
        toolbar.addStretch()
        
        self.refresh_btn = QPushButton("🔄 Atualizar")
        self.refresh_btn.clicked.connect(self.refresh_credentials)
        toolbar.addWidget(self.refresh_btn)
        
        layout.addLayout(toolbar)
        
        # Lista de credenciais
        self.creds_table = QTableWidget()
        self.creds_table.setColumnCount(4)
        self.creds_table.setHorizontalHeaderLabels(["Nome", "Usuário", "URL", "Descrição"])
        self.creds_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.creds_table.itemDoubleClicked.connect(self.edit_credential)
        layout.addWidget(self.creds_table)
        
        # Status do cofre
        self.status_label = QLabel()
        layout.addWidget(self.status_label)
    
    def refresh_credentials(self):
        """Atualizar lista de credenciais"""
        
        cred_names = self.vault.list_credentials()
        self.creds_table.setRowCount(len(cred_names))
        
        for row, name in enumerate(cred_names):
            cred = self.vault.get_credential(name)
            if cred:
                # Nome
                self.creds_table.setItem(row, 0, QTableWidgetItem(cred.name))
                
                # Usuário
                self.creds_table.setItem(row, 1, QTableWidgetItem(cred.username))
                
                # URL
                self.creds_table.setItem(row, 2, QTableWidgetItem(cred.url))
                
                # Descrição
                desc = cred.description[:50] + "..." if len(cred.description) > 50 else cred.description
                self.creds_table.setItem(row, 3, QTableWidgetItem(desc))
        
        self.creds_table.resizeColumnsToContents()
        
        # Atualizar status
        stats = self.vault.get_stats()
        self.status_label.setText(
            f"💼 {stats['total_credentials']} credenciais | "
            f"🔐 Criptografia: {'✅' if stats['encryption_available'] else '❌'}"
        )
    
    def add_credential(self):
        """Adicionar nova credencial"""
        dialog = CredentialDialog(self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                self.vault.add_credential(**data)
                self.refresh_credentials()
                QMessageBox.information(self, "Sucesso", "Credencial adicionada com sucesso")
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao adicionar credencial: {str(e)}")
    
    def edit_credential(self):
        """Editar credencial selecionada"""
        selected_rows = self.creds_table.selectionModel().selectedRows()
        
        if not selected_rows:
            QMessageBox.warning(self, "Aviso", "Selecione uma credencial para editar")
            return
        
        row = selected_rows[0].row()
        name = self.creds_table.item(row, 0).text()
        
        cred = self.vault.get_credential(name)
        if cred:
            dialog = CredentialDialog(self, cred)
            if dialog.exec() == QDialog.Accepted:
                data = dialog.get_data()
                try:
                    self.vault.update_credential(name, **data)
                    self.refresh_credentials()
                    QMessageBox.information(self, "Sucesso", "Credencial atualizada com sucesso")
                except Exception as e:
                    QMessageBox.critical(self, "Erro", f"Erro ao atualizar credencial: {str(e)}")
    
    def delete_credential(self):
        """Deletar credencial selecionada"""
        selected_rows = self.creds_table.selectionModel().selectedRows()
        
        if not selected_rows:
            QMessageBox.warning(self, "Aviso", "Selecione uma credencial para deletar")
            return
        
        row = selected_rows[0].row()
        name = self.creds_table.item(row, 0).text()
        
        reply = QMessageBox.question(
            self, "Confirmar Exclusão",
            f"Tem certeza de que deseja deletar a credencial '{name}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.vault.delete_credential(name)
                self.refresh_credentials()
                QMessageBox.information(self, "Sucesso", "Credencial deletada com sucesso")
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao deletar credencial: {str(e)}")

class CredentialDialog(QDialog):
    """Dialog para adicionar/editar credencial"""
    
    def __init__(self, parent=None, credential=None):
        super().__init__(parent)
        self.credential = credential
        self.setWindowTitle("Editar Credencial" if credential else "Nova Credencial")
        self.setFixedSize(400, 300)
        self.setup_ui()
        
        if credential:
            self.load_credential()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Campos
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        form_layout.addRow("Nome:", self.name_edit)
        
        self.username_edit = QLineEdit()
        form_layout.addRow("Usuário:", self.username_edit)
        
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Senha:", self.password_edit)
        
        self.url_edit = QLineEdit()
        form_layout.addRow("URL:", self.url_edit)
        
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(80)
        form_layout.addRow("Descrição:", self.description_edit)
        
        layout.addLayout(form_layout)
        
        # Botões
        buttons = QHBoxLayout()
        
        self.cancel_btn = QPushButton("Cancelar")
        self.cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(self.cancel_btn)
        
        buttons.addStretch()
        
        self.save_btn = QPushButton("Salvar")
        self.save_btn.clicked.connect(self.accept)
        buttons.addWidget(self.save_btn)
        
        layout.addLayout(buttons)
    
    def load_credential(self):
        """Carregar dados da credencial"""
        if self.credential:
            self.name_edit.setText(self.credential.name)
            self.username_edit.setText(self.credential.username)
            self.password_edit.setText(self.credential.password)
            self.url_edit.setText(self.credential.url)
            self.description_edit.setPlainText(self.credential.description)
    
    def get_data(self) -> Dict[str, Any]:
        """Obter dados do formulário"""
        return {
            'name': self.name_edit.text().strip(),
            'username': self.username_edit.text().strip(),
            'password': self.password_edit.text(),
            'url': self.url_edit.text().strip(),
            'description': self.description_edit.toPlainText().strip()
        }

class SettingsPage(QWidget):
    """Página principal de configurações"""
    
    def __init__(self, settings: Settings):
        super().__init__()
        self.settings = settings
        self.setup_ui()
        self.load_settings()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        # Tabs de configurações
        tabs = QTabWidget()
        
        # Aba Geral
        self.general_tab = self.create_general_tab()
        tabs.addTab(self.general_tab, "⚙️ Geral")
        
        # Aba IA
        self.ai_tab = self.create_ai_tab()
        tabs.addTab(self.ai_tab, "🤖 IA")
        
        # Aba Interface
        self.ui_tab = self.create_ui_tab()
        tabs.addTab(self.ui_tab, "🎨 Interface")
        
        # Aba Credenciais
        self.credentials_tab = CredentialVaultWidget()
        tabs.addTab(self.credentials_tab, "🔒 Credenciais")
        
        # Aba Testes
        self.tests_tab = ConnectionTestWidget()
        tabs.addTab(self.tests_tab, "🧪 Testes")
        
        layout.addWidget(tabs)
        
        # Botões de ação
        buttons_layout = QHBoxLayout()
        
        self.export_btn = QPushButton("📤 Exportar Configurações")
        self.export_btn.clicked.connect(self.export_settings)
        buttons_layout.addWidget(self.export_btn)
        
        self.import_btn = QPushButton("📥 Importar Configurações")
        self.import_btn.clicked.connect(self.import_settings)
        buttons_layout.addWidget(self.import_btn)
        
        buttons_layout.addStretch()
        
        self.reset_btn = QPushButton("🔄 Restaurar Padrões")
        self.reset_btn.clicked.connect(self.reset_settings)
        buttons_layout.addWidget(self.reset_btn)
        
        self.save_btn = QPushButton("💾 Salvar")
        self.save_btn.clicked.connect(self.save_settings)
        buttons_layout.addWidget(self.save_btn)
        
        layout.addLayout(buttons_layout)
    
    def create_general_tab(self) -> QWidget:
        """Criar aba de configurações gerais"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Configurações de Logging
        logging_group = QGroupBox("📝 Logging")
        logging_layout = QFormLayout(logging_group)
        
        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"])
        logging_layout.addRow("Nível de Log:", self.log_level_combo)
        
        self.max_log_files_spin = QSpinBox()
        self.max_log_files_spin.setRange(1, 100)
        logging_layout.addRow("Máximo de Arquivos:", self.max_log_files_spin)
        
        self.max_log_size_spin = QSpinBox()
        self.max_log_size_spin.setRange(1, 1000)
        self.max_log_size_spin.setSuffix(" MB")
        logging_layout.addRow("Tamanho Máximo:", self.max_log_size_spin)
        
        layout.addWidget(logging_group)
        
        # Configurações de Performance
        perf_group = QGroupBox("⚡ Performance")
        perf_layout = QFormLayout(perf_group)
        
        self.auto_save_check = QCheckBox("Salvar automaticamente")
        perf_layout.addRow("", self.auto_save_check)
        
        self.max_workers_spin = QSpinBox()
        self.max_workers_spin.setRange(1, 20)
        perf_layout.addRow("Workers Máximo:", self.max_workers_spin)
        
        layout.addWidget(perf_group)
        
        layout.addStretch()
        return widget
    
    def create_ai_tab(self) -> QWidget:
        """Criar aba de configurações de IA"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Configurações da API
        api_group = QGroupBox("🔗 Configurações da API")
        api_layout = QFormLayout(api_group)
        
        self.ai_base_url_edit = QLineEdit()
        api_layout.addRow("URL Base:", self.ai_base_url_edit)
        
        self.ai_model_edit = QLineEdit()
        api_layout.addRow("Modelo:", self.ai_model_edit)
        
        self.ai_api_key_edit = QLineEdit()
        self.ai_api_key_edit.setEchoMode(QLineEdit.Password)
        api_layout.addRow("API Key:", self.ai_api_key_edit)
        
        layout.addWidget(api_group)
        
        # Configurações de Geração
        gen_group = QGroupBox("🎛️ Parâmetros de Geração")
        gen_layout = QFormLayout(gen_group)
        
        self.temperature_spin = QDoubleSpinBox()
        self.temperature_spin.setRange(0.0, 2.0)
        self.temperature_spin.setSingleStep(0.1)
        gen_layout.addRow("Temperature:", self.temperature_spin)
        
        self.max_tokens_spin = QSpinBox()
        self.max_tokens_spin.setRange(1, 8000)
        gen_layout.addRow("Max Tokens:", self.max_tokens_spin)
        
        layout.addWidget(gen_group)
        
        layout.addStretch()
        return widget
    
    def create_ui_tab(self) -> QWidget:
        """Criar aba de configurações de interface"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Tema
        theme_group = QGroupBox("🎨 Aparência")
        theme_layout = QFormLayout(theme_group)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["light", "dark", "system"])
        theme_layout.addRow("Tema:", self.theme_combo)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["pt_BR", "en_US", "es_ES"])
        theme_layout.addRow("Idioma:", self.language_combo)
        
        layout.addWidget(theme_group)
        
        # Comportamento
        behavior_group = QGroupBox("🔧 Comportamento")
        behavior_layout = QFormLayout(behavior_group)
        
        self.remember_geometry_check = QCheckBox("Lembrar posição da janela")
        behavior_layout.addRow("", self.remember_geometry_check)
        
        self.confirm_exit_check = QCheckBox("Confirmar ao sair")
        behavior_layout.addRow("", self.confirm_exit_check)
        
        layout.addWidget(behavior_group)
        
        layout.addStretch()
        return widget
    
    def load_settings(self):
        """Carregar configurações atuais"""
        
        # Configurações gerais
        self.log_level_combo.setCurrentText(self.settings.logging.level)
        self.max_log_files_spin.setValue(self.settings.logging.max_files)
        self.max_log_size_spin.setValue(self.settings.logging.max_size_mb)
        self.auto_save_check.setChecked(self.settings.ui.auto_save)
        
        # Configurações de IA
        self.ai_base_url_edit.setText(self.settings.ai.base_url)
        self.ai_model_edit.setText(self.settings.ai.model)
        self.ai_api_key_edit.setText(self.settings.ai.api_key)
        self.temperature_spin.setValue(self.settings.ai.temperature)
        self.max_tokens_spin.setValue(self.settings.ai.max_tokens)
        
        # Configurações de UI
        self.theme_combo.setCurrentText(self.settings.ui.theme)
        self.language_combo.setCurrentText(self.settings.ui.language)
    
    def save_settings(self):
        """Salvar configurações"""
        
        # Configurações gerais
        self.settings.logging.level = self.log_level_combo.currentText()
        self.settings.logging.max_files = self.max_log_files_spin.value()
        self.settings.logging.max_size_mb = self.max_log_size_spin.value()
        self.settings.ui.auto_save = self.auto_save_check.isChecked()
        
        # Configurações de IA
        self.settings.ai.base_url = self.ai_base_url_edit.text()
        self.settings.ai.model = self.ai_model_edit.text()
        self.settings.ai.api_key = self.ai_api_key_edit.text()
        self.settings.ai.temperature = self.temperature_spin.value()
        self.settings.ai.max_tokens = self.max_tokens_spin.value()
        
        # Configurações de UI
        self.settings.ui.theme = self.theme_combo.currentText()
        self.settings.ui.language = self.language_combo.currentText()
        
        # Salvar arquivo
        self.settings.save()
        
        QMessageBox.information(self, "Sucesso", "Configurações salvas com sucesso")
    
    def export_settings(self):
        """Exportar configurações para arquivo"""
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Exportar Configurações",
            "rpa_studio_settings.json",
            "JSON Files (*.json)"
        )
        
        if file_path:
            try:
                self.settings.save()  # Garantir que está atualizado
                
                # Ler arquivo de configurações
                with open(self.settings.config_file, 'r', encoding='utf-8') as f:
                    settings_data = json.load(f)
                
                # Salvar em arquivo de exportação
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(settings_data, f, indent=2, ensure_ascii=False)
                
                QMessageBox.information(self, "Sucesso", f"Configurações exportadas para:\n{file_path}")
            
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao exportar: {str(e)}")
    
    def import_settings(self):
        """Importar configurações de arquivo"""
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Importar Configurações",
            "",
            "JSON Files (*.json)"
        )
        
        if file_path:
            try:
                # Ler arquivo de importação
                with open(file_path, 'r', encoding='utf-8') as f:
                    settings_data = json.load(f)
                
                # Salvar no arquivo de configurações
                with open(self.settings.config_file, 'w', encoding='utf-8') as f:
                    json.dump(settings_data, f, indent=2, ensure_ascii=False)
                
                # Recarregar configurações
                self.settings.load()
                self.load_settings()
                
                QMessageBox.information(self, "Sucesso", "Configurações importadas com sucesso")
            
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao importar: {str(e)}")
    
    def reset_settings(self):
        """Restaurar configurações padrão"""
        
        reply = QMessageBox.question(
            self, "Confirmar Reset",
            "Tem certeza de que deseja restaurar as configurações padrão?\n"
            "Todas las configurações atuais serão perdidas.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Recriar configurações padrão
            from src.app.settings import AISettings, UISettings, LoggingSettings
            
            self.settings.ai = AISettings()
            self.settings.ui = UISettings()
            self.settings.logging = LoggingSettings()
            
            # Recarregar interface
            self.load_settings()
            
            QMessageBox.information(self, "Sucesso", "Configurações restauradas para os valores padrão")