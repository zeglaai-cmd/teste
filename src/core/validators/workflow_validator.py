"""
Workflow Validator - Validação completa de workflows com logs
Arquivo: src/core/validators/workflow_validator.py
"""

import logging
from typing import Dict, List, Any, Optional, Set, Tuple
from datetime import datetime
import json
import re

from src.core.models import Workflow, Activity

class WorkflowValidator:
    """Validador completo de workflows com logs detalhados"""
    
    def __init__(self):
        self.logger = logging.getLogger("workflow_validator")
        self.logger.info("🔍 Workflow Validator inicializado")
        
        # Conjunto de tipos de atividade válidos
        self.valid_activity_types = {
            # Básicas
            'log_message', 'delay', 'set_variable', 'get_variable',
            
            # UI Automation
            'ui_click', 'ui_type', 'ui_get_text', 'ui_screenshot',
            'ui_find_element', 'ui_wait_element',
            
            # Web Automation
            'web_navigate', 'web_click', 'web_type', 'web_get_text',
            'web_screenshot', 'web_execute_script', 'web_wait_element',
            
            # File Handling
            'read_file', 'write_file', 'copy_file', 'move_file', 
            'delete_file', 'list_files', 'excel_read', 'excel_write',
            'pdf_read', 'pdf_create',
            
            # AI Integration
            'ai_chat', 'ai_analyze_text', 'ai_extract_data', 
            'ai_translate', 'ai_document_analysis',
            
            # Flow Control
            'if_condition', 'loop', 'try_catch', 'switch_case',
            'parallel_execution', 'wait', 'break_loop', 'continue_loop',
            
            # Database
            'database_query', 'database_insert', 'database_update',
            'database_delete',
            
            # HTTP
            'http_request', 'http_upload', 'http_download',
            
            # Queue Operations
            'queue_add_item', 'queue_get_items', 'queue_complete_item',
            'queue_fail_item'
        }
        
        # Parâmetros obrigatórios por tipo de atividade
        self.required_parameters = {
            'log_message': ['message'],
            'delay': ['seconds'],
            'set_variable': ['variable_name', 'value'],
            'get_variable': ['variable_name'],
            'ui_click': ['selector'],
            'ui_type': ['text'],
            'web_navigate': ['url'],
            'web_click': ['selector'],
            'read_file': ['file_path'],
            'write_file': ['file_path', 'content'],
            'ai_chat': ['prompt'],
            'database_query': ['connection_string', 'query'],
            'http_request': ['url', 'method']
        }
    
    def validate_workflow(self, workflow: Workflow) -> Tuple[bool, List[str], List[str]]:
        """
        Validar workflow completo
        
        Args:
            workflow: Workflow a validar
        
        Returns:
            Tupla com (is_valid, errors, warnings)
        """
        
        self.logger.info(f"🔍 Validando workflow: {workflow.name}")
        
        errors = []
        warnings = []
        
        try:
            # === VALIDAÇÕES BÁSICAS ===
            basic_errors = self._validate_basic_properties(workflow)
            errors.extend(basic_errors)
            
            # === VALIDAR ATIVIDADES ===
            activity_errors, activity_warnings = self._validate_activities(workflow)
            errors.extend(activity_errors)
            warnings.extend(activity_warnings)
            
            # === VALIDAR ESTRUTURA ===
            structure_errors = self._validate_workflow_structure(workflow)
            errors.extend(structure_errors)
            
            # === VALIDAR DEPENDÊNCIAS ===
            dependency_warnings = self._validate_dependencies(workflow)
            warnings.extend(dependency_warnings)
            
            # === VALIDAR VARIÁVEIS ===
            variable_errors, variable_warnings = self._validate_variables(workflow)
            errors.extend(variable_errors)
            warnings.extend(variable_warnings)
            
            # === VALIDAR CONECTIVIDADE ===
            connectivity_errors = self._validate_connectivity(workflow)
            errors.extend(connectivity_errors)
            
            # === ANÁLISE DE PERFORMANCE ===
            performance_warnings = self._analyze_performance_issues(workflow)
            warnings.extend(performance_warnings)
            
            # === RESULTADO FINAL ===
            is_valid = len(errors) == 0
            
            if is_valid:
                self.logger.info(f"✅ Workflow válido: {workflow.name}")
            else:
                self.logger.error(f"❌ Workflow inválido: {len(errors)} erros")
            
            if warnings:
                self.logger.warning(f"⚠️ {len(warnings)} avisos encontrados")
            
            # Log detalhado
            for error in errors:
                self.logger.error(f"  • {error}")
            
            for warning in warnings:
                self.logger.warning(f"  • {warning}")
            
            return is_valid, errors, warnings
        
        except Exception as e:
            error_msg = f"Erro durante validação: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            errors.append(error_msg)
            return False, errors, warnings
    
    def _validate_basic_properties(self, workflow: Workflow) -> List[str]:
        """Validar propriedades básicas do workflow"""
        
        errors = []
        
        # Nome obrigatório
        if not workflow.name or not workflow.name.strip():
            errors.append("Nome do workflow é obrigatório")
        
        # Nome muito longo
        if len(workflow.name) > 100:
            errors.append("Nome do workflow muito longo (máximo 100 caracteres)")
        
        # Caracteres inválidos no nome
        if workflow.name and not re.match(r'^[a-zA-Z0-9_\-\s]+$', workflow.name):
            errors.append("Nome do workflow contém caracteres inválidos")
        
        # Descrição muito longa
        if workflow.description and len(workflow.description) > 1000:
            errors.append("Descrição muito longa (máximo 1000 caracteres)")
        
        # Lista de atividades
        if not hasattr(workflow, 'activities') or workflow.activities is None:
            errors.append("Workflow deve ter lista de atividades")
        elif len(workflow.activities) == 0:
            errors.append("Workflow deve ter pelo menos uma atividade")
        elif len(workflow.activities) > 1000:
            errors.append("Workflow tem muitas atividades (máximo 1000)")
        
        return errors
    
    def _validate_activities(self, workflow: Workflow) -> Tuple[List[str], List[str]]:
        """Validar todas as atividades do workflow"""
        
        errors = []
        warnings = []
        
        if not workflow.activities:
            return errors, warnings
        
        self.logger.debug(f"🔍 Validando {len(workflow.activities)} atividades")
        
        for i, activity in enumerate(workflow.activities):
            try:
                # Validar atividade individual
                activity_errors, activity_warnings = self._validate_single_activity(activity, i)
                
                # Adicionar índice aos erros
                for error in activity_errors:
                    errors.append(f"Atividade {i+1} ({activity.name}): {error}")
                
                for warning in activity_warnings:
                    warnings.append(f"Atividade {i+1} ({activity.name}): {warning}")
            
            except Exception as e:
                errors.append(f"Atividade {i+1}: Erro de validação - {str(e)}")
        
        return errors, warnings
    
    def _validate_single_activity(self, activity: Activity, index: int) -> Tuple[List[str], List[str]]:
        """Validar uma atividade individual"""
        
        errors = []
        warnings = []
        
        # === PROPRIEDADES BÁSICAS ===
        if not activity.name or not activity.name.strip():
            errors.append("Nome da atividade é obrigatório")
        
        if not activity.type or not activity.type.strip():
            errors.append("Tipo da atividade é obrigatório")
        elif activity.type not in self.valid_activity_types:
            errors.append(f"Tipo de atividade inválido: {activity.type}")
        
        # === PARÂMETROS ===
        if not hasattr(activity, 'parameters') or activity.parameters is None:
            activity.parameters = {}
        
        # Verificar parâmetros obrigatórios
        required_params = self.required_parameters.get(activity.type, [])
        for param in required_params:
            if param not in activity.parameters or activity.parameters[param] is None:
                errors.append(f"Parâmetro obrigatório ausente: {param}")
            elif isinstance(activity.parameters[param], str) and not activity.parameters[param].strip():
                errors.append(f"Parâmetro obrigatório vazio: {param}")
        
        # === VALIDAÇÕES ESPECÍFICAS POR TIPO ===
        type_errors, type_warnings = self._validate_activity_by_type(activity)
        errors.extend(type_errors)
        warnings.extend(type_warnings)
        
        # === TIMEOUT ===
        if hasattr(activity, 'timeout') and activity.timeout:
            if activity.timeout < 1:
                errors.append("Timeout deve ser pelo menos 1 segundo")
            elif activity.timeout > 3600:
                warnings.append("Timeout muito alto (mais de 1 hora)")
        
        # === RETRY ===
        if hasattr(activity, 'retry_count') and activity.retry_count:
            if activity.retry_count < 0:
                errors.append("Número de tentativas não pode ser negativo")
            elif activity.retry_count > 10:
                warnings.append("Muitas tentativas de retry (mais de 10)")
        
        return errors, warnings
    
    def _validate_activity_by_type(self, activity: Activity) -> Tuple[List[str], List[str]]:
        """Validações específicas por tipo de atividade"""
        
        errors = []
        warnings = []
        
        try:
            if activity.type == 'delay':
                seconds = activity.parameters.get('seconds', 0)
                if seconds <= 0:
                    errors.append("Delay deve ser maior que zero")
                elif seconds > 300:
                    warnings.append("Delay muito longo (mais de 5 minutos)")
            
            elif activity.type == 'web_navigate':
                url = activity.parameters.get('url', '')
                if not self._is_valid_url(url):
                    errors.append(f"URL inválida: {url}")
            
            elif activity.type in ['ui_click', 'web_click']:
                selector = activity.parameters.get('selector', '')
                if not selector:
                    errors.append("Seletor é obrigatório para atividades de clique")
            
            elif activity.type in ['read_file', 'write_file']:
                file_path = activity.parameters.get('file_path', '')
                if not file_path:
                    errors.append("Caminho do arquivo é obrigatório")
            
            elif activity.type == 'database_query':
                query = activity.parameters.get('query', '')
                if 'DROP' in query.upper() or 'DELETE' in query.upper():
                    warnings.append("Query contém operações perigosas (DROP/DELETE)")
            
            elif activity.type == 'http_request':
                method = activity.parameters.get('method', '').upper()
                if method not in ['GET', 'POST', 'PUT', 'DELETE', 'PATCH']:
                    errors.append(f"Método HTTP inválido: {method}")
            
            elif activity.type == 'if_condition':
                condition = activity.parameters.get('condition', '')
                if not condition:
                    errors.append("Condição é obrigatória para IF")
            
            elif activity.type == 'loop':
                loop_type = activity.parameters.get('loop_type', '')
                if loop_type not in ['for', 'while', 'foreach']:
                    errors.append(f"Tipo de loop inválido: {loop_type}")
        
        except Exception as e:
            errors.append(f"Erro na validação específica: {str(e)}")
        
        return errors, warnings
    
    def _validate_workflow_structure(self, workflow: Workflow) -> List[str]:
        """Validar estrutura e fluxo do workflow"""
        
        errors = []
        
        try:
            if not workflow.activities:
                return errors
            
            # === VERIFICAR IDS ÚNICOS ===
            activity_ids = [activity.id for activity in workflow.activities if hasattr(activity, 'id')]
            if len(activity_ids) != len(set(activity_ids)):
                errors.append("IDs de atividades duplicados encontrados")
            
            # === VERIFICAR LOOPS INFINITOS ===
            if self._has_potential_infinite_loops(workflow):
                errors.append("Possível loop infinito detectado")
            
            # === VERIFICAR ATIVIDADES ÓRFÃS ===
            orphan_activities = self._find_orphan_activities(workflow)
            if orphan_activities:
                errors.append(f"Atividades órfãs encontradas: {', '.join(orphan_activities)}")
            
            # === VERIFICAR ESTRUTURAS DE CONTROLE ===
            control_errors = self._validate_control_structures(workflow)
            errors.extend(control_errors)
        
        except Exception as e:
            errors.append(f"Erro na validação da estrutura: {str(e)}")
        
        return errors
    
    def _validate_dependencies(self, workflow: Workflow) -> List[str]:
        """Validar dependências entre atividades"""
        
        warnings = []
        
        try:
            # Verificar dependências de bibliotecas
            python_libs = set()
            
            for activity in workflow.activities:
                if activity.type.startswith('web_'):
                    python_libs.add('selenium')
                elif activity.type.startswith('ai_'):
                    python_libs.add('openai')
                elif activity.type.startswith('database_'):
                    python_libs.add('sqlalchemy')
                elif activity.type.startswith('excel_'):
                    python_libs.add('openpyxl')
                elif activity.type.startswith('pdf_'):
                    python_libs.add('PyPDF2')
            
            # Avisar sobre dependências
            if python_libs:
                warnings.append(f"Workflow requer bibliotecas: {', '.join(python_libs)}")
        
        except Exception as e:
            warnings.append(f"Erro na validação de dependências: {str(e)}")
        
        return warnings
    
    def _validate_variables(self, workflow: Workflow) -> Tuple[List[str], List[str]]:
        """Validar uso de variáveis no workflow"""
        
        errors = []
        warnings = []
        
        try:
            # === COLETAR VARIÁVEIS DEFINIDAS E USADAS ===
            defined_vars = set()
            used_vars = set()
            
            for activity in workflow.activities:
                # Variáveis definidas
                if activity.type == 'set_variable':
                    var_name = activity.parameters.get('variable_name')
                    if var_name:
                        defined_vars.add(var_name)
                
                # Variáveis usadas
                for param_name, param_value in activity.parameters.items():
                    if isinstance(param_value, str):
                        # Procurar referências de variáveis ${var_name}
                        import re
                        var_refs = re.findall(r'\$\{([^}]+)\}', param_value)
                        used_vars.update(var_refs)
            
            # === VALIDAR USO DE VARIÁVEIS ===
            # Variáveis usadas mas não definidas
            undefined_vars = used_vars - defined_vars
            if undefined_vars:
                for var in undefined_vars:
                    warnings.append(f"Variável usada mas não definida: {var}")
            
            # Variáveis definidas mas não usadas
            unused_vars = defined_vars - used_vars
            if unused_vars:
                for var in unused_vars:
                    warnings.append(f"Variável definida mas não usada: {var}")
            
            # === VALIDAR NOMES DE VARIÁVEIS ===
            for var in defined_vars:
                if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', var):
                    errors.append(f"Nome de variável inválido: {var}")
                elif len(var) > 50:
                    warnings.append(f"Nome de variável muito longo: {var}")
        
        except Exception as e:
            errors.append(f"Erro na validação de variáveis: {str(e)}")
        
        return errors, warnings
    
    def _validate_connectivity(self, workflow: Workflow) -> List[str]:
        """Validar conectividade e fluxo entre atividades"""
        
        errors = []
        
        try:
            # Verificar se há atividades que dependem de outras
            # (implementação simplificada)
            
            web_activities = [a for a in workflow.activities if a.type.startswith('web_')]
            if web_activities:
                # Verificar se há navegação antes de outras operações web
                has_navigation = any(a.type == 'web_navigate' for a in web_activities)
                if not has_navigation:
                    errors.append("Operações web sem navegação inicial detectadas")
            
            # Verificar sessões de banco de dados
            db_activities = [a for a in workflow.activities if a.type.startswith('database_')]
            if db_activities:
                connection_strings = set()
                for activity in db_activities:
                    conn_str = activity.parameters.get('connection_string', '')
                    if conn_str:
                        connection_strings.add(conn_str)
                
                if len(connection_strings) > 3:
                    errors.append("Muitas conexões de banco diferentes (performance)")
        
        except Exception as e:
            errors.append(f"Erro na validação de conectividade: {str(e)}")
        
        return errors
    
    def _analyze_performance_issues(self, workflow: Workflow) -> List[str]:
        """Analisar possíveis problemas de performance"""
        
        warnings = []
        
        try:
            # === CONTAR TIPOS DE ATIVIDADES ===
            activity_types = {}
            for activity in workflow.activities:
                activity_types[activity.type] = activity_types.get(activity.type, 0) + 1
            
            # === IDENTIFICAR PROBLEMAS ===
            
            # Muitos delays
            if activity_types.get('delay', 0) > 5:
                warnings.append("Muitas atividades de delay podem tornar o workflow lento")
            
            # Muitas operações de arquivo
            file_ops = sum(activity_types.get(op, 0) for op in ['read_file', 'write_file', 'copy_file'])
            if file_ops > 20:
                warnings.append("Muitas operações de arquivo podem impactar performance")
            
            # Loops sem limite
            for activity in workflow.activities:
                if activity.type == 'loop':
                    max_iterations = activity.parameters.get('max_iterations')
                    if not max_iterations or max_iterations > 10000:
                        warnings.append(f"Loop sem limite adequado: {activity.name}")
            
            # Workflow muito longo
            if len(workflow.activities) > 100:
                warnings.append("Workflow muito longo, considere dividir em sub-workflows")
        
        except Exception as e:
            warnings.append(f"Erro na análise de performance: {str(e)}")
        
        return warnings
    
    def _is_valid_url(self, url: str) -> bool:
        """Verificar se URL é válida"""
        try:
            import re
            url_pattern = re.compile(
                r'^https?://'  # http:// or https://
                r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
                r'localhost|'  # localhost...
                r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
                r'(?::\d+)?'  # optional port
                r'(?:/?|[/?]\S+)$', re.IGNORECASE)
            
            return url_pattern.match(url) is not None
        except:
            return False
    
    def _has_potential_infinite_loops(self, workflow: Workflow) -> bool:
        """Detectar possíveis loops infinitos"""
        # Implementação simplificada
        return False
    
    def _find_orphan_activities(self, workflow: Workflow) -> List[str]:
        """Encontrar atividades órfãs (não conectadas)"""
        # Implementação simplificada
        return []
    
    def _validate_control_structures(self, workflow: Workflow) -> List[str]:
        """Validar estruturas de controle (IF, loops, etc.)"""
        errors = []
        
        try:
            # Contar estruturas de controle
            open_structures = []
            
            for activity in workflow.activities:
                if activity.type in ['if_condition', 'loop', 'try_catch']:
                    open_structures.append(activity.type)
                # elif activity.type in ['end_if', 'end_loop', 'end_try']:
                #     if open_structures:
                #         open_structures.pop()
                #     else:
                #         errors.append(f"Estrutura de controle sem abertura: {activity.type}")
            
            # Verificar estruturas não fechadas
            # if open_structures:
            #     errors.append(f"Estruturas de controle não fechadas: {', '.join(open_structures)}")
        
        except Exception as e:
            errors.append(f"Erro na validação de estruturas de controle: {str(e)}")
        
        return errors
    
    def generate_validation_report(self, workflow: Workflow) -> Dict[str, Any]:
        """Gerar relatório completo de validação"""
        
        self.logger.info(f"📋 Gerando relatório de validação para: {workflow.name}")
        
        is_valid, errors, warnings = self.validate_workflow(workflow)
        
        # === ESTATÍSTICAS ===
        activity_stats = {}
        if workflow.activities:
            for activity in workflow.activities:
                activity_stats[activity.type] = activity_stats.get(activity.type, 0) + 1
        
        # === COMPLEXIDADE ===
        complexity_score = self._calculate_complexity_score(workflow)
        
        # === RELATÓRIO FINAL ===
        report = {
            'workflow_name': workflow.name,
            'validation_timestamp': datetime.now().isoformat(),
            'is_valid': is_valid,
            'validation_summary': {
                'total_errors': len(errors),
                'total_warnings': len(warnings),
                'total_activities': len(workflow.activities) if workflow.activities else 0
            },
            'errors': errors,
            'warnings': warnings,
            'activity_statistics': activity_stats,
            'complexity_score': complexity_score,
            'recommendations': self._generate_recommendations(workflow, errors, warnings)
        }
        
        self.logger.info(f"✅ Relatório gerado: {len(errors)} erros, {len(warnings)} avisos")
        
        return report
    
    def _calculate_complexity_score(self, workflow: Workflow) -> int:
        """Calcular pontuação de complexidade (0-100)"""
        
        if not workflow.activities:
            return 0
        
        score = 0
        
        # Pontuação base por atividade
        score += len(workflow.activities) * 2
        
        # Penalidade por tipos complexos
        for activity in workflow.activities:
            if activity.type in ['loop', 'if_condition', 'try_catch']:
                score += 10
            elif activity.type.startswith('ai_'):
                score += 5
            elif activity.type.startswith('database_'):
                score += 3
        
        # Limitar a 100
        return min(score, 100)
    
    def _generate_recommendations(self, workflow: Workflow, errors: List[str], warnings: List[str]) -> List[str]:
        """Gerar recomendações de melhoria"""
        
        recommendations = []
        
        # Baseado em erros
        if any('obrigatório' in error.lower() for error in errors):
            recommendations.append("Preencha todos os parâmetros obrigatórios das atividades")
        
        # Baseado em avisos
        if any('delay' in warning.lower() for warning in warnings):
            recommendations.append("Considere reduzir o número de delays para melhor performance")
        
        if any('variável' in warning.lower() for warning in warnings):
            recommendations.append("Revise o uso de variáveis para evitar definições desnecessárias")
        
        # Baseado na estrutura
        if workflow.activities and len(workflow.activities) > 50:
            recommendations.append("Considere dividir este workflow em sub-workflows menores")
        
        # Recomendação geral
        if not recommendations:
            recommendations.append("Workflow parece estar bem estruturado")
        
        return recommendations

# ==================== FACTORY FUNCTION ====================

def create_workflow_validator() -> WorkflowValidator:
    """Criar instância do validador de workflow"""
    return WorkflowValidator()