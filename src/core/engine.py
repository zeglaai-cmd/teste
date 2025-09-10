# src/core/engine.py
"""
Workflow Engine - Motor de execução atualizado com arquitetura modular

Arquivo: src/core/engine.py
"""

import asyncio
import logging
import traceback
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable, Set
from concurrent.futures import ThreadPoolExecutor, Future
from dataclasses import dataclass, field
from enum import Enum
from contextlib import contextmanager
import json
import uuid

from src.core.models import (
    WorkflowModel, ActivityModel, JobStatus, ActivityStatus, ActivityType,
    JobExecutionModel, VariableType
)

# ==================== EXECUTION CONTEXT ====================

class ExecutionStatus(Enum):
    """Status de execução de atividade"""
    NOT_STARTED = "not_started"
    RUNNING = "running" 
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"

@dataclass
class ActivityResult:
    """Resultado da execução de uma atividade"""
    activity_id: str
    activity_name: str
    activity_type: str
    status: ExecutionStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_ms: float = 0.0
    output: Dict[str, Any] = field(default_factory=dict)
    error_message: str = ""
    retry_count: int = 0
    timeout_occurred: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Converter para dicionário"""
        return {
            "activity_id": self.activity_id,
            "activity_name": self.activity_name,
            "activity_type": self.activity_type,
            "status": self.status.value,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_ms": self.duration_ms,
            "error_message": self.error_message,
            "retry_count": self.retry_count,
            "timeout_occurred": self.timeout_occurred,
            "output_size": len(str(self.output)) if self.output else 0
        }

@dataclass
class ExecutionEvent:
    """Evento de execução"""
    timestamp: datetime
    event_type: str  # variable_changed, activity_started, activity_completed, error_occurred, etc.
    activity_id: Optional[str] = None
    data: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp.isoformat(),
            "event_type": self.event_type,
            "activity_id": self.activity_id,
            "data": self.data
        }

class WorkflowExecutionContext:
    """Contexto completo de execução de workflow - Thread-safe"""
    
    def __init__(self, workflow: WorkflowModel, execution_id: str, input_variables: Dict[str, Any] = None):
        self.workflow = workflow
        self.execution_id = execution_id
        self.logger = logging.getLogger(f"execution.{execution_id[:8]}")
        
        # Thread safety
        self._lock = threading.RLock()
        
        # Estado da execução
        self.status = JobStatus.PENDING
        self.start_time = datetime.now()
        self.end_time: Optional[datetime] = None
        self.current_activity_id: Optional[str] = None
        
        # Controle de execução
        self._stop_requested = threading.Event()
        self._pause_requested = threading.Event()
        self.debug_mode = False
        
        # Variáveis e contexto
        with self._lock:
            self.variables: Dict[str, Any] = {}
            self.input_variables = input_variables or {}
            self.output_variables: Dict[str, Any] = {}
            
            # Resultados e eventos
            self.activity_results: Dict[str, ActivityResult] = {}
            self.execution_path: List[str] = []
            self.events: List[ExecutionEvent] = []
            self.logs: List[Dict[str, Any]] = []
        
        # Inicializar contexto
        self._initialize_context()
    
    def _initialize_context(self):
        """Inicializar contexto de execução"""
        self.logger.info(f"🚀 Inicializando execução: {self.workflow.name}")
        
        with self._lock:
            # Carregar variáveis do workflow
            for variable in self.workflow.variables:
                self.variables[variable.name] = variable.value
                self.logger.debug(f"📋 Variável carregada: {variable.name}")
            
            # Sobrescrever com variáveis de entrada
            for name, value in self.input_variables.items():
                self.variables[name] = value
                self.logger.debug(f"📥 Variável de entrada: {name}")
            
            # Variáveis de sistema
            system_vars = {
                "__execution_id__": self.execution_id,
                "__workflow_name__": self.workflow.name,
                "__workflow_id__": self.workflow.id,
                "__start_time__": self.start_time.isoformat(),
                "__current_user__": "system",
                "__temp_dir__": "data/temp",
                "__debug_mode__": self.debug_mode
            }
            self.variables.update(system_vars)
        
        self.add_event("execution_initialized", {
            "workflow_id": self.workflow.id,
            "workflow_name": self.workflow.name,
            "input_variables_count": len(self.input_variables),
            "total_activities": len(self.workflow.activities)
        })
        
        self.log("Contexto de execução inicializado", "INFO")
    
    def get_variable(self, name: str, default: Any = None) -> Any:
        """Obter variável thread-safe"""
        with self._lock:
            value = self.variables.get(name, default)
            self.logger.debug(f"📖 Lendo variável '{name}': {type(value).__name__}")
            return value
    
    def set_variable(self, name: str, value: Any):
        """Definir variável thread-safe"""
        with self._lock:
            old_value = self.variables.get(name)
            self.variables[name] = value
            
            # Log da mudança
            if old_value != value:
                self.logger.debug(f"📝 Variável '{name}' alterada")
                self.add_event("variable_changed", {
                    "variable_name": name,
                    "old_value": str(old_value)[:100] if old_value else None,
                    "new_value": str(value)[:100] if value else None,
                    "value_type": type(value).__name__
                })
            
    def log(self, message: str, level: str = "INFO"):
        """Adicionar log thread-safe"""
        timestamp = datetime.now()
        
        with self._lock:
            log_entry = {
                "timestamp": timestamp.isoformat(),
                "level": level,
                "message": message,
                "activity_id": self.current_activity_id,
                "execution_id": self.execution_id
            }
            self.logs.append(log_entry)
        
        # Log no sistema
        getattr(self.logger, level.lower(), self.logger.info)(message)
    
    def add_event(self, event_type: str, data: Dict[str, Any]):
        """Adicionar evento thread-safe"""
        with self._lock:
            event = ExecutionEvent(
                timestamp=datetime.now(),
                event_type=event_type,
                activity_id=self.current_activity_id,
                data=data
            )
            self.events.append(event)
    
    def resolve_variable_references(self, text: str) -> str:
        """Resolver referências de variáveis ${variable_name}"""
        if not isinstance(text, str):
            return text
            
        import re
        pattern = r'\$\{([^}]+)\}'
        
        def replace_var(match):
            var_name = match.group(1)
            value = self.get_variable(var_name, match.group(0))
            return str(value)
        
        resolved = re.sub(pattern, replace_var, text)
        
        if resolved != text:
            self.logger.debug(f"🔗 Variáveis resolvidas em: {text[:50]}...")
            
        return resolved
    
    def start_activity(self, activity: ActivityModel):
        """Marcar início de execução de atividade"""
        with self._lock:
            self.current_activity_id = activity.id
            self.execution_path.append(activity.id)
            
            result = ActivityResult(
                activity_id=activity.id,
                activity_name=activity.name,
                activity_type=activity.type.value,
                status=ExecutionStatus.RUNNING,
                start_time=datetime.now()
            )
            self.activity_results[activity.id] = result
        
        self.log(f"▶️ Iniciando: {activity.name} ({activity.type.value})")
        self.add_event("activity_started", {
            "activity_id": activity.id,
            "activity_name": activity.name,
            "activity_type": activity.type.value
        })
    
    def complete_activity(self, activity_id: str, output: Dict[str, Any] = None):
        """Marcar conclusão de atividade"""
        with self._lock:
            if activity_id in self.activity_results:
                result = self.activity_results[activity_id]
                result.status = ExecutionStatus.COMPLETED
                result.end_time = datetime.now()
                result.output = output or {}
                result.duration_ms = (result.end_time - result.start_time).total_seconds() * 1000
        
        activity = self.workflow.get_activity(activity_id)
        activity_name = activity.name if activity else activity_id
        
        self.log(f"✅ Concluída: {activity_name} ({result.duration_ms:.1f}ms)")
        self.add_event("activity_completed", {
            "activity_id": activity_id,
            "duration_ms": result.duration_ms,
            "output_size": len(str(output)) if output else 0
        })
    
    def fail_activity(self, activity_id: str, error: str, retry_count: int = 0):
        """Marcar falha de atividade"""
        with self._lock:
            if activity_id in self.activity_results:
                result = self.activity_results[activity_id]
                result.status = ExecutionStatus.FAILED
                result.end_time = datetime.now()
                result.error_message = error
                result.retry_count = retry_count
                result.duration_ms = (result.end_time - result.start_time).total_seconds() * 1000
        
        activity = self.workflow.get_activity(activity_id)
        activity_name = activity.name if activity else activity_id
        
        self.log(f"❌ Falhou: {activity_name} - {error}", "ERROR")
        self.add_event("activity_failed", {
            "activity_id": activity_id,
            "error_message": error,
            "retry_count": retry_count
        })
    
    def request_stop(self):
        """Solicitar parada da execução"""
        self._stop_requested.set()
        self.log("⏹️ Parada solicitada", "WARNING")
    
    def request_pause(self):
        """Solicitar pausa da execução"""
        self._pause_requested.set()
        self.log("⏸️ Pausa solicitada", "WARNING")
    
    def resume(self):
        """Retomar execução"""
        self._pause_requested.clear()
        self.log("▶️ Execução retomada", "INFO")
    
    def is_stop_requested(self) -> bool:
        """Verificar se parada foi solicitada"""
        return self._stop_requested.is_set()
    
    def is_pause_requested(self) -> bool:
        """Verificar se pausa foi solicitada"""
        return self._pause_requested.is_set()
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Obter resumo da execução"""
        with self._lock:
            total_activities = len(self.activity_results)
            completed = len([r for r in self.activity_results.values() 
                           if r.status == ExecutionStatus.COMPLETED])
            failed = len([r for r in self.activity_results.values() 
                        if r.status == ExecutionStatus.FAILED])
            
            duration_ms = 0.0
            if self.end_time:
                duration_ms = (self.end_time - self.start_time).total_seconds() * 1000
            elif self.status == JobStatus.RUNNING:
                duration_ms = (datetime.now() - self.start_time).total_seconds() * 1000
            
            return {
                "execution_id": self.execution_id,
                "workflow_name": self.workflow.name,
                "workflow_id": self.workflow.id,
                "status": self.status.value,
                "start_time": self.start_time.isoformat(),
                "end_time": self.end_time.isoformat() if self.end_time else None,
                "duration_ms": duration_ms,
                "total_activities": total_activities,
                "completed_activities": completed,
                "failed_activities": failed,
                "success_rate": (completed / max(total_activities, 1)) * 100,
                "current_activity": self.current_activity_id,
                "execution_path_length": len(self.execution_path),
                "variable_count": len(self.variables),
                "log_count": len(self.logs),
                "event_count": len(self.events)
            }

