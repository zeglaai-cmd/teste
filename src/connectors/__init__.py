"""
Connectors Package
Arquivo: src/connectors/__init__.py
"""

# === IMPORTS PRINCIPAIS ===
try:
    from .http_connector import HTTPConnector, create_http_connector, execute_http_request_activity
    HTTP_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ HTTP Connector não disponível: {e}")
    HTTP_AVAILABLE = False

try:
    from .database_connector import DatabaseConnector, create_sql_connector, execute_database_query_activity
    DATABASE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Database Connector não disponível: {e}")
    DATABASE_AVAILABLE = False

# === REGISTRY DE CONECTORES ===
CONNECTOR_REGISTRY = {}

if HTTP_AVAILABLE:
    CONNECTOR_REGISTRY['http'] = HTTPConnector

if DATABASE_AVAILABLE:
    CONNECTOR_REGISTRY['database'] = DatabaseConnector

def get_connector(connector_type: str):
    """Obter classe de conector por tipo"""
    return CONNECTOR_REGISTRY.get(connector_type)

def get_available_connectors():
    """Obter lista de conectores disponíveis"""
    return list(CONNECTOR_REGISTRY.keys())

__all__ = [
    'CONNECTOR_REGISTRY',
    'get_connector', 
    'get_available_connectors'
]