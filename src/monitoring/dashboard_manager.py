"""
Dashboard Manager - Sistema de métricas e monitoring em tempo real
Arquivo: src/monitoring/dashboard_manager.py
"""

import time
import logging
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from collections import deque, defaultdict
import json
import psutil
import sqlite3
from pathlib import Path

# ==================== METRICS MODELS ====================

@dataclass
class MetricPoint:
    """Ponto de métrica com timestamp"""
    timestamp: datetime
    value: float
    tags: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "value": self.value,
            "tags": self.tags
        }

@dataclass
class ExecutionMetrics:
    """Métricas de execução de workflow"""
    workflow_id: str
    execution_id: str
    status: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: float = 0.0
    activities_total: int = 0
    activities_completed: int = 0
    activities_failed: int = 0
    error_message: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "workflow_id": self.workflow_id,
            "execution_id": self.execution_id,
            "status": self.status,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_ms": self.duration_ms,
            "activities_total": self.activities_total,
            "activities_completed": self.activities_completed,
            "activities_failed": self.activities_failed,
            "error_message": self.error_message
        }

@dataclass
class SystemMetrics:
    """Métricas do sistema"""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    disk_usage_percent: float
    active_threads: int
    active_executions: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "cpu_percent": self.cpu_percent,
            "memory_percent": self.memory_percent,
            "memory_used_mb": self.memory_used_mb,
            "disk_usage_percent": self.disk_usage_percent,
            "active_threads": self.active_threads,
            "active_executions": self.active_executions
        }

# ==================== METRICS COLLECTOR ====================

