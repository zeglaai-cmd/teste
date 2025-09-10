"""
Main.py - Ponto de entrada principal (CORRIGIDO)

Arquivo: main.py
"""

import sys
import os
import logging
from pathlib import Path

# Adicionar src ao path para imports
src_path = Path(__file__).parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

def setup_environment():
    """Configurar ambiente antes de iniciar a aplicação"""
    try:
        # Configurar diretórios necessários
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        
        assets_dir = data_dir / "assets"
        assets_dir.mkdir(exist_ok=True)
        
        workflows_dir = data_dir / "workflows"
        workflows_dir.mkdir(exist_ok=True)
        
        print("✅ Diretórios criados/verificados com sucesso")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao configurar ambiente: {e}")
        return False

def check_python_version():
    """Verificar se a versão do Python é compatível"""
    if sys.version_info < (3, 8):
        print("❌ ERRO: Python 3.8+ é obrigatório")
        print(f"   Versão atual: {sys.version}")
        print("   Por favor, atualize o Python")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True

def check_critical_imports():
    """Verificar imports críticos antes de iniciar"""
    critical_modules = {
        'pathlib': 'Built-in',
        'json': 'Built-in', 
        'logging': 'Built-in',
        'datetime': 'Built-in',
        'threading': 'Built-in'
    }
    
    print("🔍 Verificando módulos críticos...")
    
    for module, source in critical_modules.items():
        try:
            __import__(module)
            print(f"  ✅ {module} ({source})")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            return False
    
    # Verificar PySide6 separadamente
    try:
        import PySide6
        print(f"  ✅ PySide6 ({PySide6.__version__})")
    except ImportError:
        print("  ❌ PySide6: não instalado")
        print("     Execute: pip install PySide6")
        return False
    
    return True

def main():
    """Função principal - ponto de entrada da aplicação"""
    print("🚀 INICIANDO RPA STUDIO")
    print("=" * 50)
    
    # Verificações pré-inicialização
    if not check_python_version():
        return 1
    
    if not setup_environment():
        return 1
    
    if not check_critical_imports():
        print("\n❌ Falha na verificação de dependências críticas")
        print("Execute: pip install -r requirements.txt")
        return 1
    
    print("\n✅ Verificações iniciais concluídas")
    print("🔄 Carregando aplicação...\n")
    
    try:
        # Import da aplicação principal (após verificações)
        from src.app.app import main as app_main
        
        # Executar aplicação
        return app_main()
        
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
        print("\n🔧 Verifique se todos os módulos estão no local correto:")
        print("   - src/app/app.py")
        print("   - src/core/models.py") 
        print("   - src/activities/*.py")
        print("\n💡 Execute: python -m pip install -r requirements.txt")
        return 1
        
    except KeyboardInterrupt:
        print("\n🛑 Aplicação interrompida pelo usuário")
        return 0
        
    except Exception as e:
        print(f"\n❌ Erro fatal na inicialização: {e}")
        
        # Log detalhado do erro para debugging
        import traceback
        error_details = traceback.format_exc()
        
        try:
            # Tentar salvar erro em arquivo
            error_file = Path("logs") / "startup_error.log"
            error_file.parent.mkdir(exist_ok=True)
            
            with open(error_file, "a", encoding="utf-8") as f:
                from datetime import datetime
                f.write(f"\n[{datetime.now().isoformat()}] STARTUP ERROR:\n")
                f.write(error_details)
                f.write("\n" + "="*50 + "\n")
            
            print(f"📋 Detalhes do erro salvos em: {error_file}")
            
        except Exception:
            # Se não conseguir salvar, mostrar erro direto
            print("\n📋 Detalhes do erro:")
            print(error_details)
        
        return 1

def run_cli_mode():
    """Executar em modo linha de comando (sem interface gráfica)"""
    print("💻 MODO CLI - RPA STUDIO")
    print("-" * 30)
    
    try:
        from src.core.workflow_engine import WorkflowEngine
        from src.core.models import WorkflowContext
        
        # Exemplo básico de execução CLI
        print("🔧 Engine de workflow carregado")
        print("📝 Para executar workflow via CLI:")
        print("   python main.py --workflow <caminho_do_arquivo>")
        print("   python main.py --list-activities")
        
        return 0
        
    except Exception as e:
        print(f"❌ Erro no modo CLI: {e}")
        return 1

if __name__ == "__main__":
    # Verificar argumentos da linha de comando
    if len(sys.argv) > 1:
        if "--cli" in sys.argv:
            sys.exit(run_cli_mode())
        elif "--help" in sys.argv or "-h" in sys.argv:
            print("🔧 RPA STUDIO - Opções:")
            print("  python main.py          # Interface gráfica (padrão)")
            print("  python main.py --cli    # Modo linha de comando")
            print("  python main.py --help   # Esta ajuda")
            sys.exit(0)
    
    # Executar aplicação padrão (GUI)
    sys.exit(main())