"""
Queue Manager - Sistema de filas transacionais
"""

import threading
import time
import sqlite3
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path

from src.core.models import Queue, QueueItem, QueueItemStatus

class SQLiteQueueStore:
    """Armazenamento de filas em SQLite"""
    
    def __init__(self, db_path: str = "data/queues.db"):
        self.db_path = db_path
        self.logger = logging.getLogger("queue_store")
        
        # Criar diretório se não existir
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        
        # Inicializar banco
        self._init_database()
    
    def _init_database(self):
        """Inicializar estrutura do banco de dados"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS queues (
                    name TEXT PRIMARY KEY,
                    description TEXT,
                    max_items INTEGER,
                    created_at TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS queue_items (
                    id TEXT PRIMARY KEY,
                    queue_name TEXT,
                    status TEXT,
                    priority INTEGER,
                    data TEXT,
                    created_at TEXT,
                    processed_at TEXT,
                    retry_count INTEGER,
                    max_retries INTEGER,
                    error_message TEXT,
                    FOREIGN KEY (queue_name) REFERENCES queues(name)
                )
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_queue_items_status 
                ON queue_items(queue_name, status, priority DESC)
            """)
    
    def create_queue(self, queue: Queue) -> None:
        """Criar nova fila"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO queues (name, description, max_items, created_at)
                VALUES (?, ?, ?, ?)
            """, (queue.name, queue.description, queue.max_items, queue.created_at.isoformat()))
    
    def get_queue(self, name: str) -> Optional[Queue]:
        """Obter fila por nome"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT name, description, max_items, created_at 
                FROM queues WHERE name = ?
            """, (name,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            queue = Queue(
                name=row[0],
                description=row[1],
                max_items=row[2],
                created_at=datetime.fromisoformat(row[3])
            )
            
            # Carregar itens
            queue.items = self.get_queue_items(name)
            
            return queue
    
    def list_queues(self) -> List[Queue]:
        """Listar todas as filas"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT name, description, max_items, created_at 
                FROM queues ORDER BY name
            """)
            
            queues = []
            for row in cursor.fetchall():
                queue = Queue(
                    name=row[0],
                    description=row[1],
                    max_items=row[2],
                    created_at=datetime.fromisoformat(row[3])
                )
                queues.append(queue)
            
            return queues
    
    def add_item(self, item: QueueItem) -> None:
        """Adicionar item à fila"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO queue_items 
                (id, queue_name, status, priority, data, created_at, processed_at, 
                 retry_count, max_retries, error_message)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item.id, item.queue_name, item.status.value, item.priority,
                json.dumps(item.data), item.created_at.isoformat(),
                item.processed_at.isoformat() if item.processed_at else None,
                item.retry_count, item.max_retries, item.error_message
            ))
    
    def update_item(self, item: QueueItem) -> None:
        """Atualizar item da fila"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                UPDATE queue_items SET
                    status = ?, processed_at = ?, retry_count = ?, error_message = ?
                WHERE id = ?
            """, (
                item.status.value,
                item.processed_at.isoformat() if item.processed_at else None,
                item.retry_count, item.error_message, item.id
            ))
    
    def get_next_item(self, queue_name: str) -> Optional[QueueItem]:
        """Obter próximo item para processamento"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT * FROM queue_items 
                WHERE queue_name = ? AND status IN ('new', 'retry')
                ORDER BY priority DESC, created_at ASC
                LIMIT 1
            """, (queue_name,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            return self._row_to_queue_item(row)
    
    def get_queue_items(self, queue_name: str, status: Optional[QueueItemStatus] = None) -> List[QueueItem]:
        """Obter itens de uma fila"""
        with sqlite3.connect(self.db_path) as conn:
            if status:
                cursor = conn.execute("""
                    SELECT * FROM queue_items 
                    WHERE queue_name = ? AND status = ?
                    ORDER BY priority DESC, created_at ASC
                """, (queue_name, status.value))
            else:
                cursor = conn.execute("""
                    SELECT * FROM queue_items 
                    WHERE queue_name = ?
                    ORDER BY priority DESC, created_at ASC
                """, (queue_name,))
            
            items = []
            for row in cursor.fetchall():
                items.append(self._row_to_queue_item(row))
            
            return items
    
    def _row_to_queue_item(self, row) -> QueueItem:
        """Converter row do banco para QueueItem"""
        return QueueItem(
            id=row[0],
            queue_name=row[1],
            status=QueueItemStatus(row[2]),
            priority=row[3],
            data=json.loads(row[4]) if row[4] else {},
            created_at=datetime.fromisoformat(row[5]),
            processed_at=datetime.fromisoformat(row[6]) if row[6] else None,
            retry_count=row[7],
            max_retries=row[8],
            error_message=row[9] or ""
        )
    
    def get_queue_stats(self, queue_name: str) -> Dict[str, int]:
        """Obter estatísticas da fila"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT status, COUNT(*) 
                FROM queue_items 
                WHERE queue_name = ? 
                GROUP BY status
            """, (queue_name,))
            
            stats = {status.value: 0 for status in QueueItemStatus}
            
            for status, count in cursor.fetchall():
                stats[status] = count
            
            return stats

class QueueManager:
    """Gerenciador principal de filas"""
    
    def __init__(self, store: SQLiteQueueStore):
        self.store = store
        self.logger = logging.getLogger("queue_manager")
        self.processors: Dict[str, 'QueueProcessor'] = {}
        self._lock = threading.Lock()
    
    def create_queue(self, name: str, description: str = "", max_items: int = 1000) -> Queue:
        """Criar nova fila"""
        queue = Queue(
            name=name,
            description=description,
            max_items=max_items
        )
        
        self.store.create_queue(queue)
        self.logger.info(f"Fila criada: {name}")
        
        return queue
    
    def get_queue(self, name: str) -> Optional[Queue]:
        """Obter fila por nome"""
        return self.store.get_queue(name)
    
    def list_queues(self) -> List[Queue]:
        """Listar todas as filas"""
        return self.store.list_queues()
    
    def add_item(self, queue_name: str, data: Dict[str, Any], priority: int = 0, max_retries: int = 3) -> QueueItem:
        """Adicionar item à fila"""
        
        # Verificar se a fila existe
        queue = self.store.get_queue(queue_name)
        if not queue:
            raise ValueError(f"Fila '{queue_name}' não existe")
        
        # Verificar limite de itens
        current_items = len(self.store.get_queue_items(queue_name))
        if current_items >= queue.max_items:
            raise ValueError(f"Fila '{queue_name}' está cheia (máximo {queue.max_items} itens)")
        
        # Criar item
        item = QueueItem(
            queue_name=queue_name,
            priority=priority,
            data=data,
            max_retries=max_retries
        )
        
        # Salvar no store
        self.store.add_item(item)
        
        self.logger.info(f"Item adicionado à fila '{queue_name}': {item.id}")
        
        return item
    
    def get_next_item(self, queue_name: str) -> Optional[QueueItem]:
        """Obter próximo item para processamento"""
        with self._lock:
            item = self.store.get_next_item(queue_name)
            
            if item:
                # Marcar como em processamento
                item.start_processing()
                self.store.update_item(item)
                
                self.logger.debug(f"Item retirado da fila '{queue_name}': {item.id}")
            
            return item
    
    def complete_item(self, item: QueueItem) -> None:
        """Marcar item como processado com sucesso"""
        item.complete()
        self.store.update_item(item)
        
        self.logger.info(f"Item processado com sucesso: {item.id}")
    
    def fail_item(self, item: QueueItem, error_message: str) -> None:
        """Marcar item como falhado"""
        item.fail(error_message)
        self.store.update_item(item)
        
        if item.status == QueueItemStatus.FAILED:
            self.logger.error(f"Item falhado definitivamente: {item.id} - {error_message}")
        else:
            self.logger.warning(f"Item falhado, tentativa {item.retry_count}: {item.id} - {error_message}")
    
    def get_queue_stats(self, queue_name: str) -> Dict[str, int]:
        """Obter estatísticas da fila"""
        return self.store.get_queue_stats(queue_name)
    
    def start_processor(self, queue_name: str, processor_func: Callable, workers: int = 1, check_interval: int = 5) -> None:
        """Iniciar processamento automático de fila"""
        
        if queue_name in self.processors:
            self.logger.warning(f"Processador para fila '{queue_name}' já está em execução")
            return
        
        processor = QueueProcessor(
            queue_name=queue_name,
            queue_manager=self,
            processor_func=processor_func,
            workers=workers,
            check_interval=check_interval
        )
        
        self.processors[queue_name] = processor
        processor.start()
        
        self.logger.info(f"Processador iniciado para fila '{queue_name}' com {workers} workers")
    
    def stop_processor(self, queue_name: str) -> None:
        """Parar processamento automático de fila"""
        
        if queue_name in self.processors:
            processor = self.processors[queue_name]
            processor.stop()
            del self.processors[queue_name]
            
            self.logger.info(f"Processador parado para fila '{queue_name}'")
    
    def stop_all_processors(self) -> None:
        """Parar todos os processadores"""
        for queue_name in list(self.processors.keys()):
            self.stop_processor(queue_name)

class QueueProcessor:
    """Processador automático de filas"""
    
    def __init__(self, queue_name: str, queue_manager: QueueManager, 
                 processor_func: Callable, workers: int = 1, check_interval: int = 5):
        self.queue_name = queue_name
        self.queue_manager = queue_manager
        self.processor_func = processor_func
        self.workers = workers
        self.check_interval = check_interval
        
        self.logger = logging.getLogger(f"queue_processor.{queue_name}")
        self.is_running = False
        self.threads: List[threading.Thread] = []
    
    def start(self) -> None:
        """Iniciar processamento"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Criar threads de workers
        for i in range(self.workers):
            thread = threading.Thread(
                target=self._worker_loop,
                name=f"QueueWorker-{self.queue_name}-{i}",
                daemon=True
            )
            thread.start()
            self.threads.append(thread)
        
        self.logger.info(f"Processador iniciado com {self.workers} workers")
    
    def stop(self) -> None:
        """Parar processamento"""
        if not self.is_running:
            return
        
        self.is_running = False
        
        # Aguardar threads terminarem
        for thread in self.threads:
            thread.join(timeout=10)
        
        self.threads.clear()
        self.logger.info("Processador parado")
    
    def _worker_loop(self) -> None:
        """Loop principal do worker"""
        worker_name = threading.current_thread().name
        
        while self.is_running:
            try:
                # Obter próximo item
                item = self.queue_manager.get_next_item(self.queue_name)
                
                if item:
                    self.logger.info(f"[{worker_name}] Processando item: {item.id}")
                    
                    try:
                        # Processar item
                        result = self.processor_func(item)
                        
                        # Marcar como concluído
                        self.queue_manager.complete_item(item)
                        
                        self.logger.info(f"[{worker_name}] Item processado: {item.id}")
                    
                    except Exception as e:
                        error_msg = f"Erro no processamento: {str(e)}"
                        self.logger.error(f"[{worker_name}] {error_msg}")
                        
                        # Marcar como falhado
                        self.queue_manager.fail_item(item, error_msg)
                
                else:
                    # Nenhum item disponível, aguardar
                    time.sleep(self.check_interval)
            
            except Exception as e:
                self.logger.error(f"[{worker_name}] Erro no worker: {str(e)}")
                time.sleep(self.check_interval)

# Função de conveniência para criar queue manager
def create_queue_manager(db_path: str = "data/queues.db") -> QueueManager:
    """Criar queue manager com store SQLite"""
    store = SQLiteQueueStore(db_path)
    return QueueManager(store)