class MetricsCollector:
    """Coletor de métricas do sistema e aplicação"""
    
    def __init__(self, retention_hours: int = 24):
        self.retention_hours = retention_hours
        self.logger = logging.getLogger("metrics_collector")
        
        # Armazenamento em memória com deque (FIFO)
        self.max_points = retention_hours * 60 * 6  # 6 pontos por minuto
        
        # === Métricas de sistema ===
        self.cpu_metrics: deque = deque(maxlen=self.max_points)
        self.memory_metrics: deque = deque(maxlen=self.max_points)
        self.disk_metrics: deque = deque(maxlen=self.max_points)
        
        # === Métricas de aplicação ===
        self.execution_metrics: Dict[str, ExecutionMetrics] = {}
        self.workflow_counters: Dict[str, Dict[str, int]] = defaultdict(lambda: {
            "total": 0, "success": 0, "failed": 0, "running": 0
        })
        
        # === Métricas customizadas ===
        self.custom_metrics: Dict[str, deque] = {}
        
        # === Controle de coleta ===
        self.collection_thread: Optional[threading.Thread] = None
        self.is_collecting = False
        self.collection_interval = 10  # segundos
        
        self.logger.info("📊 Metrics Collector inicializado")
        self.logger.info(f"⏰ Retenção: {retention_hours}h ({self.max_points} pontos máx)")
    
    def start_collection(self):
        """Iniciar coleta automática de métricas"""
        if self.is_collecting:
            self.logger.warning("⚠️ Coleta já está em execução")
            return
        
        self.is_collecting = True
        self.collection_thread = threading.Thread(target=self._collection_loop, daemon=True)
        self.collection_thread.start()
        
        self.logger.info(f"🚀 Coleta de métricas iniciada (intervalo: {self.collection_interval}s)")
    
    def stop_collection(self):
        """Parar coleta automática"""
        if not self.is_collecting:
            return
        
        self.is_collecting = False
        
        if self.collection_thread and self.collection_thread.is_alive():
            self.collection_thread.join(timeout=5)
        
        self.logger.info("⏹️ Coleta de métricas parada")
    
    def _collection_loop(self):
        """Loop principal de coleta"""
        
        self.logger.debug("🔄 Loop de coleta iniciado")
        
        while self.is_collecting:
            try:
                self._collect_system_metrics()
                time.sleep(self.collection_interval)
            
            except Exception as e:
                self.logger.error(f"❌ Erro na coleta: {e}")
                time.sleep(self.collection_interval)
    
    def _collect_system_metrics(self):
        """Coletar métricas do sistema"""
        
        timestamp = datetime.now()
        
        try:
            # === CPU ===
            cpu_percent = psutil.cpu_percent(interval=None)
            self.cpu_metrics.append(MetricPoint(timestamp, cpu_percent))
            
            # === Memória ===
            memory = psutil.virtual_memory()
            self.memory_metrics.append(MetricPoint(timestamp, memory.percent))
            
            # === Disco ===
            disk = psutil.disk_usage('/')
            self.disk_metrics.append(MetricPoint(timestamp, disk.percent))
            
            # === Threads ===
            thread_count = threading.active_count()
            
            self.logger.debug(f"📊 Métricas coletadas: CPU={cpu_percent:.1f}%, MEM={memory.percent:.1f}%, DISK={disk.percent:.1f}%")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao coletar métricas do sistema: {e}")
    
    def record_execution_start(self, execution_id: str, workflow_id: str, activities_count: int):
        """Registrar início de execução"""
        
        metrics = ExecutionMetrics(
            workflow_id=workflow_id,
            execution_id=execution_id,
            status="running",
            start_time=datetime.now(),
            activities_total=activities_count
        )
        
        self.execution_metrics[execution_id] = metrics
        self.workflow_counters[workflow_id]["total"] += 1
        self.workflow_counters[workflow_id]["running"] += 1
        
        self.logger.debug(f"📈 Execução registrada: {execution_id}")
    
    def record_execution_end(self, execution_id: str, status: str, activities_completed: int, 
                           activities_failed: int, error_message: str = ""):
        """Registrar fim de execução"""
        
        if execution_id not in self.execution_metrics:
            self.logger.warning(f"⚠️ Execução não encontrada: {execution_id}")
            return
        
        metrics = self.execution_metrics[execution_id]
        metrics.status = status
        metrics.end_time = datetime.now()
        metrics.duration_ms = (metrics.end_time - metrics.start_time).total_seconds() * 1000
        metrics.activities_completed = activities_completed
        metrics.activities_failed = activities_failed
        metrics.error_message = error_message
        
        # Atualizar contadores
        workflow_id = metrics.workflow_id
        self.workflow_counters[workflow_id]["running"] -= 1
        
        if status == "completed":
            self.workflow_counters[workflow_id]["success"] += 1
        else:
            self.workflow_counters[workflow_id]["failed"] += 1
        
        self.logger.debug(f"📉 Execução finalizada: {execution_id} ({status}, {metrics.duration_ms:.0f}ms)")
    
    def record_custom_metric(self, metric_name: str, value: float, tags: Dict[str, str] = None):
        """Registrar métrica customizada"""
        
        if metric_name not in self.custom_metrics:
            self.custom_metrics[metric_name] = deque(maxlen=self.max_points)
        
        point = MetricPoint(datetime.now(), value, tags or {})
        self.custom_metrics[metric_name].append(point)
        
        self.logger.debug(f"📊 Métrica customizada: {metric_name} = {value}")
    
    def get_system_metrics_summary(self) -> Dict[str, Any]:
        """Obter resumo das métricas de sistema"""
        
        current_time = datetime.now()
        
        def _get_recent_avg(metrics: deque, minutes: int = 5) -> float:
            cutoff = current_time - timedelta(minutes=minutes)
            recent = [p.value for p in metrics if p.timestamp >= cutoff]
            return sum(recent) / len(recent) if recent else 0.0
        
        return {
            "cpu_percent_avg": _get_recent_avg(self.cpu_metrics),
            "memory_percent_avg": _get_recent_avg(self.memory_metrics),
            "disk_percent_avg": _get_recent_avg(self.disk_metrics),
            "cpu_current": self.cpu_metrics[-1].value if self.cpu_metrics else 0,
            "memory_current": self.memory_metrics[-1].value if self.memory_metrics else 0,
            "disk_current": self.disk_metrics[-1].value if self.disk_metrics else 0,
            "points_collected": len(self.cpu_metrics),
            "collection_active": self.is_collecting
        }
    
    def get_execution_metrics_summary(self) -> Dict[str, Any]:
        """Obter resumo das métricas de execução"""
        
        # === Estatísticas recentes (últimas 24h) ===
        cutoff = datetime.now() - timedelta(hours=24)
        recent_executions = [
            m for m in self.execution_metrics.values() 
            if m.start_time >= cutoff
        ]
        
        total_recent = len(recent_executions)
        completed_recent = len([m for m in recent_executions if m.status == "completed"])
        failed_recent = len([m for m in recent_executions if m.status == "failed"])
        running_recent = len([m for m in recent_executions if m.status == "running"])
        
        # === Duração média ===
        completed_with_duration = [m for m in recent_executions if m.status == "completed" and m.duration_ms > 0]
        avg_duration = sum(m.duration_ms for m in completed_with_duration) / len(completed_with_duration) if completed_with_duration else 0
        
        # === Taxa de sucesso ===
        success_rate = (completed_recent / max(total_recent - running_recent, 1)) * 100
        
        return {
            "executions_24h": total_recent,
            "completed_24h": completed_recent,
            "failed_24h": failed_recent,
            "running_now": running_recent,
            "success_rate_percent": success_rate,
            "avg_duration_ms": avg_duration,
            "workflow_counters": dict(self.workflow_counters)
        }
    
    def get_metrics_for_timerange(self, metric_name: str, hours: int = 1) -> List[Dict[str, Any]]:
        """Obter métricas para um período específico"""
        
        cutoff = datetime.now() - timedelta(hours=hours)
        
        if metric_name == "cpu":
            metrics = self.cpu_metrics
        elif metric_name == "memory":
            metrics = self.memory_metrics
        elif metric_name == "disk":
            metrics = self.disk_metrics
        elif metric_name in self.custom_metrics:
            metrics = self.custom_metrics[metric_name]
        else:
            return []
        
        return [
            point.to_dict() for point in metrics
            if point.timestamp >= cutoff
        ]

