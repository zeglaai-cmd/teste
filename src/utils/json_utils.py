"""
JSON Utils - Utilitários para manipulação de JSON com logs
Arquivo: src/utils/json_utils.py
"""

import json
import logging
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
from datetime import datetime, date
import decimal

class JSONUtils:
    """Utilitários completos para manipulação de JSON"""
    
    def __init__(self):
        self.logger = logging.getLogger("json_utils")
        self.logger.info("📋 JSON Utils inicializado")
    
    def load_json_file(self, file_path: Union[str, Path], 
                      encoding: str = 'utf-8',
                      default_value: Any = None) -> Any:
        """
        Carregar arquivo JSON com tratamento de erros
        
        Args:
            file_path: Caminho do arquivo JSON
            encoding: Codificação do arquivo
            default_value: Valor padrão se arquivo não existir
        
        Returns:
            Dados JSON carregados
        """
        
        file_path = Path(file_path)
        
        self.logger.debug(f"📂 Carregando JSON: {file_path}")
        
        try:
            if not file_path.exists():
                if default_value is not None:
                    self.logger.info(f"⚠️ Arquivo não existe, usando valor padrão: {file_path}")
                    return default_value
                else:
                    raise FileNotFoundError(f"Arquivo JSON não encontrado: {file_path}")
            
            with open(file_path, 'r', encoding=encoding) as f:
                data = json.load(f)
            
            self.logger.info(f"✅ JSON carregado: {file_path}")
            return data
        
        except json.JSONDecodeError as e:
            error_msg = f"Erro de formato JSON em {file_path}: {e}"
            self.logger.error(f"❌ {error_msg}")
            raise ValueError(error_msg)
        
        except Exception as e:
            error_msg = f"Erro ao carregar JSON {file_path}: {e}"
            self.logger.error(f"❌ {error_msg}")
            raise
    
    def save_json_file(self, data: Any, file_path: Union[str, Path],
                      encoding: str = 'utf-8', indent: int = 2,
                      ensure_ascii: bool = False,
                      create_dirs: bool = True) -> bool:
        """
        Salvar dados em arquivo JSON
        
        Args:
            data: Dados a salvar
            file_path: Caminho do arquivo
            encoding: Codificação
            indent: Indentação
            ensure_ascii: Forçar ASCII
            create_dirs: Criar diretórios se necessário
        
        Returns:
            True se salvou com sucesso
        """
        
        file_path = Path(file_path)
        
        self.logger.debug(f"💾 Salvando JSON: {file_path}")
        
        try:
            # Criar diretório se necessário
            if create_dirs:
                file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Serializar dados com encoder customizado
            json_str = self.to_json_string(data, indent=indent, ensure_ascii=ensure_ascii)
            
            # Salvar arquivo
            with open(file_path, 'w', encoding=encoding) as f:
                f.write(json_str)
            
            file_size = file_path.stat().st_size
            self.logger.info(f"✅ JSON salvo: {file_path} ({file_size} bytes)")
            
            return True
        
        except Exception as e:
            error_msg = f"Erro ao salvar JSON {file_path}: {e}"
            self.logger.error(f"❌ {error_msg}")
            raise
    
    def to_json_string(self, data: Any, indent: Optional[int] = None,
                      ensure_ascii: bool = False, sort_keys: bool = False) -> str:
        """
        Converter dados para string JSON
        
        Args:
            data: Dados a converter
            indent: Indentação (None para compacto)
            ensure_ascii: Forçar ASCII
            sort_keys: Ordenar chaves
        
        Returns:
            String JSON
        """
        
        try:
            return json.dumps(
                data,
                indent=indent,
                ensure_ascii=ensure_ascii,
                sort_keys=sort_keys,
                cls=JSONEncoder,
                separators=(',', ': ') if indent else (',', ':')
            )
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao converter para JSON: {e}")
            raise
    
    def from_json_string(self, json_str: str) -> Any:
        """
        Converter string JSON para dados
        
        Args:
            json_str: String JSON
        
        Returns:
            Dados convertidos
        """
        
        try:
            return json.loads(json_str)
        
        except json.JSONDecodeError as e:
            self.logger.error(f"❌ Erro ao fazer parse de JSON: {e}")
            raise ValueError(f"JSON inválido: {e}")
    
    def validate_json_schema(self, data: Any, schema: Dict[str, Any]) -> bool:
        """
        Validar dados contra schema JSON
        
        Args:
            data: Dados a validar
            schema: Schema de validação
        
        Returns:
            True se válido
        """
        
        try:
            # Importar jsonschema se disponível
            try:
                import jsonschema
                from jsonschema import validate
                
                validate(instance=data, schema=schema)
                self.logger.debug("✅ Dados válidos contra schema")
                return True
            
            except ImportError:
                self.logger.warning("⚠️ jsonschema não disponível, pulando validação")
                return True
            
            except jsonschema.ValidationError as e:
                self.logger.error(f"❌ Dados inválidos: {e.message}")
                return False
        
        except Exception as e:
            self.logger.error(f"❌ Erro na validação de schema: {e}")
            return False
    
    def merge_json_objects(self, obj1: Dict[str, Any], obj2: Dict[str, Any],
                          deep: bool = True) -> Dict[str, Any]:
        """
        Fazer merge de dois objetos JSON
        
        Args:
            obj1: Primeiro objeto
            obj2: Segundo objeto (sobrescreve obj1)
            deep: Merge profundo ou superficial
        
        Returns:
            Objeto combinado
        """
        
        try:
            if not deep:
                # Merge superficial
                result = obj1.copy()
                result.update(obj2)
                return result
            
            # Merge profundo
            result = self._deep_merge(obj1.copy(), obj2)
            
            self.logger.debug("🔀 Merge de objetos JSON realizado")
            return result
        
        except Exception as e:
            self.logger.error(f"❌ Erro no merge de JSON: {e}")
            raise
    
    def _deep_merge(self, dict1: Dict[str, Any], dict2: Dict[str, Any]) -> Dict[str, Any]:
        """Merge profundo recursivo"""
        
        for key, value in dict2.items():
            if key in dict1:
                if isinstance(dict1[key], dict) and isinstance(value, dict):
                    # Merge recursivo para objetos aninhados
                    dict1[key] = self._deep_merge(dict1[key], value)
                elif isinstance(dict1[key], list) and isinstance(value, list):
                    # Combinar listas
                    dict1[key].extend(value)
                else:
                    # Sobrescrever valor
                    dict1[key] = value
            else:
                dict1[key] = value
        
        return dict1
    
    def flatten_json(self, data: Dict[str, Any], separator: str = '.') -> Dict[str, Any]:
        """
        Achatar estrutura JSON aninhada
        
        Args:
            data: Dados JSON aninhados
            separator: Separador para chaves
        
        Returns:
            JSON achatado
        """
        
        try:
            result = {}
            
            def _flatten(obj: Any, parent_key: str = ''):
                if isinstance(obj, dict):
                    for key, value in obj.items():
                        new_key = f"{parent_key}{separator}{key}" if parent_key else key
                        _flatten(value, new_key)
                elif isinstance(obj, list):
                    for i, value in enumerate(obj):
                        new_key = f"{parent_key}{separator}{i}" if parent_key else str(i)
                        _flatten(value, new_key)
                else:
                    result[parent_key] = obj
            
            _flatten(data)
            
            self.logger.debug(f"📋 JSON achatado: {len(result)} chaves")
            return result
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao achatar JSON: {e}")
            raise
    
    def unflatten_json(self, flat_data: Dict[str, Any], separator: str = '.') -> Dict[str, Any]:
        """
        Desachatar JSON para estrutura aninhada
        
        Args:
            flat_data: JSON achatado
            separator: Separador usado
        
        Returns:
            JSON com estrutura aninhada
        """
        
        try:
            result = {}
            
            for key, value in flat_data.items():
                keys = key.split(separator)
                current = result
                
                # Navegar pela estrutura, criando se necessário
                for i, k in enumerate(keys[:-1]):
                    if k not in current:
                        # Verificar se próximo nível é array
                        next_key = keys[i + 1]
                        current[k] = [] if next_key.isdigit() else {}
                    
                    current = current[k]
                
                # Definir valor final
                final_key = keys[-1]
                if final_key.isdigit():
                    # É um índice de array
                    index = int(final_key)
                    if not isinstance(current, list):
                        current = []
                    
                    # Estender array se necessário
                    while len(current) <= index:
                        current.append(None)
                    
                    current[index] = value
                else:
                    current[final_key] = value
            
            self.logger.debug(f"🔄 JSON desachatado")
            return result
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao desachatar JSON: {e}")
            raise
    
    def filter_json_keys(self, data: Dict[str, Any], 
                        include_keys: Optional[List[str]] = None,
                        exclude_keys: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Filtrar chaves do JSON
        
        Args:
            data: Dados JSON
            include_keys: Chaves a incluir (se None, inclui todas)
            exclude_keys: Chaves a excluir
        
        Returns:
            JSON filtrado
        """
        
        try:
            result = {}
            
            for key, value in data.items():
                # Verificar exclusões
                if exclude_keys and key in exclude_keys:
                    continue
                
                # Verificar inclusões
                if include_keys and key not in include_keys:
                    continue
                
                result[key] = value
            
            self.logger.debug(f"🔍 JSON filtrado: {len(result)}/{len(data)} chaves")
            return result
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao filtrar JSON: {e}")
            raise
    
    def get_json_size(self, data: Any) -> Dict[str, Any]:
        """
        Obter informações de tamanho do JSON
        
        Args:
            data: Dados JSON
        
        Returns:
            Informações de tamanho
        """
        
        try:
            json_str = self.to_json_string(data)
            
            size_info = {
                'size_bytes': len(json_str.encode('utf-8')),
                'size_chars': len(json_str),
                'compressed_size': None,
                'compression_ratio': None
            }
            
            # Tentar compressão gzip se disponível
            try:
                import gzip
                compressed = gzip.compress(json_str.encode('utf-8'))
                size_info['compressed_size'] = len(compressed)
                size_info['compression_ratio'] = len(compressed) / size_info['size_bytes']
            except ImportError:
                pass
            
            self.logger.debug(f"📊 Tamanho JSON: {size_info['size_bytes']} bytes")
            return size_info
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular tamanho: {e}")
            raise
    
    def prettify_json(self, data: Any, max_width: int = 80) -> str:
        """
        Formatar JSON de forma legível
        
        Args:
            data: Dados JSON
            max_width: Largura máxima da linha
        
        Returns:
            JSON formatado
        """
        
        try:
            # Formatação padrão com indentação
            formatted = self.to_json_string(data, indent=2, sort_keys=True)
            
            self.logger.debug("✨ JSON formatado")
            return formatted
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao formatar JSON: {e}")
            raise
    
    def compare_json_objects(self, obj1: Dict[str, Any], obj2: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comparar dois objetos JSON
        
        Args:
            obj1: Primeiro objeto
            obj2: Segundo objeto
        
        Returns:
            Relatório de diferenças
        """
        
        try:
            differences = {
                'are_equal': obj1 == obj2,
                'added_keys': [],
                'removed_keys': [],
                'modified_keys': [],
                'type_changes': []
            }
            
            all_keys = set(obj1.keys()) | set(obj2.keys())
            
            for key in all_keys:
                if key not in obj1:
                    differences['added_keys'].append(key)
                elif key not in obj2:
                    differences['removed_keys'].append(key)
                elif obj1[key] != obj2[key]:
                    differences['modified_keys'].append(key)
                    
                    if type(obj1[key]) != type(obj2[key]):
                        differences['type_changes'].append({
                            'key': key,
                            'old_type': type(obj1[key]).__name__,
                            'new_type': type(obj2[key]).__name__
                        })
            
            self.logger.debug(f"🔍 Comparação concluída: {differences['are_equal']}")
            return differences
        
        except Exception as e:
            self.logger.error(f"❌ Erro na comparação: {e}")
            raise

class JSONEncoder(json.JSONEncoder):
    """Encoder JSON customizado para tipos especiais"""
    
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, date):
            return obj.isoformat()
        elif isinstance(obj, decimal.Decimal):
            return float(obj)
        elif hasattr(obj, '__dict__'):
            # Objetos com atributos
            return obj.__dict__
        elif hasattr(obj, 'to_dict'):
            # Objetos com método to_dict
            return obj.to_dict()
        
        return super().default(obj)