# ==================== ACTIVITY REGISTRY ====================

class ActivityRegistry:
    """Registro thread-safe de atividades disponíveis"""
    
    def __init__(self):
        self.activities: Dict[str, Callable] = {}
        self.logger = logging.getLogger("activity_registry")
        self._lock = threading.RLock()
    
    def register(self, activity_type: str, function: Callable, override: bool = False):
        """Registrar função de execução para tipo de atividade"""
        with self._lock:
            if not override and activity_type in self.activities:
                self.logger.warning(f"⚠️ Tipo já registrado (ignorando): {activity_type}")
                return
            
            self.activities[activity_type] = function
            self.logger.debug(f"✅ Atividade registrada: {activity_type}")
    
    def unregister(self, activity_type: str):
        """Desregistrar tipo de atividade"""
        with self._lock:
            if activity_type in self.activities:
                del self.activities[activity_type]
                self.logger.debug(f"🗑️ Atividade desregistrada: {activity_type}")
    
    def get_executor(self, activity_type: str) -> Optional[Callable]:
        """Obter função executora thread-safe"""
        with self._lock:
            executor = self.activities.get(activity_type)
            if not executor:
                # Tentar variações do nome
                normalized = activity_type.lower().replace('-', '_').replace(' ', '_')
                executor = self.activities.get(normalized)
            
            if not executor:
                self.logger.warning(f"⚠️ Executor não encontrado: {activity_type}")
            
            return executor
    
    def list_activities(self) -> List[str]:
        """Listar todos os tipos registrados"""
        with self._lock:
            return list(self.activities.keys())
    
    def get_activity_count(self) -> int:
        """Obter número de atividades registradas"""
        with self._lock:
            return len(self.activities)

