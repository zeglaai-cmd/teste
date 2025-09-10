"""
Flow Control Activities - Controle de fluxo SEGURO (CORRIGIDO)

Arquivo: src/activities/flow_control.py
"""

import logging
import time
import re
import ast
import operator
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import json


# Operadores seguros permitidos para avaliação de expressões
SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.And: operator.and_,
    ast.Or: operator.or_,
    ast.Not: operator.not_,
}

class SafeExpressionEvaluator:
    """Avaliador seguro de expressões - substitui eval()"""
    
    def __init__(self, context):
        self.context = context
        self.logger = logging.getLogger("safe_evaluator")
    
    def evaluate(self, expression: str) -> Any:
        """Avaliar expressão de forma segura"""
        try:
            # Resolver variáveis primeiro
            resolved_expr = self.context.resolve_variable_references(expression)
            
            # Parse da expressão em AST
            try:
                node = ast.parse(resolved_expr, mode='eval')
            except SyntaxError as e:
                self.logger.error(f"Erro de sintaxe na expressão: {expression}")
                return False
            
            # Avaliar AST de forma segura
            return self._eval_node(node.body)
            
        except Exception as e:
            self.logger.error(f"Erro ao avaliar expressão '{expression}': {e}")
            return False
    
    def _eval_node(self, node):
        """Avaliar nó do AST recursivamente"""
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.Num):  # Compatibilidade
            return node.n
        elif isinstance(node, ast.Str):  # Compatibilidade
            return node.s
        elif isinstance(node, ast.NameConstant):  # True, False, None
            return node.value
        elif isinstance(node, ast.Name):
            # Nome de variável
            var_value = self.context.get_variable(node.id)
            if var_value is None:
                self.logger.warning(f"Variável não definida: {node.id}")
                return None
            return var_value
        elif isinstance(node, ast.BinOp):
            # Operação binária
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            op_func = SAFE_OPERATORS.get(type(node.op))
            if op_func:
                return op_func(left, right)
            else:
                raise ValueError(f"Operador não permitido: {type(node.op)}")
        elif isinstance(node, ast.UnaryOp):
            # Operação unária
            operand = self._eval_node(node.operand)
            op_func = SAFE_OPERATORS.get(type(node.op))
            if op_func:
                return op_func(operand)
            else:
                raise ValueError(f"Operador unário não permitido: {type(node.op)}")
        elif isinstance(node, ast.Compare):
            # Comparação
            left = self._eval_node(node.left)
            for i, op in enumerate(node.ops):
                right = self._eval_node(node.comparators[i])
                op_func = SAFE_OPERATORS.get(type(op))
                if not op_func:
                    raise ValueError(f"Operador de comparação não permitido: {type(op)}")
                if not op_func(left, right):
                    return False
                left = right  # Para comparações encadeadas
            return True
        elif isinstance(node, ast.BoolOp):
            # Operação booleana
            values = [self._eval_node(value) for value in node.values]
            if isinstance(node.op, ast.And):
                return all(values)
            elif isinstance(node.op, ast.Or):
                return any(values)
            else:
                raise ValueError(f"Operador booleano não permitido: {type(node.op)}")
        else:
            raise ValueError(f"Tipo de nó não permitido: {type(node)}")

