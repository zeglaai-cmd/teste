"""
AI Integration - Integração com IA (CORRIGIDO - sem duplicações)

Arquivo: src/activities/ai_integration.py
"""

import json
import logging
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import time

# Verificações seguras de importação
OPENAI_AVAILABLE = False
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    print("⚠️ openai não instalado. Execute: pip install openai")

ANTHROPIC_AVAILABLE = False
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    print("⚠️ anthropic não instalado. Execute: pip install anthropic")

REQUESTS_AVAILABLE = False  
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    print("⚠️ requests não instalado. Execute: pip install requests")

# Imports internos corrigidos (sem circulares)
try:
    from src.activities.file_handling import execute_pdf_read_activity, execute_read_file_activity
    FILE_HANDLING_AVAILABLE = True
except ImportError:
    print("⚠️ file_handling não disponível")
    FILE_HANDLING_AVAILABLE = False

class AIProvider:
    """Provedor base para integrações de IA"""
    
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model
        self.logger = logging.getLogger(f"ai_provider_{self.__class__.__name__}")
    
    def chat_completion(self, messages: List[Dict], **kwargs) -> Dict[str, Any]:
        """Método base para chat completion - deve ser implementado pelas subclasses"""
        raise NotImplementedError("Subclasses devem implementar chat_completion")
    
    def validate_api_key(self) -> bool:
        """Validar chave API"""
        return bool(self.api_key and len(self.api_key) > 10)