# ==================== WORKFLOW ENGINE ====================

class WorkflowEngine:
    """Motor principal de execução de workflows - Thread-safe"""
    
    def __init__(self, max_workers: int = 4, enable_metrics: bool = True):
        self.max_workers = max_workers
        self.enable_metrics = enable_metrics
        self.logger = logging.getLogger("workflow_engine")
        
        # Thread safety
        self._lock = threading.RLock()
        
        # Componentes
        self.activity_registry = ActivityRegistry()
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        
        # Estado
        with self._lock:
            self.active_executions: Dict[str, WorkflowExecutionContext] = {}
            self.execution_history: List[Dict[str, Any]] = []
        
        # Estatísticas
        self.total_executions = 0
        self.successful_executions = 0
        self.failed_executions = 0
        self.cancelled_executions = 0
        
        # Callbacks
        self.on_execution_started: Optional[Callable] = None
        self.on_execution_completed: Optional[Callable] = None
        self.on_execution_failed: Optional[Callable] = None
        self.on_activity_completed: Optional[Callable] = None
        
        # Auto-registro de atividades básicas
        self._register_basic_activities()
        
        self.logger.info(f"🚀 Workflow Engine inicializado: {max_workers} workers")
    
    def _register_basic_activities(self):
        """Registrar atividades básicas automaticamente"""
        try:
            # Log activity
            def log_activity(context: WorkflowExecutionContext, parameters: Dict[str, Any]):
                message = parameters.get('message', 'Log message')
                level = parameters.get('level', 'INFO').upper()
                
                resolved_message = context.resolve_variable_references(str(message))
                context.log(resolved_message, level)
                
                return {'message': resolved_message, 'level': level}
            
            # Delay activity  
            def delay_activity(context: WorkflowExecutionContext, parameters: Dict[str, Any]):
                duration = float(parameters.get('duration', 1))
                unit = parameters.get('unit', 'seconds')
                
                # Converter para segundos
                if unit == 'minutes':
                    duration *= 60
                elif unit == 'milliseconds':
                    duration /= 1000
                
                context.log(f"⏱️ Aguardando {duration} segundos...")
                
                # Sleep com verificação de parada
                start_time = time.time()
                while time.time() - start_time < duration:
                    if context.is_stop_requested():
                        context.log("⏹️ Delay interrompido")
                        break
                    time.sleep(0.1)
                
                actual_duration = time.time() - start_time
                return {'duration': actual_duration, 'unit': 'seconds'}
            
            # Variable activities
            def set_variable_activity(context: WorkflowExecutionContext, parameters: Dict[str, Any]):
                var_name = parameters.get('variable_name', '')
                value = parameters.get('value', '')
                var_type = parameters.get('value_type', 'string')
                
                if not var_name:
                    raise ValueError("Nome da variável é obrigatório")
                
                # Resolver referências no valor
                resolved_value = context.resolve_variable_references(str(value))
                
                # Converter tipo se necessário
                if var_type == 'number':
                    try:
                        resolved_value = float(resolved_value) if '.' in resolved_value else int(resolved_value)
                    except (ValueError, TypeError):
                        raise ValueError(f"Não é possível converter '{resolved_value}' para número")
                elif var_type == 'boolean':
                    resolved_value = str(resolved_value).lower() in ['true', '1', 'yes', 'on']
                elif var_type == 'json':
                    try:
                        resolved_value = json.loads(resolved_value)
                    except json.JSONDecodeError:
                        raise ValueError(f"Valor não é um JSON válido: {resolved_value}")
                
                context.set_variable(var_name, resolved_value)
                
                return {
                    'variable_name': var_name,
                    'value': resolved_value,
                    'value_type': type(resolved_value).__name__
                }
            
            def get_variable_activity(context: WorkflowExecutionContext, parameters: Dict[str, Any]):
                var_name = parameters.get('variable_name', '')
                default_value = parameters.get('default_value', None)
                store_in_variable = parameters.get('store_in_variable', '')
                
                if not var_name:
                    raise ValueError("Nome da variável é obrigatório")
                
                value = context.get_variable(var_name, default_value)
                
                if store_in_variable and store_in_variable != var_name:
                    context.set_variable(store_in_variable, value)
                
                return {
                    'variable_name': var_name,
                    'value': value,
                    'found': var_name in context.variables,
                    'value_type': type(value).__name__
                }
            
            # Registrar atividades
            self.activity_registry.register('log', log_activity)
            self.activity_registry.register('log_message', log_activity)
            self.activity_registry.register('delay', delay_activity)
            self.activity_registry.register('set_variable', set_variable_activity)
            self.activity_registry.register('get_variable', get_variable_activity)
            
            self.logger.info("✅ Atividades básicas registradas")
            
        except Exception as e:
            self.logger.error(f"❌ Erro ao registrar atividades básicas: {e}")
    
    def execute_workflow_async(self, workflow: WorkflowModel, 
                              input_variables: Dict[str, Any] = None,
                              execution_id: str = None) -> Future[WorkflowExecutionContext]:
        """Executar workflow de forma assíncrona"""
        if not execution_id:
            execution_id = f"exec_{int(datetime.now().timestamp() * 1000)}"
        
        self.logger.info(f"🎬 Iniciando execução assíncrona: {execution_id[:8]}...")
        
        # Validar workflow
        validation_errors = workflow.validate_structure()
        if validation_errors:
            raise ValueError(f"Workflow inválido: {'; '.join(validation_errors)}")
        
        # Criar contexto
        context = WorkflowExecutionContext(workflow, execution_id, input_variables)
        
        with self._lock:
            self.active_executions[execution_id] = context
        
        # Submeter para execução
        future = self.executor.submit(self._execute_workflow, context)
        
        # Callback para limpeza
        def cleanup_callback(fut):
            with self._lock:
                if execution_id in self.active_executions:
                    # Mover para histórico antes de remover
                    context = self.active_executions[execution_id]
                    summary = context.get_execution_summary()
                    self.execution_history.append(summary)
                    
                    # Limitar histórico
                    if len(self.execution_history) > 1000:
                        self.execution_history = self.execution_history[-500:]
                    
                    del self.active_executions[execution_id]
                    
            self.logger.debug(f"🧹 Contexto limpo: {execution_id[:8]}")
        
        future.add_done_callback(cleanup_callback)
        return future
    
    def execute_workflow(self, workflow: WorkflowModel, 
                        input_variables: Dict[str, Any] = None,
                        execution_id: str = None) -> WorkflowExecutionContext:
        """Executar workflow de forma síncrona"""
        future = self.execute_workflow_async(workflow, input_variables, execution_id)
        return future.result()
    
    def _execute_workflow(self, context: WorkflowExecutionContext) -> WorkflowExecutionContext:
        """Executar workflow (método interno)"""
        try:
            self.logger.info(f"🎯 Executando: {context.workflow.name} [{context.execution_id[:8]}]")
            
            # Marcar início
            context.status = JobStatus.RUNNING
            context.start_time = datetime.now()
            context.log("🚀 Iniciando execução do workflow")
            
            self.total_executions += 1
            
            # Callback de início
            if self.on_execution_started:
                try:
                    self.on_execution_started(context)
                except Exception as e:
                    context.logger.warning(f"Erro no callback de início: {e}")
            
            # Executar atividades
            success = self._execute_activities(context)
            
            # Finalizar execução
            context.end_time = datetime.now()
            
            if success and not context.is_stop_requested():
                context.status = JobStatus.COMPLETED
                context.log("✅ Execução concluída com sucesso")
                self.successful_executions += 1
                
                if self.on_execution_completed:
                    try:
                        self.on_execution_completed(context)
                    except Exception as e:
                        context.logger.warning(f"Erro no callback de conclusão: {e}")
            
            elif context.is_stop_requested():
                context.status = JobStatus.CANCELLED
                context.log("⏹️ Execução cancelada")
                self.cancelled_executions += 1
                
            else:
                context.status = JobStatus.FAILED
                context.log("❌ Execução falhou")
                self.failed_executions += 1
                
                if self.on_execution_failed:
                    try:
                        self.on_execution_failed(context)
                    except Exception as e:
                        context.logger.warning(f"Erro no callback de falha: {e}")
            
            # Log final
            summary = context.get_execution_summary()
            duration = summary['duration_ms']
            self.logger.info(f"🏁 Workflow finalizado em {duration:.1f}ms")
            
            return context
            
        except Exception as e:
            # Erro crítico
            context.status = JobStatus.FAILED
            context.end_time = datetime.now()
            error_msg = f"Erro crítico: {str(e)}"
            context.log(error_msg, "ERROR")
            context.log(traceback.format_exc(), "DEBUG")
            
            self.logger.error(f"💥 Erro crítico: {e}")
            self.failed_executions += 1
            
            if self.on_execution_failed:
                try:
                    self.on_execution_failed(context)
                except Exception as callback_error:
                    self.logger.error(f"Erro no callback de falha: {callback_error}")
            
            return context
    
    def _execute_activities(self, context: WorkflowExecutionContext) -> bool:
        """Executar todas as atividades do workflow"""
        if not context.workflow.activities:
            context.log("⚠️ Nenhuma atividade encontrada", "WARNING")
            return True
        
        context.log(f"📋 Executando {len(context.workflow.activities)} atividades")
        
        # Para simplicidade, executar atividades em sequência
        # TODO: Implementar execução baseada em conexões
        success_count = 0
        
        for activity in context.workflow.activities:
            if context.is_stop_requested():
                context.log("⏹️ Execução interrompida")
                break
            
            # Verificar se atividade está habilitada
            if not activity.enabled:
                context.log(f"⏸️ Atividade desabilitada: {activity.name}")
                continue
            
            # Executar atividade
            if self._execute_single_activity(context, activity):
                success_count += 1
            elif not activity.continue_on_error:
                context.log(f"⏹️ Execução interrompida por falha em: {activity.name}")
                break
        
        return success_count == len([a for a in context.workflow.activities if a.enabled])
    
    def _execute_single_activity(self, context: WorkflowExecutionContext, 
                                activity: ActivityModel) -> bool:
        """Executar uma única atividade com retry e timeout"""
        context.start_activity(activity)
        
        # Obter executor
        executor = self.activity_registry.get_executor(activity.type.value)
        if not executor:
            error_msg = f"Executor não encontrado: {activity.type.value}"
            context.fail_activity(activity.id, error_msg)
            return False
        
        # Preparar parâmetros
        parameters = {}
        for param_name, param_value in activity.parameters.items():
            if isinstance(param_value, str):
                resolved_value = context.resolve_variable_references(param_value)
            else:
                resolved_value = param_value
            parameters[param_name] = resolved_value
        
        # Executar com retry
        max_retries = activity.retry_count
        retry_count = 0
        
        while retry_count <= max_retries:
            try:
                context.log(f"🎯 Executando: {activity.name} (tentativa {retry_count + 1})")
                
                # Verificar timeout
                start_time = time.time()
                
                # Executar função (com timeout simples)
                result = executor(context, parameters)
                
                execution_time = (time.time() - start_time) * 1000
                
                # Processar resultado
                output = result if isinstance(result, dict) else {"result": result}
                
                context.complete_activity(activity.id, output)
                
                # Callback de atividade
                if self.on_activity_completed:
                    try:
                        self.on_activity_completed(context, activity, output)
                    except Exception as e:
                        context.logger.warning(f"Erro no callback de atividade: {e}")
                
                return True
                
            except Exception as e:
                retry_count += 1
                error_msg = str(e)
                
                context.logger.error(f"💥 Erro em {activity.name}: {error_msg}")
                
                if retry_count <= max_retries:
                    context.log(f"🔄 Tentativa {retry_count} de {max_retries}")
                    # Delay entre tentativas
                    if activity.retry_interval > 0:
                        time.sleep(activity.retry_interval)
                else:
                    context.fail_activity(activity.id, error_msg, retry_count - 1)
                    context.log(traceback.format_exc(), "DEBUG")
                    return False
        
        return False
    
    def cancel_execution(self, execution_id: str) -> bool:
        """Cancelar execução ativa"""
        with self._lock:
            if execution_id in self.active_executions:
                context = self.active_executions[execution_id]
                context.request_stop()
                self.logger.info(f"⏹️ Cancelamento solicitado: {execution_id[:8]}")
                return True
            return False
    
    def pause_execution(self, execution_id: str) -> bool:
        """Pausar execução ativa"""
        with self._lock:
            if execution_id in self.active_executions:
                context = self.active_executions[execution_id]
                context.request_pause()
                self.logger.info(f"⏸️ Pausa solicitada: {execution_id[:8]}")
                return True
            return False
    
    def resume_execution(self, execution_id: str) -> bool:
        """Retomar execução pausada"""
        with self._lock:
            if execution_id in self.active_executions:
                context = self.active_executions[execution_id]
                context.resume()
                self.logger.info(f"▶️ Execução retomada: {execution_id[:8]}")
                return True
            return False
    
    def get_execution_status(self, execution_id: str) -> Optional[Dict[str, Any]]:
        """Obter status de execução"""
        with self._lock:
            if execution_id in self.active_executions:
                return self.active_executions[execution_id].get_execution_summary()
            return None
    
    def get_active_executions(self) -> List[Dict[str, Any]]:
        """Obter todas as execuções ativas"""
        with self._lock:
            return [context.get_execution_summary() 
                   for context in self.active_executions.values()]
    
    def get_engine_stats(self) -> Dict[str, Any]:
        """Obter estatísticas do engine"""
        with self._lock:
            success_rate = 0
            if self.total_executions > 0:
                success_rate = (self.successful_executions / self.total_executions) * 100
            
            return {
                "total_executions": self.total_executions,
                "successful_executions": self.successful_executions,
                "failed_executions": self.failed_executions,
                "cancelled_executions": self.cancelled_executions,
                "success_rate": round(success_rate, 2),
                "active_executions": len(self.active_executions),
                "max_workers": self.max_workers,
                "registered_activities": self.activity_registry.get_activity_count(),
                "execution_history_count": len(self.execution_history)
            }
    
    def shutdown(self, wait: bool = True):
        """Finalizar engine"""
        self.logger.info("🛑 Finalizando Workflow Engine...")
        
        # Cancelar execuções ativas
        with self._lock:
            execution_ids = list(self.active_executions.keys())
            
        for execution_id in execution_ids:
            self.cancel_execution(execution_id)
        
        # Finalizar executor
        self.executor.shutdown(wait=wait)
        
        stats = self.get_engine_stats()
        self.logger.info(f"✅ Engine finalizado - Total: {stats['total_executions']}, "
                        f"Sucesso: {stats['success_rate']:.1f}%")

# ==================== FACTORY FUNCTIONS ====================

def create_workflow_engine(max_workers: int = 4) -> WorkflowEngine:
    """Criar engine de workflow configurado"""
    return WorkflowEngine(max_workers=max_workers)

# ==================== GLOBAL INSTANCE ====================

_global_engine: Optional[WorkflowEngine] = None
_engine_lock = threading.Lock()

def get_workflow_engine() -> WorkflowEngine:
    """Obter instância global thread-safe do engine"""
    global _global_engine
    
    if _global_engine is None:
        with _engine_lock:
            if _global_engine is None:
                _global_engine = create_workflow_engine()
    
    return _global_engine

def shutdown_global_engine():
    """Finalizar engine global"""
    global _global_engine
    
    if _global_engine:
        with _engine_lock:
            if _global_engine:
                _global_engine.shutdown()
                _global_engine = None

# ==================== LOGGING ====================

logger = logging.getLogger(__name__)
logger.info("✅ Workflow Engine carregado com sucesso")