# ==================== ALERT SYSTEM ====================

@dataclass
class AlertRule:
    """Regra de alerta"""
    name: str
    metric_name: str
    condition: str  # "greater", "less", "equal"
    threshold: float
    enabled: bool = True
    notification_cooldown: int = 300  # segundos
    last_triggered: Optional[datetime] = None
    
    def check_condition(self, value: float) -> bool:
        """Verificar se condição é atendida"""
        if self.condition == "greater":
            return value > self.threshold
        elif self.condition == "less":
            return value < self.threshold
        elif self.condition == "equal":
            return abs(value - self.threshold) < 0.01
        return False

class AlertManager:
    """Gerenciador de alertas e notificações"""
    
    def __init__(self):
        self.logger = logging.getLogger("alert_manager")
        self.rules: Dict[str, AlertRule] = {}
        self.alert_callbacks: List[Callable] = []
        
        # Histórico de alertas
        self.alert_history: List[Dict[str, Any]] = []
        
        self.logger.info("🚨 Alert Manager inicializado")
    
    def add_rule(self, rule: AlertRule):
        """Adicionar regra de alerta"""
        self.rules[rule.name] = rule
        self.logger.info(f"📋 Regra de alerta adicionada: {rule.name}")
    
    def remove_rule(self, rule_name: str) -> bool:
        """Remover regra de alerta"""
        if rule_name in self.rules:
            del self.rules[rule_name]
            self.logger.info(f"🗑️ Regra de alerta removida: {rule_name}")
            return True
        return False
    
    def add_callback(self, callback: Callable):
        """Adicionar callback de notificação"""
        self.alert_callbacks.append(callback)
        self.logger.debug(f"📞 Callback de alerta adicionado")
    
    def check_alerts(self, metrics: Dict[str, float]):
        """Verificar alertas para métricas fornecidas"""
        
        current_time = datetime.now()
        
        for rule_name, rule in self.rules.items():
            if not rule.enabled:
                continue
            
            metric_value = metrics.get(rule.metric_name)
            if metric_value is None:
                continue
            
            # Verificar condição
            if rule.check_condition(metric_value):
                
                # Verificar cooldown
                if (rule.last_triggered and 
                    (current_time - rule.last_triggered).total_seconds() < rule.notification_cooldown):
                    continue
                
                # Disparar alerta
                self._trigger_alert(rule, metric_value, current_time)
                rule.last_triggered = current_time
    
    def _trigger_alert(self, rule: AlertRule, value: float, timestamp: datetime):
        """Disparar alerta"""
        
        alert_data = {
            "rule_name": rule.name,
            "metric_name": rule.metric_name,
            "value": value,
            "threshold": rule.threshold,
            "condition": rule.condition,
            "timestamp": timestamp.isoformat(),
            "severity": self._determine_severity(rule, value)
        }
        
        # Adicionar ao histórico
        self.alert_history.append(alert_data)
        
        # Log do alerta
        severity = alert_data["severity"]
        self.logger.warning(f"🚨 [{severity}] ALERTA: {rule.name} - {rule.metric_name} = {value} ({rule.condition} {rule.threshold})")
        
        # Executar callbacks
        for callback in self.alert_callbacks:
            try:
                callback(alert_data)
            except Exception as e:
                self.logger.error(f"❌ Erro no callback de alerta: {e}")
    
    def _determine_severity(self, rule: AlertRule, value: float) -> str:
        """Determinar severidade do alerta"""
        
        # Lógica simples baseada na diferença do threshold
        diff = abs(value - rule.threshold) / rule.threshold * 100
        
        if diff > 50:
            return "CRITICAL"
        elif diff > 20:
            return "HIGH"
        elif diff > 10:
            return "MEDIUM"
        else:
            return "LOW"
    
    def get_active_alerts(self, hours: int = 1) -> List[Dict[str, Any]]:
        """Obter alertas ativos nas últimas horas"""
        
        cutoff = datetime.now() - timedelta(hours=hours)
        
        return [
            alert for alert in self.alert_history
            if datetime.fromisoformat(alert["timestamp"]) >= cutoff
        ]