class OpenAIProvider(AIProvider):
    """Provedor OpenAI/ChatGPT"""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        super().__init__(api_key, model)
        
        if not OPENAI_AVAILABLE:
            raise RuntimeError("Biblioteca OpenAI não está disponível")
        
        self.client = openai.OpenAI(api_key=api_key)
    
    def chat_completion(self, messages: List[Dict], **kwargs) -> Dict[str, Any]:
        """Chat completion com OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=kwargs.get('temperature', 0.7),
                max_tokens=kwargs.get('max_tokens', 2000),
                top_p=kwargs.get('top_p', 1.0),
                frequency_penalty=kwargs.get('frequency_penalty', 0.0),
                presence_penalty=kwargs.get('presence_penalty', 0.0)
            )
            
            return {
                'content': response.choices[0].message.content,
                'model': response.model,
                'usage': {
                    'prompt_tokens': response.usage.prompt_tokens,
                    'completion_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                'finish_reason': response.choices[0].finish_reason,
                'provider': 'openai'
            }
            
        except Exception as e:
            self.logger.error(f"Erro na API OpenAI: {e}")
            raise

class AnthropicProvider(AIProvider):
    """Provedor Anthropic/Claude"""
    
    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        super().__init__(api_key, model)
        
        if not ANTHROPIC_AVAILABLE:
            raise RuntimeError("Biblioteca Anthropic não está disponível")
        
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def chat_completion(self, messages: List[Dict], **kwargs) -> Dict[str, Any]:
        """Chat completion com Anthropic Claude"""
        try:
            # Converter formato de mensagens se necessário
            claude_messages = self._convert_messages_format(messages)
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=kwargs.get('max_tokens', 2000),
                temperature=kwargs.get('temperature', 0.7),
                messages=claude_messages
            )
            
            return {
                'content': response.content[0].text if response.content else '',
                'model': response.model,
                'usage': {
                    'prompt_tokens': getattr(response.usage, 'input_tokens', 0),
                    'completion_tokens': getattr(response.usage, 'output_tokens', 0),
                    'total_tokens': getattr(response.usage, 'input_tokens', 0) + getattr(response.usage, 'output_tokens', 0)
                },
                'finish_reason': getattr(response, 'stop_reason', 'stop'),
                'provider': 'anthropic'
            }
            
        except Exception as e:
            self.logger.error(f"Erro na API Anthropic: {e}")
            raise
    
    def _convert_messages_format(self, messages: List[Dict]) -> List[Dict]:
        """Converter formato de mensagens para Claude"""
        converted = []
        for msg in messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            
            # Claude usa 'human' e 'assistant' ao invés de 'user' e 'assistant'
            if role == 'user':
                role = 'human'
            elif role == 'system':
                # Sistema vira human com prefixo
                role = 'human'
                content = f"[SYSTEM] {content}"
            
            converted.append({'role': role, 'content': content})
        
        return converted

class CustomAPIProvider(AIProvider):
    """Provedor para APIs customizadas/locais"""
    
    def __init__(self, api_key: str, model: str, base_url: str):
        super().__init__(api_key, model)
        self.base_url = base_url.rstrip('/')
        
        if not REQUESTS_AVAILABLE:
            raise RuntimeError("Biblioteca requests não está disponível")
    
    def chat_completion(self, messages: List[Dict], **kwargs) -> Dict[str, Any]:
        """Chat completion com API customizada"""
        try:
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'model': self.model,
                'messages': messages,
                'temperature': kwargs.get('temperature', 0.7),
                'max_tokens': kwargs.get('max_tokens', 2000)
            }
            
            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=kwargs.get('timeout', 60)
            )
            
            response.raise_for_status()
            data = response.json()
            
            return {
                'content': data['choices'][0]['message']['content'],
                'model': data.get('model', self.model),
                'usage': data.get('usage', {}),
                'finish_reason': data['choices'][0].get('finish_reason', 'stop'),
                'provider': 'custom'
            }
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Erro na API customizada: {e}")
            raise
        except Exception as e:
            self.logger.error(f"Erro no processamento da resposta: {e}")
            raise

def execute_ai_chat_activity(context, parameters: Dict[str, Any]):
    """Atividade principal de chat com IA (versão unificada)"""
    # Parâmetros de configuração
    provider = parameters.get('provider', 'openai')
    api_key = parameters.get('api_key', '')
    model = parameters.get('model', '')
    base_url = parameters.get('base_url', '')  # Para APIs customizadas
    
    # Parâmetros da conversa
    messages = parameters.get('messages', [])
    system_message = parameters.get('system_message', '')
    user_message = parameters.get('user_message', '')
    
    # Parâmetros de geração
    temperature = parameters.get('temperature', 0.7)
    max_tokens = parameters.get('max_tokens', 2000)
    top_p = parameters.get('top_p', 1.0)
    frequency_penalty = parameters.get('frequency_penalty', 0.0)
    presence_penalty = parameters.get('presence_penalty', 0.0)
    timeout = parameters.get('timeout', 60)
    
    # Parâmetros de saída
    response_variable = parameters.get('response_variable', 'ai_response')
    usage_variable = parameters.get('usage_variable', 'ai_usage')
    
    context.log(f"🤖 Iniciando chat com IA: {provider}")
    
    try:
        # Validar parâmetros obrigatórios
        if not api_key:
            raise ValueError("API key é obrigatória")
        
        # Resolver variáveis nos parâmetros
        api_key = context.resolve_variable_references(api_key)
        if system_message:
            system_message = context.resolve_variable_references(system_message)
        if user_message:
            user_message = context.resolve_variable_references(user_message)
        
        # Preparar mensagens
        chat_messages = []
        
        # Adicionar mensagem de sistema se especificada
        if system_message:
            chat_messages.append({
                'role': 'system',
                'content': system_message
            })
        
        # Adicionar mensagens existentes
        if messages:
            if isinstance(messages, str):
                # Se for string, tentar parse JSON
                try:
                    messages = json.loads(context.resolve_variable_references(messages))
                except json.JSONDecodeError:
                    raise ValueError("Messages deve ser uma lista válida ou JSON")
            
            for msg in messages:
                if isinstance(msg, dict) and 'role' in msg and 'content' in msg:
                    resolved_content = context.resolve_variable_references(msg['content'])
                    chat_messages.append({
                        'role': msg['role'],
                        'content': resolved_content
                    })
        
        # Adicionar mensagem do usuário se especificada
        if user_message:
            chat_messages.append({
                'role': 'user',
                'content': user_message
            })
        
        # Validar se há mensagens
        if not chat_messages:
            raise ValueError("Pelo menos uma mensagem deve ser especificada")
        
        # Definir modelo padrão se não especificado
        if not model:
            if provider.lower() == 'openai':
                model = 'gpt-3.5-turbo'
            elif provider.lower() == 'anthropic':
                model = 'claude-3-sonnet-20240229'
            else:
                model = 'default'
        
        model = context.resolve_variable_references(model)
        
        # Criar provedor baseado no tipo
        if provider.lower() == 'openai':
            ai_provider = OpenAIProvider(api_key, model)
        elif provider.lower() == 'anthropic':
            ai_provider = AnthropicProvider(api_key, model)
        elif provider.lower() == 'custom':
            if not base_url:
                raise ValueError("base_url é obrigatório para provider custom")
            base_url = context.resolve_variable_references(base_url)
            ai_provider = CustomAPIProvider(api_key, model, base_url)
        else:
            raise ValueError(f"Provider não suportado: {provider}")
        
        # Validar API key
        if not ai_provider.validate_api_key():
            raise ValueError("API key inválida")
        
        context.log(f"📤 Enviando {len(chat_messages)} mensagem(s) para {provider}")
        
        # Realizar chat completion
        start_time = time.time()
        
        response = ai_provider.chat_completion(
            messages=chat_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            frequency_penalty=frequency_penalty,
            presence_penalty=presence_penalty,
            timeout=timeout
        )
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Extrair resposta
        ai_response = response.get('content', '')
        usage = response.get('usage', {})
        
        # Armazenar resultados em variáveis
        context.set_variable(response_variable, ai_response)
        context.set_variable(usage_variable, usage)
        
        # Log do resultado
        context.log(f"✅ Resposta recebida: {len(ai_response)} caracteres ({duration:.2f}s)")
        if usage.get('total_tokens'):
            context.log(f"📊 Tokens utilizados: {usage['total_tokens']}")
        
        return {
            'provider': provider,
            'model': response.get('model', model),
            'response': ai_response,
            'response_length': len(ai_response),
            'usage': usage,
            'duration_seconds': duration,
            'messages_count': len(chat_messages),
            'response_variable': response_variable,
            'usage_variable': usage_variable,
            'finish_reason': response.get('finish_reason', 'unknown'),
            'temperature': temperature,
            'max_tokens': max_tokens,
            'status': 'success'
        }
        
    except Exception as e:
        error_msg = f"Erro no chat com IA: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_ai_analyze_text_activity(context, parameters: Dict[str, Any]):
    """Atividade para análise de texto com IA"""
    text = parameters.get('text', '')
    analysis_type = parameters.get('analysis_type', 'general')
    custom_prompt = parameters.get('custom_prompt', '')
    
    # Parâmetros do provedor IA
    provider = parameters.get('provider', 'openai')
    api_key = parameters.get('api_key', '')
    model = parameters.get('model', '')
    
    # Variáveis de saída
    result_variable = parameters.get('result_variable', 'analysis_result')
    
    if not text:
        raise ValueError("Texto para análise é obrigatório")
    
    if not api_key:
        raise ValueError("API key é obrigatória")
    
    # Resolver variáveis
    text = context.resolve_variable_references(text)
    api_key = context.resolve_variable_references(api_key)
    
    context.log(f"🔍 Analisando texto com IA: {analysis_type}")
    
    try:
        # Definir prompt baseado no tipo de análise
        system_prompts = {
            'sentiment': 'Analise o sentimento do texto fornecido. Classifique como positivo, negativo ou neutro e explique brevemente o motivo.',
            'summary': 'Faça um resumo conciso do texto fornecido, mantendo os pontos principais.',
            'keywords': 'Extraia as palavras-chave e temas principais do texto fornecido.',
            'entities': 'Identifique e liste as entidades nomeadas (pessoas, lugares, organizações, datas) no texto.',
            'topics': 'Identifique os principais tópicos e temas abordados no texto.',
            'classification': 'Classifique o texto em categorias apropriadas e justifique a classificação.',
            'questions': 'Gere perguntas relevantes baseadas no conteúdo do texto.',
            'general': 'Faça uma análise geral do texto fornecido, incluindo temas, sentimento e pontos importantes.'
        }
        
        if custom_prompt:
            system_message = context.resolve_variable_references(custom_prompt)
        elif analysis_type in system_prompts:
            system_message = system_prompts[analysis_type]
        else:
            system_message = system_prompts['general']
        
        # Usar a atividade de chat para realizar análise
        analysis_parameters = {
            'provider': provider,
            'api_key': api_key,
            'model': model,
            'system_message': system_message,
            'user_message': f"Texto para análise:\n\n{text}",
            'response_variable': result_variable,
            'temperature': 0.3,  # Temperatura baixa para análise mais consistente
            'max_tokens': 1500
        }
        
        # Executar análise usando chat
        chat_result = execute_ai_chat_activity(context, analysis_parameters)
        
        # Obter resultado da análise
        analysis_result = context.get_variable(result_variable, '')
        
        context.log(f"✅ Análise concluída: {len(analysis_result)} caracteres")
        
        return {
            'text_length': len(text),
            'analysis_type': analysis_type,
            'analysis_result': analysis_result,
            'custom_prompt': bool(custom_prompt),
            'provider': provider,
            'model': chat_result.get('model', model),
            'result_variable': result_variable,
            'usage': chat_result.get('usage', {}),
            'duration_seconds': chat_result.get('duration_seconds', 0),
            'status': 'success'
        }
        
    except Exception as e:
        error_msg = f"Erro na análise de texto: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_ai_process_document_activity(context, parameters: Dict[str, Any]):
    """Atividade para processar documento com IA"""
    file_path = parameters.get('file_path', '')
    document_type = parameters.get('document_type', 'auto')  # auto, pdf, text, word
    processing_task = parameters.get('processing_task', 'extract')
    custom_prompt = parameters.get('custom_prompt', '')
    
    # Parâmetros do provedor IA
    provider = parameters.get('provider', 'openai')
    api_key = parameters.get('api_key', '')
    model = parameters.get('model', '')
    
    # Variáveis de saída
    result_variable = parameters.get('result_variable', 'document_result')
    text_variable = parameters.get('text_variable', 'document_text')
    
    if not file_path:
        raise ValueError("Caminho do arquivo é obrigatório")
    
    if not api_key:
        raise ValueError("API key é obrigatória")
    
    if not FILE_HANDLING_AVAILABLE:
        raise RuntimeError("Módulo file_handling não está disponível")
    
    # Resolver variáveis
    file_path = context.resolve_variable_references(file_path)
    api_key = context.resolve_variable_references(api_key)
    
    context.log(f"📄 Processando documento com IA: {Path(file_path).name}")
    
    try:
        # Determinar tipo do documento
        file_path_obj = Path(file_path)
        if document_type == 'auto':
            extension = file_path_obj.suffix.lower()
            if extension == '.pdf':
                document_type = 'pdf'
            elif extension in ['.txt', '.md', '.log']:
                document_type = 'text'
            elif extension in ['.doc', '.docx']:
                document_type = 'word'
            else:
                document_type = 'text'  # Fallback
        
        # Extrair texto do documento
        context.log(f"📖 Extraindo texto do documento ({document_type})")
        
        if document_type == 'pdf':
            # Usar atividade de leitura de PDF
            pdf_parameters = {
                'file_path': file_path,
                'variable_name': text_variable,
                'page_range': 'all',
                'encoding': 'utf-8'
            }
            execute_pdf_read_activity(context, pdf_parameters)
        else:
            # Usar atividade de leitura de arquivo texto
            read_parameters = {
                'file_path': file_path,
                'variable_name': text_variable,
                'encoding': 'utf-8'
            }
            execute_read_file_activity(context, read_parameters)
        
        # Obter texto extraído
        document_text = context.get_variable(text_variable, '')
        
        if not document_text:
            raise Exception("Não foi possível extrair texto do documento")
        
        # Definir prompt baseado na tarefa
        task_prompts = {
            'extract': 'Extraia e organize as informações principais do documento de forma estruturada.',
            'summarize': 'Faça um resumo detalhado do documento, destacando os pontos mais importantes.',
            'analyze': 'Analise o documento identificando temas, estrutura, pontos importantes e conclusões.',
            'classify': 'Classifique o documento em categorias apropriadas e identifique seu propósito.',
            'entities': 'Extraia todas as entidades nomeadas (pessoas, empresas, datas, valores, etc.) do documento.',
            'questions': 'Gere perguntas relevantes baseadas no conteúdo do documento.',
            'translate': 'Traduza o documento mantendo a estrutura e formatação original.',
            'format': 'Reformate o documento melhorando a organização e estrutura do conteúdo.'
        }
        
        if custom_prompt:
            system_message = context.resolve_variable_references(custom_prompt)
        elif processing_task in task_prompts:
            system_message = task_prompts[processing_task]
        else:
            system_message = task_prompts['extract']
        
        # Processar texto com IA em chunks se muito grande
        max_chunk_size = 8000  # Caracteres por chunk
        
        if len(document_text) <= max_chunk_size:
            # Documento pequeno - processar de uma vez
            analysis_parameters = {
                'provider': provider,
                'api_key': api_key,
                'model': model,
                'system_message': system_message,
                'user_message': f"Documento:\n\n{document_text}",
                'response_variable': result_variable,
                'temperature': 0.3,
                'max_tokens': 2000
            }
            
            chat_result = execute_ai_chat_activity(context, analysis_parameters)
        else:
            # Documento grande - processar em chunks
            context.log(f"📚 Documento grande ({len(document_text)} chars), processando em chunks")
            
            chunks = []
            for i in range(0, len(document_text), max_chunk_size):
                chunk = document_text[i:i + max_chunk_size]
                chunks.append(chunk)
            
            chunk_results = []
            for i, chunk in enumerate(chunks):
                context.log(f"📄 Processando chunk {i+1}/{len(chunks)}")
                
                chunk_parameters = {
                    'provider': provider,
                    'api_key': api_key,
                    'model': model,
                    'system_message': f"{system_message} (Parte {i+1} de {len(chunks)})",
                    'user_message': f"Texto da parte {i+1}:\n\n{chunk}",
                    'response_variable': f"chunk_result_{i}",
                    'temperature': 0.3,
                    'max_tokens': 1500
                }
                
                execute_ai_chat_activity(context, chunk_parameters)
                chunk_result = context.get_variable(f"chunk_result_{i}", '')
                chunk_results.append(chunk_result)
                
                # Pequena pausa entre chunks para evitar rate limiting
                time.sleep(1)
            
            # Consolidar resultados dos chunks
            consolidated_prompt = f"""
            Consolide e organize os seguintes resultados de análise de diferentes partes de um documento:
            
            {' '.join([f"Parte {i+1}: {result}" for i, result in enumerate(chunk_results)])}
            
            Forneça uma análise consolidada e coerente.
            """
            
            final_parameters = {
                'provider': provider,
                'api_key': api_key,
                'model': model,
                'user_message': consolidated_prompt,
                'response_variable': result_variable,
                'temperature': 0.3,
                'max_tokens': 2000
            }
            
            chat_result = execute_ai_chat_activity(context, final_parameters)
        
        # Obter resultado final
        final_result = context.get_variable(result_variable, '')
        
        context.log(f"✅ Documento processado: {len(final_result)} caracteres de resultado")
        
        return {
            'file_path': str(file_path_obj),
            'document_type': document_type,
            'processing_task': processing_task,
            'document_size': len(document_text),
            'result_length': len(final_result),
            'provider': provider,
            'model': chat_result.get('model', model),
            'result_variable': result_variable,
            'text_variable': text_variable,
            'usage': chat_result.get('usage', {}),
            'chunks_processed': len(chunks) if len(document_text) > max_chunk_size else 1,
            'custom_prompt': bool(custom_prompt),
            'status': 'success'
        }
        
    except Exception as e:
        error_msg = f"Erro no processamento do documento: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def check_ai_integration_requirements() -> Dict[str, bool]:
    """Verificar se as bibliotecas de IA estão disponíveis"""
    return {
        'openai': OPENAI_AVAILABLE,
        'anthropic': ANTHROPIC_AVAILABLE,
        'requests': REQUESTS_AVAILABLE,
        'file_handling': FILE_HANDLING_AVAILABLE
    }