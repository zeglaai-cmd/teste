"""
UI Components Package - COMPLETO
Arquivo: src/ui/components/__init__.py
"""

import logging

# Configurar logging para componentes
logger = logging.getLogger(__name__)

# === IMPORTS PRINCIPAIS ===
try:
    from .workflow_canvas import WorkflowCanvas, WorkflowScene, ActivityItem
    CANVAS_AVAILABLE = True
    logger.debug("✅ WorkflowCanvas importado")
except ImportError as e:
    logger.warning(f"⚠️ WorkflowCanvas não disponível: {e}")
    CANVAS_AVAILABLE = False

try:
    from .property_panel import PropertyPanel
    PROPERTY_PANEL_AVAILABLE = True
    logger.debug("✅ PropertyPanel importado")
except ImportError as e:
    logger.warning(f"⚠️ PropertyPanel não disponível: {e}")
    PROPERTY_PANEL_AVAILABLE = False

try:
    from .activity_palette import ActivityPalette, ActivityButton, CategoryWidget
    PALETTE_AVAILABLE = True
    logger.debug("✅ ActivityPalette importado")
except ImportError as e:
    logger.warning(f"⚠️ ActivityPalette não disponível: {e}")
    PALETTE_AVAILABLE = False

# === EXPORTS ===
__all__ = []

if CANVAS_AVAILABLE:
    __all__.extend(['WorkflowCanvas', 'WorkflowScene', 'ActivityItem'])

if PROPERTY_PANEL_AVAILABLE:
    __all__.extend(['PropertyPanel'])

if PALETTE_AVAILABLE:
    __all__.extend(['ActivityPalette', 'ActivityButton', 'CategoryWidget'])

# === STATUS ===
COMPONENTS_STATUS = {
    'canvas': CANVAS_AVAILABLE,
    'property_panel': PROPERTY_PANEL_AVAILABLE,
    'palette': PALETTE_AVAILABLE
}

def get_available_components():
    """Retorna lista de componentes disponíveis"""
    return [name for name, available in COMPONENTS_STATUS.items() if available]

def get_missing_components():
    """Retorna lista de componentes faltando"""
    return [name for name, available in COMPONENTS_STATUS.items() if not available]

# Log do status
available = get_available_components()
missing = get_missing_components()

if available:
    logger.info(f"📦 Componentes disponíveis: {', '.join(available)}")

if missing:
    logger.warning(f"⚠️ Componentes faltando: {', '.join(missing)}")

logger.info("🎨 UI Components package inicializado")