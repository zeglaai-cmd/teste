"""
Configuração do sistema de logging
"""

import logging
import os
from pathlib import Path

def setup_logging(level="INFO"):
    """Configurar sistema de logging"""
    
    try:
        # Criar diretório de logs
        current_dir = Path(__file__).parent.parent.parent
        log_dir = current_dir / "data" / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # Arquivo de log
        log_file = log_dir / "rpa_studio.log"
        
        # Configurar logging
        logging.basicConfig(
            level=getattr(logging, level.upper(), logging.INFO),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        logger = logging.getLogger("rpa_studio")
        logger.info("📋 Sistema de logging configurado")
        return logger
        
    except Exception as e:
        # Fallback simples
        logging.basicConfig(level=logging.INFO)
        logger = logging.getLogger("rpa_studio")
        logger.warning(f"Logging básico ativo: {e}")
        return logger
