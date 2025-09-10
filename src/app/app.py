"""
Aplicação Principal RPA Studio (CORRIGIDA)

Arquivo: src/app/app.py
"""

import sys
import logging
from pathlib import Path
from typing import Optional

# Verificação robusta de PySide6
PYSIDE6_AVAILABLE = False
try:
    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QIcon
    from PySide6.QtCore import QTranslator, QLocale
    PYSIDE6_AVAILABLE = True
except ImportError:
    print("❌ PySide6 não instalado!")
    print("Execute: pip install PySide6")

from src.app.settings import Settings
from src.logging.logger_config import setup_logging

class RPAStudioApp:
    """Aplicação principal do RPA Studio - Versão Corrigida"""

    def __init__(self, argv):
        self.argv = argv
        self.app: Optional[QApplication] = None
        self.main_window = None
        self.settings: Optional[Settings] = None
        self.scheduler = None
        self.logger = None
        
        # Verificar dependências críticas
        self._check_dependencies()
        self._setup_application()

    def _check_dependencies(self):
        """Verificar se todas as dependências críticas estão disponíveis"""
        if not PYSIDE6_AVAILABLE:
            print("❌ ERRO: PySide6 é obrigatório para executar o RPA Studio")
            print("Instale com: pip install PySide6")
            sys.exit(1)
        
        print("✅ Dependências verificadas com sucesso")

    def _setup_application(self):
        """Configurar a aplicação de forma segura"""
        try:
            # Configurar logging primeiro
            setup_logging()
            self.logger = logging.getLogger(__name__)
            
            # Criar aplicação Qt apenas se PySide6 estiver disponível
            if PYSIDE6_AVAILABLE:
                self.app = QApplication(self.argv)
                self._configure_qt_app()
            
            # Carregar configurações
            self.settings = Settings()
            
            # Aplicar tema
            self._apply_theme()
            
            self.logger.info("✅ Aplicação inicializada com sucesso")
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"❌ Erro na inicialização: {e}")
            else:
                print(f"❌ Erro na inicialização: {e}")
            raise

    def _configure_qt_app(self):
        """Configurar aplicação Qt"""
        if not self.app:
            return
            
        self.app.setApplicationName("RPA Studio")
        self.app.setApplicationVersion("1.0.0")
        self.app.setOrganizationName("RPA Studio Team")
        
        # Configurar ícone se existir
        self._setup_icon()

    def _setup_icon(self):
        """Configurar ícone da aplicação de forma segura"""
        if not self.app:
            return
            
        try:
            icon_path = Path(__file__).parent.parent / "ui" / "resources" / "icons" / "app_icon.png"
            if icon_path.exists():
                self.app.setWindowIcon(QIcon(str(icon_path)))
        except Exception as e:
            if self.logger:
                self.logger.warning(f"Não foi possível carregar ícone: {e}")

    def _apply_theme(self):
        """Aplicar tema da aplicação de forma segura"""
        if not self.app or not self.settings:
            return
            
        try:
            theme = self.settings.get_theme()
            theme_file = Path(__file__).parent.parent / "ui" / "themes" / f"{theme}.qss"
            
            if theme_file.exists():
                with open(theme_file, 'r', encoding='utf-8') as f:
                    stylesheet = f.read()
                    self.app.setStyleSheet(stylesheet)
                    
                if self.logger:
                    self.logger.info(f"Tema aplicado: {theme}")
            else:
                if self.logger:
                    self.logger.warning(f"Arquivo de tema não encontrado: {theme_file}")
                    
        except Exception as e:
            if self.logger:
                self.logger.warning(f"Erro ao aplicar tema: {e}")

    def run(self):
        """Executar a aplicação"""
        if not PYSIDE6_AVAILABLE or not self.app:
            print("❌ Não é possível executar sem PySide6")
            return 1
            
        try:
            # Importar e criar janela principal de forma segura
            try:
                from src.ui.main_window import MainWindow
                
                # Criar janela principal
                self.main_window = MainWindow(self.settings, self.scheduler)
                self.main_window.show()
                
                self.logger.info("🚀 RPA Studio iniciado com sucesso")
                
                # Executar loop da aplicação
                return self.app.exec()
                
            except ImportError as e:
                error_msg = f"❌ Erro de importação da interface: {e}"
                self.logger.error(error_msg)
                print(error_msg)
                print("\n🔧 Verifique se todos os módulos de UI estão disponíveis")
                return 1
                
        except Exception as e:
            error_msg = f"❌ Erro durante execução: {e}"
            if self.logger:
                self.logger.error(error_msg)
            else:
                print(error_msg)
            return 1
            
        finally:
            self._cleanup()

    def _cleanup(self):
        """Limpeza segura ao fechar a aplicação"""
        try:
            if self.scheduler:
                # self.scheduler.shutdown()
                pass
                
            if self.settings:
                self.settings.save()
                
            if self.logger:
                self.logger.info("👋 RPA Studio finalizado")
        except Exception as e:
            # Log de erro na limpeza, mas não falha
            if self.logger:
                self.logger.error(f"Erro na limpeza: {e}")

def main():
    """Função principal para execução standalone"""
    try:
        app = RPAStudioApp(sys.argv)
        return app.run()
    except KeyboardInterrupt:
        print("\n🛑 Aplicação interrompida pelo usuário")
        return 0
    except Exception as e:
        print(f"❌ Erro fatal: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())