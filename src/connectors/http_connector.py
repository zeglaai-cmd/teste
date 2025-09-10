"""
HTTP Connector - Conector completo para requisições HTTP/REST
Arquivo: src/connectors/http_connector.py
"""

import logging
import json
import time
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from pathlib import Path
import tempfile
import mimetypes

# === HTTP LIBRARIES ===
try:
    import requests
    from requests.auth import HTTPBasicAuth, HTTPDigestAuth
    import urllib3
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    print("⚠️ Requests library não disponível. Execute: pip install requests")

# === ASYNC HTTP ===
try:
    import aiohttp
    import asyncio
    ASYNC_HTTP_AVAILABLE = True
except ImportError:
    ASYNC_HTTP_AVAILABLE = False
    print("⚠️ Async HTTP não disponível. Execute: pip install aiohttp")

class HTTPConnector:
    """Conector HTTP/REST completo com logs detalhados"""
    
    def __init__(self, base_url: str = "", default_headers: Dict[str, str] = None,
                 timeout: int = 30, verify_ssl: bool = True, 
                 max_retries: int = 3, retry_delay: float = 1.0):
        """
        Inicializar conector HTTP
        
        Args:
            base_url: URL base para todas as requisições
            default_headers: Headers padrão
            timeout: Timeout em segundos
            verify_ssl: Verificar certificados SSL
            max_retries: Número máximo de tentativas
            retry_delay: Delay entre tentativas
        """
        
        if not REQUESTS_AVAILABLE:
            raise RuntimeError("Biblioteca requests não disponível")
        
        self.base_url = base_url.rstrip('/')
        self.default_headers = default_headers or {}
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Configurar logging
        self.logger = logging.getLogger("http_connector")
        
        # Session para reutilizar conexões
        self.session = requests.Session()
        
        # Configurar headers padrão
        self.session.headers.update({
            'User-Agent': 'RPA-Studio/1.0.0',
            'Accept': 'application/json, text/plain, */*',
            'Content-Type': 'application/json'
        })
        
        if self.default_headers:
            self.session.headers.update(self.default_headers)
        
        # Configurar SSL
        if not verify_ssl:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            self.session.verify = False
        
        self.logger.info(f"🌐 HTTP Connector inicializado: {base_url}")
        self.logger.info(f"⚙️ Timeout: {timeout}s, SSL: {verify_ssl}, Retries: {max_retries}")
    
    def get(self, endpoint: str, params: Dict[str, Any] = None, 
            headers: Dict[str, str] = None, **kwargs) -> Dict[str, Any]:
        """
        Realizar requisição GET
        
        Args:
            endpoint: Endpoint da API
            params: Parâmetros de query
            headers: Headers adicionais
            **kwargs: Argumentos adicionais para requests
        
        Returns:
            Dicionário com resposta da requisição
        """
        
        return self._make_request('GET', endpoint, params=params, 
                                headers=headers, **kwargs)
    
    def post(self, endpoint: str, data: Any = None, json_data: Dict[str, Any] = None,
             headers: Dict[str, str] = None, files: Dict[str, Any] = None, **kwargs) -> Dict[str, Any]:
        """
        Realizar requisição POST
        
        Args:
            endpoint: Endpoint da API
            data: Dados do corpo (raw)
            json_data: Dados JSON
            headers: Headers adicionais
            files: Arquivos para upload
            **kwargs: Argumentos adicionais
        
        Returns:
            Dicionário com resposta da requisição
        """
        
        return self._make_request('POST', endpoint, data=data, json_data=json_data,
                                headers=headers, files=files, **kwargs)
    
    def put(self, endpoint: str, data: Any = None, json_data: Dict[str, Any] = None,
            headers: Dict[str, str] = None, **kwargs) -> Dict[str, Any]:
        """Realizar requisição PUT"""
        
        return self._make_request('PUT', endpoint, data=data, json_data=json_data,
                                headers=headers, **kwargs)
    
    def patch(self, endpoint: str, data: Any = None, json_data: Dict[str, Any] = None,
              headers: Dict[str, str] = None, **kwargs) -> Dict[str, Any]:
        """Realizar requisição PATCH"""
        
        return self._make_request('PATCH', endpoint, data=data, json_data=json_data,
                                headers=headers, **kwargs)
    
    def delete(self, endpoint: str, params: Dict[str, Any] = None,
               headers: Dict[str, str] = None, **kwargs) -> Dict[str, Any]:
        """Realizar requisição DELETE"""
        
        return self._make_request('DELETE', endpoint, params=params,
                                headers=headers, **kwargs)
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Fazer requisição HTTP com retry e logs detalhados
        
        Args:
            method: Método HTTP
            endpoint: Endpoint
            **kwargs: Argumentos da requisição
        
        Returns:
            Dicionário com dados da resposta
        """
        
        # Construir URL completa
        if endpoint.startswith('http'):
            url = endpoint
        else:
            endpoint = endpoint.lstrip('/')
            url = f"{self.base_url}/{endpoint}" if self.base_url else endpoint
        
        # Preparar parâmetros da requisição
        request_params = {
            'timeout': kwargs.pop('timeout', self.timeout)
        }
        
        # Headers
        headers = kwargs.pop('headers', {})
        if headers:
            request_params['headers'] = {**self.session.headers, **headers}
        
        # Parâmetros de query
        if 'params' in kwargs:
            request_params['params'] = kwargs.pop('params')
        
        # Dados do corpo
        if 'json_data' in kwargs:
            request_params['json'] = kwargs.pop('json_data')
        elif 'data' in kwargs:
            request_params['data'] = kwargs.pop('data')
        
        # Arquivos
        if 'files' in kwargs:
            request_params['files'] = kwargs.pop('files')
            # Remover Content-Type para multipart
            if 'headers' in request_params and 'Content-Type' in request_params['headers']:
                del request_params['headers']['Content-Type']
        
        # Outros parâmetros
        request_params.update(kwargs)
        
        # Log da requisição
        self.logger.info(f"🚀 {method} {url}")
        if 'params' in request_params:
            self.logger.debug(f"📋 Query params: {request_params['params']}")
        if 'json' in request_params:
            self.logger.debug(f"📤 JSON data: {json.dumps(request_params['json'], indent=2)[:500]}...")
        if 'files' in request_params:
            self.logger.debug(f"📎 Files: {list(request_params['files'].keys())}")
        
        # Executar requisição com retry
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                start_time = time.time()
                
                # Fazer requisição
                response = self.session.request(method, url, **request_params)
                
                # Calcular tempo de resposta
                response_time = (time.time() - start_time) * 1000
                
                # Log da resposta
                self.logger.info(f"📡 Resposta: {response.status_code} em {response_time:.0f}ms")
                self.logger.debug(f"📋 Headers da resposta: {dict(response.headers)}")
                
                # Verificar se houve erro HTTP
                response.raise_for_status()
                
                # Processar resposta
                response_data = self._process_response(response)
                
                # Adicionar metadados da requisição
                response_data['_request_info'] = {
                    'method': method,
                    'url': url,
                    'status_code': response.status_code,
                    'response_time_ms': response_time,
                    'attempt': attempt + 1,
                    'headers': dict(response.headers),
                    'encoding': response.encoding
                }
                
                self.logger.info(f"✅ Requisição bem-sucedida na tentativa {attempt + 1}")
                
                return response_data
            
            except requests.exceptions.RequestException as e:
                last_exception = e
                
                self.logger.warning(f"⚠️ Tentativa {attempt + 1} falhou: {str(e)}")
                
                # Se não é a última tentativa, aguardar e tentar novamente
                if attempt < self.max_retries:
                    wait_time = self.retry_delay * (2 ** attempt)  # Backoff exponencial
                    self.logger.info(f"⏱️ Aguardando {wait_time:.1f}s antes da próxima tentativa")
                    time.sleep(wait_time)
                else:
                    self.logger.error(f"❌ Todas as {self.max_retries + 1} tentativas falharam")
        
        # Se chegou aqui, todas as tentativas falharam
        raise last_exception
    
    def _process_response(self, response: requests.Response) -> Dict[str, Any]:
        """
        Processar resposta HTTP
        
        Args:
            response: Objeto Response do requests
        
        Returns:
            Dicionário com dados da resposta
        """
        
        try:
            content_type = response.headers.get('content-type', '').lower()
            
            # Tentar fazer parse JSON
            if 'application/json' in content_type or 'text/json' in content_type:
                try:
                    data = response.json()
                    self.logger.debug(f"📥 JSON recebido: {len(str(data))} caracteres")
                    return data
                except json.JSONDecodeError:
                    self.logger.warning("⚠️ Erro ao fazer parse do JSON, retornando texto")
            
            # Resposta de texto
            if content_type.startswith('text/') or 'xml' in content_type:
                text_data = response.text
                self.logger.debug(f"📄 Texto recebido: {len(text_data)} caracteres")
                
                return {
                    'content': text_data,
                    'content_type': content_type
                }
            
            # Dados binários
            if response.content:
                self.logger.debug(f"📦 Dados binários: {len(response.content)} bytes")
                
                return {
                    'content': response.content,
                    'content_type': content_type,
                    'size_bytes': len(response.content)
                }
            
            # Resposta vazia
            return {'message': 'Empty response', 'content_type': content_type}
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao processar resposta: {e}")
            
            # Fallback para texto bruto
            return {
                'content': response.text if hasattr(response, 'text') else str(response.content),
                'error': str(e)
            }
    
    def upload_file(self, endpoint: str, file_path: str, field_name: str = 'file',
                   additional_data: Dict[str, Any] = None, 
                   headers: Dict[str, str] = None) -> Dict[str, Any]:
        """
        Fazer upload de arquivo
        
        Args:
            endpoint: Endpoint para upload
            file_path: Caminho do arquivo
            field_name: Nome do campo no formulário
            additional_data: Dados adicionais do formulário
            headers: Headers adicionais
        
        Returns:
            Resposta da requisição
        """
        
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        self.logger.info(f"📤 Upload de arquivo: {file_path.name}")
        
        # Determinar tipo MIME
        mime_type, _ = mimetypes.guess_type(str(file_path))
        if not mime_type:
            mime_type = 'application/octet-stream'
        
        self.logger.debug(f"📋 Tipo MIME: {mime_type}")
        
        try:
            with open(file_path, 'rb') as f:
                files = {
                    field_name: (file_path.name, f, mime_type)
                }
                
                # Dados adicionais do formulário
                data = additional_data or {}
                
                response = self.post(
                    endpoint=endpoint,
                    files=files,
                    data=data,  # Usar data ao invés de json_data para multipart
                    headers=headers
                )
                
                self.logger.info(f"✅ Upload concluído: {file_path.name}")
                
                return response
        
        except Exception as e:
            self.logger.error(f"❌ Erro no upload: {e}")
            raise
    
    def download_file(self, endpoint: str, file_path: str, 
                     params: Dict[str, Any] = None,
                     headers: Dict[str, str] = None, 
                     chunk_size: int = 8192) -> Dict[str, Any]:
        """
        Fazer download de arquivo
        
        Args:
            endpoint: Endpoint para download
            file_path: Caminho para salvar arquivo
            params: Parâmetros da requisição
            headers: Headers adicionais
            chunk_size: Tamanho do chunk para streaming
        
        Returns:
            Informações do download
        """
        
        # Construir URL
        if endpoint.startswith('http'):
            url = endpoint
        else:
            endpoint = endpoint.lstrip('/')
            url = f"{self.base_url}/{endpoint}" if self.base_url else endpoint
        
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"📥 Download: {url} → {file_path}")
        
        try:
            # Fazer requisição com streaming
            request_params = {
                'stream': True,
                'timeout': self.timeout
            }
            
            if params:
                request_params['params'] = params
            
            if headers:
                request_params['headers'] = {**self.session.headers, **headers}
            
            start_time = time.time()
            
            with self.session.get(url, **request_params) as response:
                response.raise_for_status()
                
                # Obter informações do arquivo
                content_length = response.headers.get('content-length')
                content_type = response.headers.get('content-type', 'unknown')
                file_size = int(content_length) if content_length else 0
                
                self.logger.info(f"📊 Arquivo: {file_size} bytes, tipo: {content_type}")
                
                # Download com chunks
                downloaded_bytes = 0
                
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=chunk_size):
                        if chunk:  # Filtrar chunks vazios
                            f.write(chunk)
                            downloaded_bytes += len(chunk)
                            
                            # Log de progresso a cada 1MB
                            if downloaded_bytes % (1024 * 1024) == 0:
                                progress = (downloaded_bytes / file_size * 100) if file_size > 0 else 0
                                self.logger.debug(f"📊 Progresso: {progress:.1f}% ({downloaded_bytes:,} bytes)")
                
                download_time = time.time() - start_time
                speed_mbps = (downloaded_bytes / 1024 / 1024) / download_time if download_time > 0 else 0
                
                self.logger.info(f"✅ Download concluído em {download_time:.1f}s ({speed_mbps:.1f} MB/s)")
                
                return {
                    'file_path': str(file_path),
                    'file_size': downloaded_bytes,
                    'content_type': content_type,
                    'download_time_seconds': download_time,
                    'speed_mbps': speed_mbps,
                    'status': 'success'
                }
        
        except Exception as e:
            self.logger.error(f"❌ Erro no download: {e}")
            
            # Remover arquivo parcial em caso de erro
            if file_path.exists():
                file_path.unlink()
            
            raise
    
    def set_authentication(self, auth_type: str, **auth_params):
        """
        Configurar autenticação
        
        Args:
            auth_type: Tipo de autenticação (basic, bearer, digest, api_key)
            **auth_params: Parâmetros de autenticação
        """
        
        self.logger.info(f"🔐 Configurando autenticação: {auth_type}")
        
        if auth_type == 'basic':
            username = auth_params.get('username')
            password = auth_params.get('password')
            
            if not username or not password:
                raise ValueError("Username e password são obrigatórios para basic auth")
            
            self.session.auth = HTTPBasicAuth(username, password)
            self.logger.debug(f"🔑 Basic auth configurado para usuário: {username}")
        
        elif auth_type == 'bearer':
            token = auth_params.get('token')
            
            if not token:
                raise ValueError("Token é obrigatório para bearer auth")
            
            self.session.headers['Authorization'] = f"Bearer {token}"
            self.logger.debug(f"🔑 Bearer token configurado")
        
        elif auth_type == 'digest':
            username = auth_params.get('username')
            password = auth_params.get('password')
            
            if not username or not password:
                raise ValueError("Username e password são obrigatórios para digest auth")
            
            self.session.auth = HTTPDigestAuth(username, password)
            self.logger.debug(f"🔑 Digest auth configurado para usuário: {username}")
        
        elif auth_type == 'api_key':
            api_key = auth_params.get('api_key')
            header_name = auth_params.get('header_name', 'X-API-Key')
            
            if not api_key:
                raise ValueError("API key é obrigatória")
            
            self.session.headers[header_name] = api_key
            self.logger.debug(f"🔑 API key configurada no header: {header_name}")
        
        else:
            raise ValueError(f"Tipo de autenticação não suportado: {auth_type}")
    
    def clear_authentication(self):
        """Limpar configurações de autenticação"""
        
        self.session.auth = None
        
        # Remover headers de autenticação
        auth_headers = ['Authorization', 'X-API-Key', 'X-Auth-Token']
        for header in auth_headers:
            self.session.headers.pop(header, None)
        
        self.logger.info("🔓 Autenticação removida")
    
    def close(self):
        """Fechar sessão HTTP"""
        
        if self.session:
            self.session.close()
            self.logger.info("🔌 Sessão HTTP fechada")

# ==================== FACTORY FUNCTIONS ====================

def create_http_connector(base_url: str = "", **kwargs) -> HTTPConnector:
    """
    Criar conector HTTP configurado
    
    Args:
        base_url: URL base
        **kwargs: Argumentos adicionais para HTTPConnector
    
    Returns:
        Instância configurada do HTTPConnector
    """
    
    return HTTPConnector(base_url=base_url, **kwargs)

def create_rest_api_connector(base_url: str, api_key: str = "", 
                             auth_type: str = "bearer", **kwargs) -> HTTPConnector:
    """
    Criar conector para API REST
    
    Args:
        base_url: URL base da API
        api_key: Chave da API
        auth_type: Tipo de autenticação
        **kwargs: Argumentos adicionais
    
    Returns:
        Conector configurado para REST API
    """
    
    connector = HTTPConnector(base_url=base_url, **kwargs)
    
    # Configurar headers para REST API
    connector.session.headers.update({
        'Accept': 'application/json',
        'Content-Type': 'application/json'
    })
    
    # Configurar autenticação se fornecida
    if api_key:
        if auth_type == "bearer":
            connector.set_authentication("bearer", token=api_key)
        elif auth_type == "api_key":
            connector.set_authentication("api_key", api_key=api_key)
    
    return connector

# ==================== ACTIVITY FUNCTIONS ====================

def execute_http_request_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para fazer requisição HTTP
    
    Parâmetros:
    - method: Método HTTP (GET, POST, PUT, DELETE, etc.)
    - url: URL da requisição
    - headers: Headers personalizados
    - params: Parâmetros de query
    - json_data: Dados JSON para enviar
    - auth_type: Tipo de autenticação
    - auth_username: Username para autenticação
    - auth_password: Password para autenticação
    - timeout: Timeout da requisição
    - variable_name: Nome da variável para resposta
    """
    
    method = parameters.get('method', 'GET').upper()
    url = parameters.get('url', '')
    headers = parameters.get('headers', {})
    params = parameters.get('params', {})
    json_data = parameters.get('json_data', {})
    auth_type = parameters.get('auth_type', '')
    auth_username = parameters.get('auth_username', '')
    auth_password = parameters.get('auth_password', '')
    timeout = parameters.get('timeout', 30)
    variable_name = parameters.get('variable_name', 'http_response')
    
    if not url:
        raise ValueError("URL é obrigatória")
    
    # Resolver variáveis
    if isinstance(url, str) and '${' in url:
        url = context.resolve_variable_references(url)
    
    context.log(f"🌐 Requisição HTTP: {method} {url}")
    
    try:
        # Criar conector
        connector = HTTPConnector(timeout=timeout)
        
        # Configurar autenticação se necessária
        if auth_type and auth_username and auth_password:
            connector.set_authentication(auth_type, 
                                       username=auth_username, 
                                       password=auth_password)
        
        # Fazer requisição baseada no método
        if method == 'GET':
            response = connector.get(url, params=params, headers=headers)
        elif method == 'POST':
            response = connector.post(url, json_data=json_data, headers=headers)
        elif method == 'PUT':
            response = connector.put(url, json_data=json_data, headers=headers)
        elif method == 'DELETE':
            response = connector.delete(url, params=params, headers=headers)
        else:
            raise ValueError(f"Método HTTP não suportado: {method}")
        
        # Armazenar resposta
        context.set_variable(variable_name, response)
        
        # Fechar conector
        connector.close()
        
        # Informações da resposta
        response_info = response.get('_request_info', {})
        
        context.log(f"✅ Requisição concluída: {response_info.get('status_code', 'N/A')}")
        
        return {
            'method': method,
            'url': url,
            'status_code': response_info.get('status_code'),
            'response_time_ms': response_info.get('response_time_ms'),
            'variable_name': variable_name,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro na requisição HTTP: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)