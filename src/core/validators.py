"""
Sistema de validação unificado com decorators
"""
from typing import Any, Dict, List, Optional, Callable
from pydantic import BaseModel, validator
from functools import wraps

class ParameterDefinition(BaseModel):
    """Definição de parâmetro de atividade"""
    name: str
    type: str
    required: bool = True
    default: Any = None
    description: str = ""
    options: Optional[List[str]] = None
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    validator_func: Optional[Callable] = None

class ActivityDefinition(BaseModel):
    """Definição completa de atividade"""
    name: str
    category: str
    label: str
    description: str
    parameters: List[ParameterDefinition]
    icon: Optional[str] = None

def validate_parameters(activity_def: ActivityDefinition):
    """Decorator para validação automática"""
    def decorator(func):
        @wraps(func)
        def wrapper(context, parameters: Dict[str, Any]):
            # Validar cada parâmetro
            for param_def in activity_def.parameters:
                if param_def.required and param_def.name not in parameters:
                    raise ValueError(f"Parâmetro '{param_def.name}' é obrigatório")
                
                value = parameters.get(param_def.name, param_def.default)
                if value is not None:
                    parameters[param_def.name] = _validate_value(param_def, value, context)
            
            return func(context, parameters)
        return wrapper
    return decorator

def _validate_value(param_def: ParameterDefinition, value: Any, context) -> Any:
    """Validar valor específico"""
    # Resolver variáveis se necessário
    if isinstance(value, str) and hasattr(context, 'resolve_variable_references'):
        value = context.resolve_variable_references(value)
    
    # Validações por tipo
    if param_def.type == 'number':
        try:
            value = float(value) if '.' in str(value) else int(value)
            if param_def.min_value and value < param_def.min_value:
                raise ValueError(f"Valor menor que mínimo {param_def.min_value}")
            if param_def.max_value and value > param_def.max_value:
                raise ValueError(f"Valor maior que máximo {param_def.max_value}")
        except (ValueError, TypeError):
            raise ValueError(f"'{value}' não é um número válido")
    
    elif param_def.type == 'boolean':
        if isinstance(value, str):
            value = value.lower() in ['true', '1', 'yes', 'sim']
        else:
            value = bool(value)
    
    elif param_def.type == 'enum':
        if param_def.options and value not in param_def.options:
            raise ValueError(f"Valor deve ser um de: {param_def.options}")
    
    # Validador customizado
    if param_def.validator_func:
        value = param_def.validator_func(value)
    
    return value
