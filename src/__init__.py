"""
RPA Studio Package
Arquivo: src/__init__.py
"""

import logging

# Configurar logging básico do pacote
logging.getLogger(__name__).addHandler(logging.NullHandler())

__version__ = "1.0.0"
__author__ = "RPA Studio Team"
__description__ = "Plataforma RPA completa e profissional"

# Imports principais para facilitar uso
try:
    from src.core.models import Workflow, Activity, Variable
    from src.core.engine import create_workflow_engine
    from src.app.app import RPAStudioApp
    
    __all__ = [
        'Workflow',
        'Activity', 
        'Variable',
        'create_workflow_engine',
        'RPAStudioApp'
    ]
except ImportError:
    # Em caso de erro de import, definir lista vazia
    __all__ = []