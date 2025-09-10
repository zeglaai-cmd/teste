"""
Database Connector - Conector para bancos SQL e NoSQL
Arquivo: src/connectors/database_connector.py
"""

import logging
import json
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from contextlib import contextmanager

# === SQL DATABASE LIBRARIES ===
try:
    import sqlalchemy
    from sqlalchemy import create_engine, text, MetaData, Table
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import QueuePool
    SQL_AVAILABLE = True
except ImportError:
    SQL_AVAILABLE = False
    print("⚠️ SQLAlchemy não disponível. Execute: pip install sqlalchemy")

# === SPECIFIC DATABASE DRIVERS ===
try:
    import psycopg2
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False

try:
    import pymysql
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

try:
    import pyodbc
    SQL_SERVER_AVAILABLE = True
except ImportError:
    SQL_SERVER_AVAILABLE = False

# === NOSQL DATABASES ===
try:
    import pymongo
    from pymongo import MongoClient
    MONGODB_AVAILABLE = True
except ImportError:
    MONGODB_AVAILABLE = False

try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False

class DatabaseConnector:
    """Conector universal para bancos de dados com logs"""
    
    def __init__(self, connection_string: str, db_type: str = "auto", 
                 pool_size: int = 5, max_overflow: int = 10, echo: bool = False):
        """
        Inicializar conector de banco
        
        Args:
            connection_string: String de conexão
            db_type: Tipo do banco (auto, postgresql, mysql, sqlite, mongodb, redis)
            pool_size: Tamanho do pool de conexões
            max_overflow: Conexões extras além do pool
            echo: Mostrar queries SQL
        """
        
        self.connection_string = connection_string
        self.db_type = db_type.lower()
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self.echo = echo
        
        # Configurar logging
        self.logger = logging.getLogger("database_connector")
        
        # Detectar tipo do banco automaticamente
        if self.db_type == "auto":
            self.db_type = self._detect_database_type()
        
        self.logger.info(f"🗄️ Database Connector inicializado: {self.db_type}")
        
        # Inicializar conexão baseado no tipo
        self.engine = None
        self.session_factory = None
        self.client = None  # Para NoSQL
        
        self._initialize_connection()
    
    def _detect_database_type(self) -> str:
        """Detectar tipo do banco pela connection string"""
        
        conn_str_lower = self.connection_string.lower()
        
        if conn_str_lower.startswith('postgresql://') or 'postgresql' in conn_str_lower:
            return 'postgresql'
        elif conn_str_lower.startswith('mysql://') or 'mysql' in conn_str_lower:
            return 'mysql'
        elif conn_str_lower.startswith('sqlite://') or '.db' in conn_str_lower or '.sqlite' in conn_str_lower:
            return 'sqlite'
        elif conn_str_lower.startswith('mssql://') or 'sqlserver' in conn_str_lower:
            return 'sqlserver'
        elif conn_str_lower.startswith('mongodb://') or 'mongodb' in conn_str_lower:
            return 'mongodb'
        elif conn_str_lower.startswith('redis://') or 'redis' in conn_str_lower:
            return 'redis'
        else:
            self.logger.warning("⚠️ Tipo de banco não detectado, usando SQLite")
            return 'sqlite'
    
    def _initialize_connection(self):
        """Inicializar conexão baseada no tipo"""
        
        try:
            if self.db_type in ['postgresql', 'mysql', 'sqlite', 'sqlserver']:
                self._initialize_sql_connection()
            elif self.db_type == 'mongodb':
                self._initialize_mongodb_connection()
            elif self.db_type == 'redis':
                self._initialize_redis_connection()
            else:
                raise ValueError(f"Tipo de banco não suportado: {self.db_type}")
            
            self.logger.info(f"✅ Conexão {self.db_type} inicializada")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao inicializar conexão: {e}")
            raise
    
    def _initialize_sql_connection(self):
        """Inicializar conexão SQL com SQLAlchemy"""
        
        if not SQL_AVAILABLE:
            raise RuntimeError("SQLAlchemy não disponível")
        
        # Verificar drivers específicos
        if self.db_type == 'postgresql' and not POSTGRESQL_AVAILABLE:
            self.logger.warning("⚠️ Driver PostgreSQL não disponível")
        elif self.db_type == 'mysql' and not MYSQL_AVAILABLE:
            self.logger.warning("⚠️ Driver MySQL não disponível")
        elif self.db_type == 'sqlserver' and not SQL_SERVER_AVAILABLE:
            self.logger.warning("⚠️ Driver SQL Server não disponível")
        
        # Criar engine
        self.engine = create_engine(
            self.connection_string,
            poolclass=QueuePool,
            pool_size=self.pool_size,
            max_overflow=self.max_overflow,
            echo=self.echo,
            pool_pre_ping=True  # Verificar conexões antes de usar
        )
        
        # Criar session factory
        self.session_factory = sessionmaker(bind=self.engine)
        
        # Testar conexão
        with self.engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    
    def _initialize_mongodb_connection(self):
        """Inicializar conexão MongoDB"""
        
        if not MONGODB_AVAILABLE:
            raise RuntimeError("PyMongo não disponível")
        
        self.client = MongoClient(self.connection_string)
        
        # Testar conexão
        self.client.admin.command('ping')
    
    def _initialize_redis_connection(self):
        """Inicializar conexão Redis"""
        
        if not REDIS_AVAILABLE:
            raise RuntimeError("Redis não disponível")
        
        # Parse connection string para Redis
        if self.connection_string.startswith('redis://'):
            self.client = redis.from_url(self.connection_string)
        else:
            # Assumir formato host:port
            parts = self.connection_string.split(':')
            host = parts[0] if parts else 'localhost'
            port = int(parts[1]) if len(parts) > 1 else 6379
            self.client = redis.Redis(host=host, port=port, decode_responses=True)
        
        # Testar conexão
        self.client.ping()
    
    @contextmanager
    def get_connection(self):
        """Context manager para obter conexão SQL"""
        
        if self.db_type in ['postgresql', 'mysql', 'sqlite', 'sqlserver']:
            connection = self.engine.connect()
            try:
                yield connection
            finally:
                connection.close()
        else:
            yield self.client
    
    @contextmanager
    def get_session(self):
        """Context manager para obter sessão SQL"""
        
        if not self.session_factory:
            raise RuntimeError("Session factory não disponível para este tipo de banco")
        
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def execute_query(self, query: str, parameters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Executar query SQL
        
        Args:
            query: Query SQL
            parameters: Parâmetros nomeados
        
        Returns:
            Lista de resultados
        """
        
        if self.db_type not in ['postgresql', 'mysql', 'sqlite', 'sqlserver']:
            raise ValueError("execute_query só funciona com bancos SQL")
        
        parameters = parameters or {}
        
        self.logger.info(f"🔍 Executando query SQL")
        self.logger.debug(f"📝 Query: {query}")
        if parameters:
            self.logger.debug(f"📋 Parâmetros: {parameters}")
        
        try:
            start_time = datetime.now()
            
            with self.get_connection() as conn:
                result = conn.execute(text(query), parameters)
                
                # Converter para lista de dicionários
                if result.returns_rows:
                    rows = []
                    columns = list(result.keys())
                    
                    for row in result:
                        row_dict = {}
                        for i, value in enumerate(row):
                            # Converter tipos especiais para JSON-serializável
                            if isinstance(value, datetime):
                                value = value.isoformat()
                            elif hasattr(value, '__dict__'):
                                value = str(value)
                            
                            row_dict[columns[i]] = value
                        
                        rows.append(row_dict)
                    
                    execution_time = (datetime.now() - start_time).total_seconds() * 1000
                    
                    self.logger.info(f"✅ Query executada: {len(rows)} linhas em {execution_time:.0f}ms")
                    
                    return rows
                else:
                    # Query que não retorna dados (INSERT, UPDATE, DELETE)
                    affected_rows = result.rowcount
                    execution_time = (datetime.now() - start_time).total_seconds() * 1000
                    
                    self.logger.info(f"✅ Query executada: {affected_rows} linhas afetadas em {execution_time:.0f}ms")
                    
                    return [{'affected_rows': affected_rows}]
        
        except Exception as e:
            self.logger.error(f"❌ Erro na query: {e}")
            raise
    
    def insert_data(self, table_name: str, data: Union[Dict[str, Any], List[Dict[str, Any]]]) -> int:
        """
        Inserir dados na tabela
        
        Args:
            table_name: Nome da tabela
            data: Dados a inserir (dict ou lista de dicts)
        
        Returns:
            Número de linhas inseridas
        """
        
        if self.db_type not in ['postgresql', 'mysql', 'sqlite', 'sqlserver']:
            raise ValueError("insert_data só funciona com bancos SQL")
        
        # Normalizar data para lista
        if isinstance(data, dict):
            data = [data]
        
        if not data:
            return 0
        
        self.logger.info(f"📥 Inserindo {len(data)} registros na tabela {table_name}")
        
        try:
            # Obter colunas do primeiro registro
            columns = list(data[0].keys())
            
            # Construir query INSERT
            placeholders = ', '.join([f":{col}" for col in columns])
            query = f"INSERT INTO {table_name} ({', '.join(columns)}) VALUES ({placeholders})"
            
            with self.get_connection() as conn:
                if len(data) == 1:
                    # Single insert
                    result = conn.execute(text(query), data[0])
                    affected_rows = result.rowcount
                else:
                    # Bulk insert
                    result = conn.execute(text(query), data)
                    affected_rows = result.rowcount
                
                conn.commit()
            
            self.logger.info(f"✅ {affected_rows} registros inseridos")
            
            return affected_rows
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao inserir dados: {e}")
            raise
    
    def update_data(self, table_name: str, data: Dict[str, Any], 
                   where_clause: str, where_params: Dict[str, Any] = None) -> int:
        """
        Atualizar dados na tabela
        
        Args:
            table_name: Nome da tabela
            data: Dados a atualizar
            where_clause: Cláusula WHERE
            where_params: Parâmetros da cláusula WHERE
        
        Returns:
            Número de linhas afetadas
        """
        
        if self.db_type not in ['postgresql', 'mysql', 'sqlite', 'sqlserver']:
            raise ValueError("update_data só funciona com bancos SQL")
        
        where_params = where_params or {}
        
        self.logger.info(f"✏️ Atualizando registros na tabela {table_name}")
        
        try:
            # Construir SET clause
            set_clauses = [f"{col} = :{col}" for col in data.keys()]
            set_clause = ', '.join(set_clauses)
            
            # Query UPDATE
            query = f"UPDATE {table_name} SET {set_clause} WHERE {where_clause}"
            
            # Combinar parâmetros
            all_params = {**data, **where_params}
            
            with self.get_connection() as conn:
                result = conn.execute(text(query), all_params)
                affected_rows = result.rowcount
                conn.commit()
            
            self.logger.info(f"✅ {affected_rows} registros atualizados")
            
            return affected_rows
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao atualizar dados: {e}")
            raise
    
    def delete_data(self, table_name: str, where_clause: str, 
                   where_params: Dict[str, Any] = None) -> int:
        """
        Deletar dados da tabela
        
        Args:
            table_name: Nome da tabela
            where_clause: Cláusula WHERE
            where_params: Parâmetros da cláusula WHERE
        
        Returns:
            Número de linhas deletadas
        """
        
        if self.db_type not in ['postgresql', 'mysql', 'sqlite', 'sqlserver']:
            raise ValueError("delete_data só funciona com bancos SQL")
        
        where_params = where_params or {}
        
        self.logger.info(f"🗑️ Deletando registros da tabela {table_name}")
        self.logger.debug(f"📝 WHERE: {where_clause}")
        
        try:
            query = f"DELETE FROM {table_name} WHERE {where_clause}"
            
            with self.get_connection() as conn:
                result = conn.execute(text(query), where_params)
                affected_rows = result.rowcount
                conn.commit()
            
            self.logger.info(f"✅ {affected_rows} registros deletados")
            
            return affected_rows
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao deletar dados: {e}")
            raise
    
    def get_table_info(self, table_name: str) -> Dict[str, Any]:
        """Obter informações da tabela (apenas SQL)"""
        
        if self.db_type not in ['postgresql', 'mysql', 'sqlite', 'sqlserver']:
            raise ValueError("get_table_info só funciona com bancos SQL")
        
        self.logger.info(f"🔍 Obtendo informações da tabela {table_name}")
        
        try:
            with self.get_connection() as conn:
                # Usar SQLAlchemy reflection
                metadata = MetaData()
                table = Table(table_name, metadata, autoload_with=self.engine)
                
                # Coletar informações das colunas
                columns_info = []
                for column in table.columns:
                    columns_info.append({
                        'name': column.name,
                        'type': str(column.type),
                        'nullable': column.nullable,
                        'primary_key': column.primary_key,
                        'foreign_keys': [str(fk) for fk in column.foreign_keys]
                    })
                
                # Contar registros
                count_query = f"SELECT COUNT(*) as row_count FROM {table_name}"
                result = conn.execute(text(count_query))
                row_count = result.scalar()
                
                table_info = {
                    'name': table_name,
                    'columns': columns_info,
                    'row_count': row_count,
                    'primary_key': [col.name for col in table.primary_key.columns]
                }
                
                self.logger.info(f"✅ Tabela {table_name}: {len(columns_info)} colunas, {row_count} registros")
                
                return table_info
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao obter info da tabela: {e}")
            raise
    
    # === MONGODB METHODS ===
    
    def mongodb_find(self, database: str, collection: str, 
                    filter_dict: Dict[str, Any] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Buscar documentos no MongoDB"""
        
        if self.db_type != 'mongodb':
            raise ValueError("Método apenas para MongoDB")
        
        filter_dict = filter_dict or {}
        
        self.logger.info(f"🔍 MongoDB find: {database}.{collection}")
        
        try:
            db = self.client[database]
            coll = db[collection]
            
            cursor = coll.find(filter_dict).limit(limit)
            documents = list(cursor)
            
            # Converter ObjectId para string
            for doc in documents:
                if '_id' in doc:
                    doc['_id'] = str(doc['_id'])
            
            self.logger.info(f"✅ {len(documents)} documentos encontrados")
            
            return documents
        
        except Exception as e:
            self.logger.error(f"❌ Erro no MongoDB find: {e}")
            raise
    
    def mongodb_insert(self, database: str, collection: str, 
                      documents: Union[Dict[str, Any], List[Dict[str, Any]]]) -> List[str]:
        """Inserir documentos no MongoDB"""
        
        if self.db_type != 'mongodb':
            raise ValueError("Método apenas para MongoDB")
        
        if isinstance(documents, dict):
            documents = [documents]
        
        self.logger.info(f"📥 MongoDB insert: {len(documents)} docs em {database}.{collection}")
        
        try:
            db = self.client[database]
            coll = db[collection]
            
            if len(documents) == 1:
                result = coll.insert_one(documents[0])
                inserted_ids = [str(result.inserted_id)]
            else:
                result = coll.insert_many(documents)
                inserted_ids = [str(id) for id in result.inserted_ids]
            
            self.logger.info(f"✅ {len(inserted_ids)} documentos inseridos")
            
            return inserted_ids
        
        except Exception as e:
            self.logger.error(f"❌ Erro no MongoDB insert: {e}")
            raise
    
    # === REDIS METHODS ===
    
    def redis_get(self, key: str) -> Optional[str]:
        """Obter valor do Redis"""
        
        if self.db_type != 'redis':
            raise ValueError("Método apenas para Redis")
        
        try:
            value = self.client.get(key)
            self.logger.debug(f"🔍 Redis GET {key}: {'Found' if value else 'Not found'}")
            return value
        
        except Exception as e:
            self.logger.error(f"❌ Erro no Redis GET: {e}")
            raise
    
    def redis_set(self, key: str, value: str, expire: int = None) -> bool:
        """Definir valor no Redis"""
        
        if self.db_type != 'redis':
            raise ValueError("Método apenas para Redis")
        
        try:
            result = self.client.set(key, value, ex=expire)
            self.logger.debug(f"💾 Redis SET {key}: {'Success' if result else 'Failed'}")
            return result
        
        except Exception as e:
            self.logger.error(f"❌ Erro no Redis SET: {e}")
            raise
    
    def close(self):
        """Fechar conexões"""
        
        if self.engine:
            self.engine.dispose()
            self.logger.info("🔌 Engine SQL fechado")
        
        if self.client and hasattr(self.client, 'close'):
            self.client.close()
            self.logger.info("🔌 Cliente NoSQL fechado")

# ==================== ACTIVITY FUNCTIONS ====================

def execute_database_query_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para executar query de banco
    
    Parâmetros:
    - connection_string: String de conexão
    - query: Query SQL
    - parameters: Parâmetros da query
    - variable_name: Nome da variável para resultado
    """
    
    connection_string = parameters.get('connection_string', '')
    query = parameters.get('query', '')
    query_parameters = parameters.get('parameters', {})
    variable_name = parameters.get('variable_name', 'query_result')
    
    if not connection_string or not query:
        raise ValueError("Connection string e query são obrigatórios")
    
    # Resolver variáveis
    if isinstance(query, str) and '${' in query:
        query = context.resolve_variable_references(query)
    
    context.log(f"🗄️ Executando query de banco de dados")
    
    try:
        # Criar conector
        connector = DatabaseConnector(connection_string)
        
        # Executar query
        result = connector.execute_query(query, query_parameters)
        
        # Armazenar resultado
        context.set_variable(variable_name, result)
        
        # Fechar conexão
        connector.close()
        
        context.log(f"✅ Query executada: {len(result)} registros retornados")
        
        return {
            'query': query[:100] + '...' if len(query) > 100 else query,
            'rows_returned': len(result),
            'variable_name': variable_name,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro na query de banco: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

# ==================== FACTORY FUNCTIONS ====================

def create_sql_connector(connection_string: str, **kwargs) -> DatabaseConnector:
    """Criar conector SQL"""
    return DatabaseConnector(connection_string, **kwargs)

def create_mongodb_connector(connection_string: str) -> DatabaseConnector:
    """Criar conector MongoDB"""
    return DatabaseConnector(connection_string, db_type='mongodb')

def create_redis_connector(connection_string: str) -> DatabaseConnector:
    """Criar conector Redis"""
    return DatabaseConnector(connection_string, db_type='redis')