# ==================== DASHBOARD MANAGER ====================

class DashboardManager:
    """Gerenciador principal do dashboard de monitoring"""
    
    def __init__(self, db_path: str = "data/monitoring/dashboard.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.logger = logging.getLogger("dashboard_manager")
        
        # === Componentes ===
        self.metrics_collector = MetricsCollector()
        self.alert_manager = AlertManager()
        
        # === Database para persistência ===
        self.init_database()
        
        # === Configurar alertas padrão ===
        self.setup_default_alerts()
        
        self.logger.info("📊 Dashboard Manager inicializado")
    
    def init_database(self):
        """Inicializar database SQLite"""
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Tabela de métricas históricas
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS metrics_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        metric_name TEXT NOT NULL,
                        value REAL NOT NULL,
                        tags TEXT,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Tabela de execuções
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS execution_history (
                        execution_id TEXT PRIMARY KEY,
                        workflow_id TEXT NOT NULL,
                        status TEXT NOT NULL,
                        start_time TEXT NOT NULL,
                        end_time TEXT,
                        duration_ms REAL,
                        activities_total INTEGER,
                        activities_completed INTEGER,
                        activities_failed INTEGER,
                        error_message TEXT,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Tabela de alertas
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS alert_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        rule_name TEXT NOT NULL,
                        metric_name TEXT NOT NULL,
                        value REAL NOT NULL,
                        threshold REAL NOT NULL,
                        condition TEXT NOT NULL,
                        severity TEXT NOT NULL,
                        timestamp TEXT NOT NULL,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Índices para performance
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON metrics_history(timestamp)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_executions_start_time ON execution_history(start_time)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alert_history(timestamp)")
                
                conn.commit()
                
                self.logger.info("✅ Database inicializado")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao inicializar database: {e}")
            raise
    
    def setup_default_alerts(self):
        """Configurar alertas padrão do sistema"""
        
        default_rules = [
            AlertRule("high_cpu", "cpu_percent", "greater", 80.0),
            AlertRule("high_memory", "memory_percent", "greater", 85.0),
            AlertRule("high_disk", "disk_percent", "greater", 90.0),
            AlertRule("execution_failure_rate", "failure_rate", "greater", 50.0),
        ]
        
        for rule in default_rules:
            self.alert_manager.add_rule(rule)
        
        # Callback para salvar alertas no database
        self.alert_manager.add_callback(self._save_alert_to_db)
        
        self.logger.info(f"⚙️ {len(default_rules)} regras de alerta padrão configuradas")
    
    def start_monitoring(self):
        """Iniciar monitoring completo"""
        
        self.logger.info("🚀 Iniciando monitoring...")
        
        # Iniciar coleta de métricas
        self.metrics_collector.start_collection()
        
        # Thread para verificação periódica de alertas
        self.alert_thread = threading.Thread(target=self._alert_check_loop, daemon=True)
        self.alert_thread.start()
        
        self.logger.info("✅ Monitoring iniciado")
    
    def stop_monitoring(self):
        """Parar monitoring"""
        
        self.logger.info("⏹️ Parando monitoring...")
        
        # Parar coleta
        self.metrics_collector.stop_collection()
        
        # Salvar métricas finais no database
        self._persist_metrics()
        
        self.logger.info("✅ Monitoring parado")
    
    def _alert_check_loop(self):
        """Loop de verificação de alertas"""
        
        self.logger.debug("🔄 Loop de alertas iniciado")
        
        while self.metrics_collector.is_collecting:
            try:
                # Obter métricas atuais
                system_metrics = self.metrics_collector.get_system_metrics_summary()
                execution_metrics = self.metrics_collector.get_execution_metrics_summary()
                
                # Combinar métricas
                current_metrics = {
                    "cpu_percent": system_metrics.get("cpu_current", 0),
                    "memory_percent": system_metrics.get("memory_current", 0),
                    "disk_percent": system_metrics.get("disk_current", 0),
                    "failure_rate": 100 - execution_metrics.get("success_rate_percent", 100)
                }
                
                # Verificar alertas
                self.alert_manager.check_alerts(current_metrics)
                
                time.sleep(60)  # Verificar a cada minuto
            
            except Exception as e:
                self.logger.error(f"❌ Erro no loop de alertas: {e}")
                time.sleep(60)
    
    def _save_alert_to_db(self, alert_data: Dict[str, Any]):
        """Salvar alerta no database"""
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT INTO alert_history 
                    (rule_name, metric_name, value, threshold, condition, severity, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    alert_data["rule_name"],
                    alert_data["metric_name"], 
                    alert_data["value"],
                    alert_data["threshold"],
                    alert_data["condition"],
                    alert_data["severity"],
                    alert_data["timestamp"]
                ))
                
                conn.commit()
                
                self.logger.debug("💾 Alerta salvo no database")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar alerta: {e}")
    
    def _persist_metrics(self):
        """Persistir métricas no database"""
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # === Métricas de sistema ===
                for metric_name, metrics in [
                    ("cpu_percent", self.metrics_collector.cpu_metrics),
                    ("memory_percent", self.metrics_collector.memory_metrics),
                    ("disk_percent", self.metrics_collector.disk_metrics)
                ]:
                    for point in list(metrics):
                        cursor.execute("""
                            INSERT INTO metrics_history (timestamp, metric_name, value, tags)
                            VALUES (?, ?, ?, ?)
                        """, (
                            point.timestamp.isoformat(),
                            metric_name,
                            point.value,
                            json.dumps(point.tags)
                        ))
                
                # === Execuções ===
                for execution in self.metrics_collector.execution_metrics.values():
                    cursor.execute("""
                        INSERT OR REPLACE INTO execution_history
                        (execution_id, workflow_id, status, start_time, end_time, 
                         duration_ms, activities_total, activities_completed, activities_failed, error_message)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        execution.execution_id,
                        execution.workflow_id,
                        execution.status,
                        execution.start_time.isoformat(),
                        execution.end_time.isoformat() if execution.end_time else None,
                        execution.duration_ms,
                        execution.activities_total,
                        execution.activities_completed,
                        execution.activities_failed,
                        execution.error_message
                    ))
                
                conn.commit()
                self.logger.info("💾 Métricas persistidas no database")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao persistir métricas: {e}")
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Obter dados completos do dashboard"""
        
        system_metrics = self.metrics_collector.get_system_metrics_summary()
        execution_metrics = self.metrics_collector.get_execution_metrics_summary()
        active_alerts = self.alert_manager.get_active_alerts(hours=24)
        
        return {
            "system": system_metrics,
            "executions": execution_metrics,
            "alerts": {
                "active_count": len(active_alerts),
                "recent_alerts": active_alerts[:10],  # Últimos 10
                "rules_count": len(self.alert_manager.rules)
            },
            "monitoring": {
                "is_active": self.metrics_collector.is_collecting,
                "collection_interval": self.metrics_collector.collection_interval,
                "retention_hours": self.metrics_collector.retention_hours
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def get_historical_data(self, metric_name: str, hours: int = 24) -> List[Dict[str, Any]]:
        """Obter dados históricos do database"""
        
        try:
            cutoff = (datetime.now() - timedelta(hours=hours)).isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT timestamp, value, tags
                    FROM metrics_history
                    WHERE metric_name = ? AND timestamp >= ?
                    ORDER BY timestamp ASC
                """, (metric_name, cutoff))
                
                results = []
                for row in cursor.fetchall():
                    results.append({
                        "timestamp": row[0],
                        "value": row[1],
                        "tags": json.loads(row[2]) if row[2] else {}
                    })
                
                return results
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao obter dados históricos: {e}")
            return []
    
    def export_metrics_report(self, output_path: str, hours: int = 24) -> str:
        """Exportar relatório de métricas"""
        
        try:
            cutoff = datetime.now() - timedelta(hours=hours)
            
            report_data = {
                "report_info": {
                    "generated_at": datetime.now().isoformat(),
                    "period_hours": hours,
                    "period_start": cutoff.isoformat()
                },
                "system_metrics": self.metrics_collector.get_system_metrics_summary(),
                "execution_metrics": self.metrics_collector.get_execution_metrics_summary(),
                "alert_summary": {
                    "total_alerts": len(self.alert_manager.alert_history),
                    "recent_alerts": self.alert_manager.get_active_alerts(hours),
                    "active_rules": len(self.alert_manager.rules)
                }
            }
            
            # Adicionar dados históricos
            for metric in ["cpu_percent", "memory_percent", "disk_percent"]:
                report_data[f"{metric}_history"] = self.get_historical_data(metric, hours)
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"📄 Relatório exportado: {output_path}")
            return str(output_path)
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao exportar relatório: {e}")
            raise

# ==================== FACTORY FUNCTION ====================

def create_dashboard_manager(db_path: str = "data/monitoring/dashboard.db") -> DashboardManager:
    """Criar gerenciador de dashboard configurado"""
    
    manager = DashboardManager(db_path)
    
    # Iniciar monitoring por padrão
    manager.start_monitoring()
    
    return manager