# ==================== GLOBAL INSTANCE ====================

# Instância global para uso conveniente
json_utils = JSONUtils()

# ==================== CONVENIENCE FUNCTIONS ====================

def load_json(file_path: Union[str, Path], default_value: Any = None) -> Any:
    """Função conveniente para carregar JSON"""
    return json_utils.load_json_file(file_path, default_value=default_value)

def save_json(data: Any, file_path: Union[str, Path], **kwargs) -> bool:
    """Função conveniente para salvar JSON"""
    return json_utils.save_json_file(data, file_path, **kwargs)

def to_json(data: Any, **kwargs) -> str:
    """Função conveniente para converter para string JSON"""
    return json_utils.to_json_string(data, **kwargs)

def from_json(json_str: str) -> Any:
    """Função conveniente para fazer parse de JSON"""
    return json_utils.from_json_string(json_str)

def merge_json(obj1: Dict[str, Any], obj2: Dict[str, Any], deep: bool = True) -> Dict[str, Any]:
    """Função conveniente para merge de JSON"""
    return json_utils.merge_json_objects(obj1, obj2, deep)

def flatten_json(data: Dict[str, Any], separator: str = '.') -> Dict[str, Any]:
    """Função conveniente para achatar JSON"""
    return json_utils.flatten_json(data, separator)

def prettify_json(data: Any) -> str:
    """Função conveniente para formatar JSON"""
    return json_utils.prettify_json(data)