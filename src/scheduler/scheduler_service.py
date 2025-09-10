"""
Scheduler Service - Sistema de agendamentos com APScheduler
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.pool import ThreadPoolExecutor
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger
import json

from src.core.models import Workflow, JobExecution

class ScheduledJob:
    """Representação de um job agendado"""
    
    def __init__(self, job_id: str, name: str, workflow_id: str, 
                 trigger_type: str, trigger_config: Dict[str, Any],
                 enabled: bool = True, description: str = ""):
        self.job_id = job_id
        self.name = name
        self.workflow_id = workflow_id
        self.trigger_type = trigger_type
        self.trigger_config = trigger_config
        self.enabled = enabled
        self.description = description
        self.created_at = datetime.now()
        self.last_run = None
        self.next_run = None
        self.run_count = 0
        self.error_count = 0
        self.last_error = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Converter para dicionário"""
        return {
            'job_id': self.job_id,
            'name': self.name,
            'workflow_id': self.workflow_id,
            'trigger_type': self.trigger_type,
            'trigger_config': self.trigger_config,
            'enabled': self.enabled,
            'description': self.description,
            'created_at': self.created_at.isoformat(),
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'next_run': self.next_run.isoformat() if self.next_run else None,
            'run_count': self.run_count,
            'error_count': self.error_count,
            'last_error': self.last_error
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ScheduledJob':
        """Criar de dicionário"""
        job = cls(
            job_id=data['job_id'],
            name=data['name'],
            workflow_id=data['workflow_id'],
            trigger_type=data['trigger_type'],
            trigger_config=data['trigger_config'],
            enabled=data.get('enabled', True),
            description=data.get('description', '')
        )
        
        job.created_at = datetime.fromisoformat(data['created_at'])
        if data.get('last_run'):
            job.last_run = datetime.fromisoformat(data['last_run'])
        if data.get('next_run'):
            job.next_run = datetime.fromisoformat(data['next_run'])
        job.run_count = data.get('run_count', 0)
        job.error_count = data.get('error_count', 0)
        job.last_error = data.get('last_error', '')
        
        return job

class SchedulerService:
    """Serviço de agendamentos principal"""
    
    def __init__(self, workflow_engine=None):
        self.logger = logging.getLogger("scheduler")
        self.workflow_engine = workflow_engine
        
        # Configurar APScheduler
        jobstores = {'default': MemoryJobStore()}
        executors = {'default': ThreadPoolExecutor(20)}
        job_defaults = {
            'coalesce': False,
            'max_instances': 3
        }
        
        self.scheduler = BackgroundScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults
        )
        
        # Armazenamento de jobs personalizados
        self.scheduled_jobs: Dict[str, ScheduledJob] = {}
        
        # Callbacks
        self.on_job_executed: Optional[Callable] = None
        self.on_job_error: Optional[Callable] = None
        
        # Configurar listeners
        self.scheduler.add_listener(self._job_executed, mask=1)  # EVENT_JOB_EXECUTED
        self.scheduler.add_listener(self._job_error, mask=2)     # EVENT_JOB_ERROR
    
    def start(self):
        """Iniciar o scheduler"""
        if not self.scheduler.running:
            self.scheduler.start()
            self.logger.info("Scheduler iniciado")
    
    def shutdown(self):
        """Parar o scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            self.logger.info("Scheduler parado")
    
    def schedule_workflow(self, name: str, workflow_id: str, trigger_type: str, 
                         trigger_config: Dict[str, Any], enabled: bool = True,
                         description: str = "") -> ScheduledJob:
        """Agendar execução de workflow"""
        
        # Criar job personalizado
        scheduled_job = ScheduledJob(
            job_id=f"workflow_{len(self.scheduled_jobs)}_{datetime.now().timestamp()}",
            name=name,
            workflow_id=workflow_id,
            trigger_type=trigger_type,
            trigger_config=trigger_config,
            enabled=enabled,
            description=description
        )
        
        # Armazenar
        self.scheduled_jobs[scheduled_job.job_id] = scheduled_job
        
        # Agendar no APScheduler se habilitado
        if enabled:
            self._schedule_apscheduler_job(scheduled_job)
        
        self.logger.info(f"Workflow agendado: {name} ({scheduled_job.job_id})")
        
        return scheduled_job
    
    def _schedule_apscheduler_job(self, scheduled_job: ScheduledJob):
        """Agendar job no APScheduler"""
        
        # Criar trigger baseado no tipo
        trigger = self._create_trigger(scheduled_job.trigger_type, scheduled_job.trigger_config)
        
        # Agendar no APScheduler
        self.scheduler.add_job(
            func=self._execute_workflow_job,
            trigger=trigger,
            id=scheduled_job.job_id,
            name=scheduled_job.name,
            args=[scheduled_job.job_id],
            replace_existing=True
        )
        
        # Atualizar próxima execução
        try:
            apscheduler_job = self.scheduler.get_job(scheduled_job.job_id)
            if apscheduler_job and apscheduler_job.next_run_time:
                scheduled_job.next_run = apscheduler_job.next_run_time
        except:
            pass
    
    def _create_trigger(self, trigger_type: str, config: Dict[str, Any]):
        """Criar trigger do APScheduler"""
        
        if trigger_type == "cron":
            # Trigger CRON
            return CronTrigger(
                second=config.get('second'),
                minute=config.get('minute'),
                hour=config.get('hour'),
                day=config.get('day'),
                month=config.get('month'),
                day_of_week=config.get('day_of_week'),
                year=config.get('year'),
                start_date=config.get('start_date'),
                end_date=config.get('end_date'),
                timezone=config.get('timezone')
            )
        
        elif trigger_type == "interval":
            # Trigger de intervalo
            return IntervalTrigger(
                weeks=config.get('weeks', 0),
                days=config.get('days', 0),
                hours=config.get('hours', 0),
                minutes=config.get('minutes', 0),
                seconds=config.get('seconds', 0),
                start_date=config.get('start_date'),
                end_date=config.get('end_date')
            )
        
        elif trigger_type == "date":
            # Trigger de data única
            run_date = config.get('run_date')
            if isinstance(run_date, str):
                run_date = datetime.fromisoformat(run_date)
            
            return DateTrigger(run_date=run_date)
        
        else:
            raise ValueError(f"Tipo de trigger não suportado: {trigger_type}")
    
    def _execute_workflow_job(self, job_id: str):
        """Executar job de workflow"""
        
        scheduled_job = self.scheduled_jobs.get(job_id)
        if not scheduled_job:
            self.logger.error(f"Job agendado não encontrado: {job_id}")
            return
        
        self.logger.info(f"Executando job agendado: {scheduled_job.name}")
        
        try:
            # Atualizar estatísticas
            scheduled_job.last_run = datetime.now()
            scheduled_job.run_count += 1
            
            # Executar workflow se o engine estiver disponível
            if self.workflow_engine:
                # Aqui seria carregado o workflow e executado
                # Por enquanto, apenas simula a execução
                self.logger.info(f"Executando workflow {scheduled_job.workflow_id}")
                
                # Simular execução bem-sucedida
                execution_result = {
                    'job_id': job_id,
                    'workflow_id': scheduled_job.workflow_id,
                    'status': 'completed',
                    'started_at': scheduled_job.last_run.isoformat(),
                    'completed_at': datetime.now().isoformat()
                }
                
                # Callback de sucesso
                if self.on_job_executed:
                    self.on_job_executed(scheduled_job, execution_result)
            
            else:
                self.logger.warning(f"Engine de workflow não disponível para job: {job_id}")
        
        except Exception as e:
            error_msg = str(e)
            self.logger.error(f"Erro na execução do job {job_id}: {error_msg}")
            
            # Atualizar estatísticas de erro
            scheduled_job.error_count += 1
            scheduled_job.last_error = error_msg
            
            # Callback de erro
            if self.on_job_error:
                self.on_job_error(scheduled_job, error_msg)
        
        finally:
            # Atualizar próxima execução
            try:
                apscheduler_job = self.scheduler.get_job(job_id)
                if apscheduler_job and apscheduler_job.next_run_time:
                    scheduled_job.next_run = apscheduler_job.next_run_time
                else:
                    scheduled_job.next_run = None
            except:
                pass
    
    def _job_executed(self, event):
        """Callback quando job é executado com sucesso"""
        self.logger.debug(f"Job executado: {event.job_id}")
    
    def _job_error(self, event):
        """Callback quando job falha"""
        self.logger.error(f"Erro no job {event.job_id}: {event.exception}")
    
    def get_scheduled_jobs(self) -> List[ScheduledJob]:
        """Obter lista de jobs agendados"""
        return list(self.scheduled_jobs.values())
    
    def get_job(self, job_id: str) -> Optional[ScheduledJob]:
        """Obter job específico"""
        return self.scheduled_jobs.get(job_id)
    
    def enable_job(self, job_id: str):
        """Habilitar job"""
        scheduled_job = self.scheduled_jobs.get(job_id)
        if not scheduled_job:
            raise ValueError(f"Job não encontrado: {job_id}")
        
        if not scheduled_job.enabled:
            scheduled_job.enabled = True
            self._schedule_apscheduler_job(scheduled_job)
            self.logger.info(f"Job habilitado: {job_id}")
    
    def disable_job(self, job_id: str):
        """Desabilitar job"""
        scheduled_job = self.scheduled_jobs.get(job_id)
        if not scheduled_job:
            raise ValueError(f"Job não encontrado: {job_id}")
        
        if scheduled_job.enabled:
            scheduled_job.enabled = False
            
            # Remover do APScheduler
            try:
                self.scheduler.remove_job(job_id)
            except:
                pass
            
            scheduled_job.next_run = None
            self.logger.info(f"Job desabilitado: {job_id}")
    
    def delete_job(self, job_id: str):
        """Deletar job"""
        if job_id in self.scheduled_jobs:
            # Remover do APScheduler
            try:
                self.scheduler.remove_job(job_id)
            except:
                pass
            
            # Remover do armazenamento
            del self.scheduled_jobs[job_id]
            self.logger.info(f"Job deletado: {job_id}")
    
    def run_job_now(self, job_id: str):
        """Executar job imediatamente"""
        scheduled_job = self.scheduled_jobs.get(job_id)
        if not scheduled_job:
            raise ValueError(f"Job não encontrado: {job_id}")
        
        self.logger.info(f"Executando job imediatamente: {job_id}")
        
        # Executar em thread separada
        import threading
        thread = threading.Thread(
            target=self._execute_workflow_job,
            args=[job_id],
            daemon=True
        )
        thread.start()
    
    def get_job_execution_history(self, job_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Obter histórico de execuções de um job"""
        # Por enquanto, retorna estatísticas básicas
        # Em uma implementação completa, isso seria armazenado em banco
        
        scheduled_job = self.scheduled_jobs.get(job_id)
        if not scheduled_job:
            return []
        
        return [{
            'job_id': job_id,
            'run_count': scheduled_job.run_count,
            'error_count': scheduled_job.error_count,
            'last_run': scheduled_job.last_run.isoformat() if scheduled_job.last_run else None,
            'last_error': scheduled_job.last_error,
            'success_rate': ((scheduled_job.run_count - scheduled_job.error_count) / max(scheduled_job.run_count, 1)) * 100
        }]
    
    def save_jobs_to_file(self, file_path: str):
        """Salvar jobs em arquivo"""
        jobs_data = [job.to_dict() for job in self.scheduled_jobs.values()]
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(jobs_data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Jobs salvos em: {file_path}")
    
    def load_jobs_from_file(self, file_path: str):
        """Carregar jobs de arquivo"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                jobs_data = json.load(f)
            
            for job_data in jobs_data:
                scheduled_job = ScheduledJob.from_dict(job_data)
                self.scheduled_jobs[scheduled_job.job_id] = scheduled_job
                
                # Reagendar se habilitado
                if scheduled_job.enabled:
                    self._schedule_apscheduler_job(scheduled_job)
            
            self.logger.info(f"Jobs carregados de: {file_path} ({len(jobs_data)} jobs)")
        
        except FileNotFoundError:
            self.logger.info(f"Arquivo de jobs não encontrado: {file_path}")
        except Exception as e:
            self.logger.error(f"Erro ao carregar jobs: {e}")

# Funções auxiliares para criar triggers comuns

def create_cron_trigger(cron_expression: str) -> Dict[str, Any]:
    """Criar configuração de trigger CRON a partir de expressão"""
    
    # Parse básico de expressão CRON (segundo minuto hora dia mês dia_semana)
    parts = cron_expression.split()
    
    if len(parts) < 5:
        raise ValueError("Expressão CRON deve ter pelo menos 5 campos")
    
    config = {
        'minute': parts[0] if parts[0] != '*' else None,
        'hour': parts[1] if parts[1] != '*' else None,
        'day': parts[2] if parts[2] != '*' else None,
        'month': parts[3] if parts[3] != '*' else None,
        'day_of_week': parts[4] if parts[4] != '*' else None
    }
    
    if len(parts) > 5:
        config['second'] = parts[5] if parts[5] != '*' else None
    
    return config

def create_interval_trigger(minutes: int = 0, hours: int = 0, days: int = 0) -> Dict[str, Any]:
    """Criar configuração de trigger de intervalo"""
    return {
        'minutes': minutes,
        'hours': hours,
        'days': days
    }

def create_daily_trigger(hour: int, minute: int = 0) -> Dict[str, Any]:
    """Criar trigger para execução diária"""
    return {
        'hour': hour,
        'minute': minute
    }

def create_weekly_trigger(day_of_week: int, hour: int, minute: int = 0) -> Dict[str, Any]:
    """Criar trigger para execução semanal (0=segunda, 6=domingo)"""
    return {
        'day_of_week': day_of_week,
        'hour': hour,
        'minute': minute
    }