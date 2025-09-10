"""
Basic Activities - Atividades básicas do sistema (CORRIGIDAS)

Arquivo: src/activities/basic.py
"""

import json
import logging
import time
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import uuid

# Verificações seguras de importação
REQUESTS_AVAILABLE = False
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    print("⚠️ requests não instalado. Execute: pip install requests")

def execute_log_activity(context, parameters: Dict[str, Any]):
    """Atividade para registrar log"""
    message = parameters.get('message', '')
    level = parameters.get('level', 'INFO').upper()
    include_timestamp = parameters.get('include_timestamp', True)
    variable_name = parameters.get('variable_name', '')

    # Resolver variáveis na mensagem
    message = context.resolve_variable_references(message) if message else ''

    # Preparar mensagem final
    if include_timestamp:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        final_message = f"[{timestamp}] {message}"
    else:
        final_message = message

    # Registrar log com nível apropriado
    context.log(final_message, level)

    # Armazenar em variável se especificado
    if variable_name:
        context.set_variable(variable_name, final_message)

    return {
        'message': message,
        'final_message': final_message,
        'level': level,
        'timestamp': datetime.now().isoformat(),
        'include_timestamp': include_timestamp,
        'variable_name': variable_name,
        'status': 'success'
    }

def execute_set_variable_activity(context, parameters: Dict[str, Any]):
    """Atividade para definir variável"""
    variable_name = parameters.get('variable_name', '')
    value = parameters.get('value', '')
    value_type = parameters.get('value_type', 'text')
    resolve_references = parameters.get('resolve_references', True)

    if not variable_name:
        raise ValueError("Nome da variável é obrigatório")

    context.log(f"📝 Definindo variável: {variable_name}")

    try:
        # Processar valor baseado no tipo
        processed_value = value

        # Resolver referências se solicitado
        if resolve_references and isinstance(value, str):
            processed_value = context.resolve_variable_references(value)

        # Converter tipo se necessário
        if value_type == 'number':
            try:
                processed_value = float(processed_value) if '.' in str(processed_value) else int(processed_value)
            except (ValueError, TypeError):
                raise ValueError(f"Valor '{processed_value}' não pode ser convertido para número")
        elif value_type == 'boolean':
            if isinstance(processed_value, str):
                processed_value = processed_value.lower() in ['true', '1', 'yes', 'on', 'sim']
            else:
                processed_value = bool(processed_value)
        elif value_type == 'json':
            if isinstance(processed_value, str):
                try:
                    processed_value = json.loads(processed_value)
                except json.JSONDecodeError:
                    raise ValueError(f"Valor não é um JSON válido: {processed_value}")
        elif value_type == 'list':
            if isinstance(processed_value, str):
                # Tentar parsing de JSON primeiro
                try:
                    processed_value = json.loads(processed_value)
                    if not isinstance(processed_value, list):
                        raise ValueError()
                except (json.JSONDecodeError, ValueError):
                    # Fallback para split por vírgula
                    processed_value = [item.strip() for item in processed_value.split(',')]
            elif not isinstance(processed_value, list):
                processed_value = [processed_value]

        # Definir variável
        context.set_variable(variable_name, processed_value)

        context.log(f"✅ Variável definida: {variable_name} = {str(processed_value)[:100]}{'...' if len(str(processed_value)) > 100 else ''}")

        return {
            'variable_name': variable_name,
            'value': processed_value,
            'value_type': value_type,
            'original_value': value,
            'resolved_references': resolve_references,
            'value_length': len(str(processed_value)),
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro ao definir variável '{variable_name}': {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_get_variable_activity(context, parameters: Dict[str, Any]):
    """Atividade para obter variável"""
    variable_name = parameters.get('variable_name', '')
    default_value = parameters.get('default_value', None)
    store_in_variable = parameters.get('store_in_variable', '')

    if not variable_name:
        raise ValueError("Nome da variável é obrigatório")

    context.log(f"📖 Obtendo variável: {variable_name}")

    try:
        # Obter valor da variável
        value = context.get_variable(variable_name, default_value)

        # Armazenar em outra variável se especificado
        if store_in_variable and store_in_variable != variable_name:
            context.set_variable(store_in_variable, value)

        context.log(f"✅ Variável obtida: {variable_name} = {str(value)[:100]}{'...' if len(str(value)) > 100 else ''}")

        return {
            'variable_name': variable_name,
            'value': value,
            'default_value': default_value,
            'store_in_variable': store_in_variable,
            'found': variable_name in context.variables,
            'value_type': type(value).__name__,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro ao obter variável '{variable_name}': {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_http_request_activity(context, parameters: Dict[str, Any]):
    """Atividade para requisições HTTP (melhorada)"""
    url = parameters.get('url', '')
    method = parameters.get('method', 'GET').upper()
    headers = parameters.get('headers', {})
    data = parameters.get('data', None)
    json_data = parameters.get('json', None)
    params = parameters.get('params', {})
    timeout = parameters.get('timeout', 30)
    verify_ssl = parameters.get('verify_ssl', True)
    follow_redirects = parameters.get('follow_redirects', True)
    encoding = parameters.get('encoding', 'utf-8')
    
    # Variáveis para armazenar resposta
    response_variable = parameters.get('response_variable', 'http_response')
    status_code_variable = parameters.get('status_code_variable', 'http_status_code')
    response_headers_variable = parameters.get('response_headers_variable', 'http_response_headers')

    if not url:
        raise ValueError("URL é obrigatória")

    if not REQUESTS_AVAILABLE:
        raise RuntimeError("Biblioteca 'requests' não está disponível")

    # Resolver variáveis
    url = context.resolve_variable_references(url)

    context.log(f"🌐 Requisição HTTP {method}: {url}")

    try:
        # Preparar headers com encoding
        if isinstance(headers, dict):
            # Resolver variáveis nos headers
            resolved_headers = {}
            for key, value in headers.items():
                resolved_key = context.resolve_variable_references(str(key))
                resolved_value = context.resolve_variable_references(str(value))
                resolved_headers[resolved_key] = resolved_value
            headers = resolved_headers
        else:
            headers = {}

        # Adicionar User-Agent padrão se não especificado
        if 'User-Agent' not in headers:
            headers['User-Agent'] = 'RPA-Studio/1.0'

        # Preparar dados
        if data and isinstance(data, str):
            data = context.resolve_variable_references(data)
            # Tentar decodificar JSON se necessário
            try:
                data = json.loads(data)
            except (json.JSONDecodeError, TypeError):
                pass  # Manter como string

        if json_data and isinstance(json_data, str):
            json_data = context.resolve_variable_references(json_data)
            try:
                json_data = json.loads(json_data)
            except (json.JSONDecodeError, TypeError):
                raise ValueError("json_data deve ser um JSON válido")

        # Preparar parâmetros
        if isinstance(params, dict):
            resolved_params = {}
            for key, value in params.items():
                resolved_key = context.resolve_variable_references(str(key))
                resolved_value = context.resolve_variable_references(str(value))
                resolved_params[resolved_key] = resolved_value
            params = resolved_params

        # Realizar requisição
        start_time = time.time()

        response = requests.request(
            method=method,
            url=url,
            headers=headers,
            data=data,
            json=json_data,
            params=params,
            timeout=timeout,
            verify=verify_ssl,
            allow_redirects=follow_redirects
        )

        end_time = time.time()
        duration = end_time - start_time

        # Definir encoding se necessário
        if encoding and hasattr(response, 'encoding'):
            response.encoding = encoding

        # Processar resposta
        response_text = ""
        response_json = None

        try:
            response_text = response.text
        except UnicodeDecodeError:
            try:
                response_text = response.content.decode(encoding)
            except UnicodeDecodeError:
                response_text = str(response.content)

        # Tentar parsing JSON se response parece ser JSON
        content_type = response.headers.get('Content-Type', '').lower()
        if 'application/json' in content_type or response_text.strip().startswith('{'):
            try:
                response_json = response.json()
            except (json.JSONDecodeError, ValueError):
                pass

        # Armazenar resultados em variáveis
        context.set_variable(response_variable, response_text)
        context.set_variable(status_code_variable, response.status_code)
        context.set_variable(response_headers_variable, dict(response.headers))

        # Armazenar JSON se disponível
        if response_json is not None:
            context.set_variable(f"{response_variable}_json", response_json)

        context.log(f"✅ Requisição concluída: {response.status_code} ({duration:.2f}s)")

        return {
            'url': url,
            'method': method,
            'status_code': response.status_code,
            'response_length': len(response_text),
            'duration_seconds': duration,
            'content_type': content_type,
            'response_variable': response_variable,
            'status_code_variable': status_code_variable,
            'response_headers_variable': response_headers_variable,
            'has_json': response_json is not None,
            'verify_ssl': verify_ssl,
            'follow_redirects': follow_redirects,
            'encoding': encoding,
            'status': 'success'
        }

    except requests.exceptions.Timeout:
        error_msg = f"Timeout na requisição para {url} ({timeout}s)"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except requests.exceptions.ConnectionError:
        error_msg = f"Erro de conexão para {url}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except requests.exceptions.RequestException as e:
        error_msg = f"Erro na requisição HTTP: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Erro na atividade HTTP: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_delay_activity(context, parameters: Dict[str, Any]):
    """Atividade para adicionar delay/pausa"""
    duration = parameters.get('duration', 1.0)
    unit = parameters.get('unit', 'seconds')
    message = parameters.get('message', '')
    show_countdown = parameters.get('show_countdown', False)

    # Resolver variáveis
    duration = float(context.resolve_variable_references(str(duration)))

    # Converter unidades
    seconds = duration
    if unit == 'minutes':
        seconds = duration * 60
    elif unit == 'milliseconds':
        seconds = duration / 1000

    if message:
        message = context.resolve_variable_references(message)
        context.log(f"⏱️ {message}")
    else:
        context.log(f"⏱️ Aguardando {duration} {unit}...")

    try:
        if show_countdown and seconds >= 1:
            # Mostrar countdown para delays longos
            remaining = int(seconds)
            while remaining > 0:
                context.log(f"⏳ {remaining}s restantes...")
                time.sleep(1)
                remaining -= 1
        else:
            # Sleep direto para delays curtos
            time.sleep(seconds)

        context.log("✅ Delay concluído")

        return {
            'duration': duration,
            'unit': unit,
            'seconds': seconds,
            'message': message,
            'show_countdown': show_countdown,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro no delay: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_generate_uuid_activity(context, parameters: Dict[str, Any]):
    """Atividade para gerar UUID único"""
    variable_name = parameters.get('variable_name', 'generated_uuid')
    uuid_type = parameters.get('uuid_type', 'uuid4')
    format_type = parameters.get('format', 'string')
    uppercase = parameters.get('uppercase', False)

    context.log(f"🆔 Gerando UUID do tipo: {uuid_type}")

    try:
        # Gerar UUID baseado no tipo
        if uuid_type == 'uuid1':
            generated_uuid = uuid.uuid1()
        elif uuid_type == 'uuid4':
            generated_uuid = uuid.uuid4()
        else:
            raise ValueError(f"Tipo de UUID não suportado: {uuid_type}")

        # Formatar UUID
        if format_type == 'string':
            uuid_value = str(generated_uuid)
            if uppercase:
                uuid_value = uuid_value.upper()
        elif format_type == 'hex':
            uuid_value = generated_uuid.hex
            if uppercase:
                uuid_value = uuid_value.upper()
        elif format_type == 'bytes':
            uuid_value = generated_uuid.bytes
        else:
            raise ValueError(f"Formato não suportado: {format_type}")

        # Armazenar em variável
        context.set_variable(variable_name, uuid_value)

        context.log(f"✅ UUID gerado: {str(uuid_value)[:50]}{'...' if len(str(uuid_value)) > 50 else ''}")

        return {
            'uuid': str(generated_uuid),
            'uuid_value': uuid_value,
            'uuid_type': uuid_type,
            'format': format_type,
            'uppercase': uppercase,
            'variable_name': variable_name,
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro ao gerar UUID: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_json_parse_activity(context, parameters: Dict[str, Any]):
    """Atividade para processar JSON"""
    json_text = parameters.get('json_text', '')
    variable_name = parameters.get('variable_name', 'parsed_json')
    json_path = parameters.get('json_path', '')
    default_value = parameters.get('default_value', None)
    
    if not json_text:
        raise ValueError("Texto JSON é obrigatório")

    # Resolver variáveis
    json_text = context.resolve_variable_references(json_text)

    context.log(f"📋 Processando JSON...")

    try:
        # Parse do JSON
        parsed_data = json.loads(json_text)

        # Se especificou um caminho JSON, extrair valor específico
        if json_path:
            # Implementação básica de JSONPath
            result = parsed_data
            
            # Split path por pontos, mas cuidado com arrays
            path_parts = json_path.replace('[', '.[').split('.')
            
            for part in path_parts:
                if not part:
                    continue
                    
                if part.startswith('[') and part.endswith(']'):
                    # Acesso a array
                    index = int(part[1:-1])
                    if isinstance(result, list) and 0 <= index < len(result):
                        result = result[index]
                    else:
                        result = default_value
                        break
                else:
                    # Acesso a propriedade
                    if isinstance(result, dict) and part in result:
                        result = result[part]
                    else:
                        result = default_value
                        break
            
            context.set_variable(variable_name, result)
            context.log(f"✅ Valor extraído do caminho '{json_path}': {str(result)[:100]}{'...' if len(str(result)) > 100 else ''}")
        else:
            # Armazenar JSON completo
            context.set_variable(variable_name, parsed_data)
            context.log(f"✅ JSON processado com {len(parsed_data) if isinstance(parsed_data, (dict, list)) else 'sucesso'}")

        return {
            'json_text_length': len(json_text),
            'parsed_data': parsed_data,
            'json_path': json_path,
            'variable_name': variable_name,
            'data_type': type(parsed_data).__name__,
            'has_path': bool(json_path),
            'default_value': default_value,
            'status': 'success'
        }

    except json.JSONDecodeError as e:
        error_msg = f"JSON inválido: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    except Exception as e:
        error_msg = f"Erro ao processar JSON: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_timestamp_activity(context, parameters: Dict[str, Any]):
    """Atividade para obter timestamp atual"""
    format_type = parameters.get('format', 'iso')
    variable_name = parameters.get('variable_name', 'current_timestamp')
    timezone = parameters.get('timezone', 'local')
    add_seconds = parameters.get('add_seconds', 0)
    custom_format = parameters.get('custom_format', '')

    context.log(f"🕒 Obtendo timestamp: formato {format_type}")

    try:
        from datetime import timezone as tz, timedelta
        
        # Obter datetime atual
        now = datetime.now()
        
        # Adicionar/subtrair segundos se especificado
        if add_seconds:
            add_seconds = float(context.resolve_variable_references(str(add_seconds)))
            now = now + timedelta(seconds=add_seconds)

        # Aplicar timezone se especificado
        if timezone == 'utc':
            now = now.replace(tzinfo=tz.utc)

        # Formatar timestamp
        if format_type == 'iso':
            timestamp = now.isoformat()
        elif format_type == 'epoch':
            timestamp = int(now.timestamp())
        elif format_type == 'epoch_ms':
            timestamp = int(now.timestamp() * 1000)
        elif format_type == 'custom' and custom_format:
            custom_format = context.resolve_variable_references(custom_format)
            timestamp = now.strftime(custom_format)
        elif format_type == 'readable':
            timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
        elif format_type == 'date_only':
            timestamp = now.strftime("%Y-%m-%d")
        elif format_type == 'time_only':
            timestamp = now.strftime("%H:%M:%S")
        else:
            raise ValueError(f"Formato não suportado: {format_type}")

        # Armazenar em variável
        context.set_variable(variable_name, timestamp)

        context.log(f"✅ Timestamp obtido: {timestamp}")

        return {
            'timestamp': timestamp,
            'format': format_type,
            'variable_name': variable_name,
            'timezone': timezone,
            'add_seconds': add_seconds,
            'custom_format': custom_format,
            'datetime_object': now.isoformat(),
            'status': 'success'
        }

    except Exception as e:
        error_msg = f"Erro ao obter timestamp: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)