def execute_if_activity(context, parameters: Dict[str, Any]):

    from src.core.engine import get_workflow_engine
    engine = get_workflow_engine()
    """Atividade condicional IF/THEN/ELSE - VERSÃO SEGURA"""
    condition = parameters.get('condition', '')
    then_activities = parameters.get('then_activities', [])
    else_activities = parameters.get('else_activities', [])
    variable_result = parameters.get('variable_result', 'if_result')

    if not condition:
        raise ValueError("Condição é obrigatória")

    context.log(f"🔀 Avaliando condição IF: {condition}")

    try:
        # Usar avaliador seguro ao invés de eval()
        evaluator = SafeExpressionEvaluator(context)
        condition_result = evaluator.evaluate(condition)
        
        # Garantir resultado booleano
        condition_result = bool(condition_result)
        
        context.log(f"📊 Resultado da condição: {condition_result}")

        # Armazenar resultado
        context.set_variable(variable_result, condition_result)

        # Determinar qual bloco executar
        if condition_result:
            context.log(f"✅ Executando bloco THEN ({len(then_activities)} atividades)")
            executed_branch = "then"
            activities_to_execute = then_activities
        else:
            context.log(f"🔄 Executando bloco ELSE ({len(else_activities)} atividades)")
            executed_branch = "else"
            activities_to_execute = else_activities

        return {
            'condition': condition,
            'condition_result': condition_result,
            'executed_branch': executed_branch,
            'activities_count': len(activities_to_execute),
            'variable_result': variable_result,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro na avaliação da condição: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_loop_activity(context, parameters: Dict[str, Any]):
    from src.core.engine import get_workflow_engine
    engine = get_workflow_engine()
    """Atividade de loop/repetição"""
    loop_type = parameters.get('loop_type', 'for')
    condition = parameters.get('condition', '')
    items = parameters.get('items', [])
    start_value = parameters.get('start_value', 0)
    end_value = parameters.get('end_value', 10)
    step = parameters.get('step', 1)
    max_iterations = parameters.get('max_iterations', 1000)
    loop_variable = parameters.get('loop_variable', 'loop_item')
    activities = parameters.get('activities', [])

    context.log(f"🔁 Iniciando loop: {loop_type}")

    try:
        iterations_executed = 0
        loop_results = []
        evaluator = SafeExpressionEvaluator(context)

        if loop_type == 'for':
            # Loop FOR com range
            context.log(f"🔢 Loop FOR: {start_value} até {end_value}, step {step}")
            current = start_value
            
            while current < end_value and iterations_executed < max_iterations:
                context.log(f"🔄 Iteração {iterations_executed + 1}: {loop_variable} = {current}")
                
                # Definir variável do loop
                context.set_variable(loop_variable, current)
                
                # Verificar se deve quebrar o loop
                if context.get_variable('loop_break_requested'):
                    context.log("🛑 Break solicitado, parando loop")
                    context.set_variable('loop_break_requested', False)
                    break
                
                # Registrar iteração
                loop_results.append({
                    'iteration': iterations_executed + 1,
                    'value': current,
                    'timestamp': datetime.now().isoformat()
                })
                
                current += step
                iterations_executed += 1

        elif loop_type == 'while':
            # Loop WHILE com condição segura
            if not condition:
                raise ValueError("Condição é obrigatória para loop WHILE")

            context.log(f"⚡ Loop WHILE: {condition}")
            
            while iterations_executed < max_iterations:
                # Avaliar condição de forma segura
                condition_result = evaluator.evaluate(condition)
                
                if not condition_result:
                    context.log(f"🛑 Condição falsa, parando loop")
                    break

                context.log(f"🔄 Iteração {iterations_executed + 1}: condição verdadeira")
                
                # Definir variável do loop
                context.set_variable(loop_variable, iterations_executed + 1)
                
                # Verificar break
                if context.get_variable('loop_break_requested'):
                    context.log("🛑 Break solicitado, parando loop")
                    context.set_variable('loop_break_requested', False)
                    break
                
                # Registrar iteração
                loop_results.append({
                    'iteration': iterations_executed + 1,
                    'condition_result': condition_result,
                    'timestamp': datetime.now().isoformat()
                })
                
                iterations_executed += 1

        elif loop_type == 'foreach':
            # Loop FOREACH com lista
            if not items:
                raise ValueError("Lista de itens é obrigatória para loop FOREACH")

            # Obter lista de variável se necessário
            if isinstance(items, str) and items.startswith('${'):
                var_name = items.replace('${', '').replace('}', '')
                items = context.get_variable(var_name, [])

            if not isinstance(items, (list, tuple)):
                # Tentar converter string para lista
                if isinstance(items, str):
                    try:
                        items = json.loads(items)
                    except:
                        items = [items]  # Tratar como item único
                else:
                    raise ValueError("Items deve ser uma lista ou tupla")

            context.log(f"📋 Loop FOREACH: {len(items)} itens")
            
            for index, item in enumerate(items):
                if iterations_executed >= max_iterations:
                    context.log(f"⚠️ Máximo de iterações atingido: {max_iterations}")
                    break

                context.log(f"🔄 Iteração {iterations_executed + 1}: {loop_variable} = {item}")
                
                # Definir variáveis do loop
                context.set_variable(loop_variable, item)
                context.set_variable(f"{loop_variable}_index", index)
                
                # Verificar break
                if context.get_variable('loop_break_requested'):
                    context.log("🛑 Break solicitado, parando loop")
                    context.set_variable('loop_break_requested', False)
                    break
                
                # Registrar iteração
                loop_results.append({
                    'iteration': iterations_executed + 1,
                    'index': index,
                    'value': item,
                    'timestamp': datetime.now().isoformat()
                })
                
                iterations_executed += 1
        else:
            raise ValueError(f"Tipo de loop não suportado: {loop_type}")

        context.log(f"✅ Loop concluído: {iterations_executed} iterações executadas")

        # Armazenar resultados do loop
        context.set_variable('loop_results', loop_results)
        context.set_variable('loop_iterations_count', iterations_executed)

        return {
            'loop_type': loop_type,
            'iterations_executed': iterations_executed,
            'max_iterations': max_iterations,
            'loop_variable': loop_variable,
            'activities_count': len(activities),
            'loop_results': loop_results,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro no loop: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_try_catch_activity(context, parameters: Dict[str, Any]):
    from src.core.engine import get_workflow_engine
    engine = get_workflow_engine()
    """Atividade de tratamento de exceções TRY/CATCH/FINALLY"""
    try_activities = parameters.get('try_activities', [])
    catch_activities = parameters.get('catch_activities', [])
    finally_activities = parameters.get('finally_activities', [])
    error_variable = parameters.get('error_variable', 'last_error')
    continue_on_error = parameters.get('continue_on_error', True)

    context.log(f"🛡️ Iniciando bloco TRY/CATCH")
    context.log(f"📊 TRY: {len(try_activities)} atividades")
    context.log(f"📊 CATCH: {len(catch_activities)} atividades")
    context.log(f"📊 FINALLY: {len(finally_activities)} atividades")

    execution_result = {
        'try_executed': False,
        'catch_executed': False,
        'finally_executed': False,
        'error_occurred': False,
        'error_message': '',
        'continue_on_error': continue_on_error
    }

    try:
        # Executar bloco TRY
        context.log(f"✅ Executando bloco TRY")
        execution_result['try_executed'] = True

        # Limpar erro anterior
        context.set_variable(error_variable, None)

        context.log(f"✅ Bloco TRY executado com sucesso")

    except Exception as try_error:
        # Erro no bloco TRY
        context.log(f"❌ Erro no bloco TRY: {str(try_error)}", "ERROR")
        execution_result['error_occurred'] = True
        execution_result['error_message'] = str(try_error)

        # Armazenar erro na variável
        context.set_variable(error_variable, {
            'message': str(try_error),
            'type': type(try_error).__name__,
            'timestamp': datetime.now().isoformat()
        })

        # Executar bloco CATCH
        if catch_activities:
            context.log(f"🔄 Executando bloco CATCH")
            execution_result['catch_executed'] = True

        if not continue_on_error:
            raise try_error

    finally:
        # Bloco FINALLY sempre executa
        if finally_activities:
            context.log(f"🔚 Executando bloco FINALLY")
            execution_result['finally_executed'] = True

    return execution_result

def execute_switch_activity(context, parameters: Dict[str, Any]):
    from src.core.engine import get_workflow_engine
    engine = get_workflow_engine()
    """Atividade SWITCH/CASE"""
    switch_value = parameters.get('switch_value', '')
    cases = parameters.get('cases', {})
    default_activities = parameters.get('default_activities', [])
    variable_result = parameters.get('variable_result', 'switch_result')

    if not switch_value and switch_value != 0:  # Permitir 0 como valor válido
        raise ValueError("Valor do switch é obrigatório")

    # Resolver variáveis no valor
    resolved_value = context.resolve_variable_references(str(switch_value))

    context.log(f"🔀 Executando SWITCH: valor = {resolved_value}")
    context.log(f"📋 Casos disponíveis: {list(cases.keys())}")

    try:
        matched_case = None
        activities_to_execute = []

        # Procurar caso correspondente
        for case_value, case_activities in cases.items():
            # Comparação flexível (string/numérica)
            if str(resolved_value).lower() == str(case_value).lower():
                matched_case = case_value
                activities_to_execute = case_activities
                break

        # Se não encontrou caso, usar default
        if matched_case is None:
            context.log(f"🔄 Nenhum caso encontrado, usando DEFAULT")
            matched_case = "default"
            activities_to_execute = default_activities
        else:
            context.log(f"✅ Caso encontrado: {matched_case}")

        # Armazenar resultado
        context.set_variable(variable_result, {
            'switch_value': resolved_value,
            'matched_case': matched_case,
            'activities_count': len(activities_to_execute)
        })

        return {
            'switch_value': resolved_value,
            'matched_case': matched_case,
            'total_cases': len(cases),
            'activities_count': len(activities_to_execute),
            'variable_result': variable_result,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro no switch: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_wait_activity(context, parameters: Dict[str, Any]):
    """Atividade para aguardar/pausar execução"""
    wait_type = parameters.get('wait_type', 'time')
    duration = parameters.get('duration', 1)
    condition = parameters.get('condition', '')
    file_path = parameters.get('file_path', '')
    check_interval = parameters.get('check_interval', 1)
    max_wait = parameters.get('max_wait', 300)

    context.log(f"⏱️ Aguardando: {wait_type}")

    try:
        start_time = datetime.now()
        waited_time = 0

        if wait_type == 'time':
            # Aguardar tempo específico
            context.log(f"⏰ Aguardando {duration} segundos...")
            time.sleep(float(duration))
            waited_time = float(duration)

        elif wait_type == 'condition':
            # Aguardar até condição ser verdadeira
            if not condition:
                raise ValueError("Condição é obrigatória para wait_type='condition'")

            context.log(f"🔍 Aguardando condição: {condition}")
            evaluator = SafeExpressionEvaluator(context)
            
            while waited_time < max_wait:
                if evaluator.evaluate(condition):
                    context.log(f"✅ Condição atendida após {waited_time:.1f}s")
                    break
                time.sleep(check_interval)
                waited_time += check_interval
            else:
                context.log(f"⚠️ Timeout: condição não atendida em {max_wait}s", "WARNING")

        elif wait_type == 'file':
            # Aguardar arquivo existir
            if not file_path:
                raise ValueError("file_path é obrigatório para wait_type='file'")

            # Resolver variáveis no caminho
            resolved_path = context.resolve_variable_references(file_path)
            
            context.log(f"📁 Aguardando arquivo: {resolved_path}")
            
            from pathlib import Path
            file_path_obj = Path(resolved_path)
            
            while waited_time < max_wait:
                if file_path_obj.exists():
                    context.log(f"✅ Arquivo encontrado após {waited_time:.1f}s")
                    break
                time.sleep(check_interval)
                waited_time += check_interval
            else:
                context.log(f"⚠️ Timeout: arquivo não encontrado em {max_wait}s", "WARNING")

        else:
            raise ValueError(f"Tipo de espera não suportado: {wait_type}")

        end_time = datetime.now()
        actual_duration = (end_time - start_time).total_seconds()

        context.log(f"✅ Espera concluída: {actual_duration:.2f}s")

        return {
            'wait_type': wait_type,
            'requested_duration': duration,
            'actual_duration': actual_duration,
            'max_wait': max_wait,
            'check_interval': check_interval,
            'timed_out': waited_time >= max_wait,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro na espera: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_break_activity(context, parameters: Dict[str, Any]):
    """Atividade para quebrar loop (BREAK)"""
    condition = parameters.get('condition', 'True')
    message = parameters.get('message', 'Break executado')

    context.log(f"🛑 Verificando BREAK: {condition}")

    try:
        # Avaliar condição de forma segura
        evaluator = SafeExpressionEvaluator(context)
        should_break = evaluator.evaluate(condition) if condition != 'True' else True

        if should_break:
            context.log(f"🛑 {message}")
            context.set_variable('loop_break_requested', True)
        else:
            context.log(f"🔄 BREAK não executado - condição falsa")

        return {
            'condition': condition,
            'should_break': should_break,
            'message': message,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro no break: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_continue_activity(context, parameters: Dict[str, Any]):
    """Atividade para continuar loop (CONTINUE)"""
    condition = parameters.get('condition', 'True')
    message = parameters.get('message', 'Continue executado')

    context.log(f"⏭️ Verificando CONTINUE: {condition}")

    try:
        # Avaliar condição de forma segura
        evaluator = SafeExpressionEvaluator(context)
        should_continue = evaluator.evaluate(condition) if condition != 'True' else True

        if should_continue:
            context.log(f"⏭️ {message}")
            context.set_variable('loop_continue_requested', True)
        else:
            context.log(f"🔄 CONTINUE não executado - condição falsa")

        return {
            'condition': condition,
            'should_continue': should_continue,
            'message': message,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro no continue: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)