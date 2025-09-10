"""
Assets Manager - Sistema completo de gerenciamento de assets (CORRIGIDO)

Arquivo: src/assets/assets_manager.py
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass, asdict
import shutil
import hashlib
import threading

# Import corrigido - agora aponta para o modelo correto
from src.core.models import Asset

@dataclass
class AssetReference:
    """Referência a um asset em uso"""
    workflow_id: str
    activity_id: str
    parameter_name: str
    usage_type: str  # 'input', 'output', 'config'

class AssetManager:
    """Gerenciador principal de assets - Thread-safe"""

    def __init__(self, assets_dir: str = "data/assets"):
        self.assets_dir = Path(assets_dir)
        self.logger = logging.getLogger("asset_manager")
        
        # Thread safety
        self._lock = threading.RLock()
        
        # Criar diretórios
        self.assets_dir.mkdir(parents=True, exist_ok=True)
        (self.assets_dir / "files").mkdir(exist_ok=True)
        (self.assets_dir / "configs").mkdir(exist_ok=True)
        (self.assets_dir / "credentials").mkdir(exist_ok=True)

        # Arquivo de metadados
        self.metadata_file = self.assets_dir / "assets_metadata.json"

        # Cache de assets - protegido por lock
        self.assets_cache: Dict[str, Asset] = {}
        self.references: Dict[str, List[AssetReference]] = {}

        # Carregar assets existentes
        self.load_assets()

    def create_asset(self, name: str, asset_type: str, value: Any = None,
                    description: str = "", file_path: Optional[str] = None,
                    is_global: bool = False, encrypted: bool = False) -> Asset:
        """Criar novo asset (thread-safe)"""
        with self._lock:
            if name in self.assets_cache:
                raise ValueError(f"Asset '{name}' já existe")

            # Processar valor baseado no tipo
            stored_value = ""
            
            if asset_type == "file" and file_path:
                # Copiar arquivo para diretório de assets
                stored_value = self._store_file(file_path, name)
            elif asset_type == "credential":
                # Credencial será criptografada automaticamente
                stored_value = json.dumps(value) if isinstance(value, dict) else str(value) if value else ""
                encrypted = True
            else:
                # Outros tipos (text, number, json, etc.)
                stored_value = json.dumps(value) if isinstance(value, (dict, list)) else str(value) if value else ""

            # Criar asset
            asset = Asset(
                name=name,
                type=asset_type,
                value=stored_value,
                description=description,
                is_encrypted=encrypted,
                is_global=is_global,
                file_hash=self._calculate_hash(stored_value) if stored_value else "",
                size_bytes=len(str(stored_value)) if stored_value else 0
            )

            # Armazenar
            self.assets_cache[name] = asset
            self.references[name] = []

            # Salvar metadados
            self.save_metadata()
            self.logger.info(f"Asset criado: {name} ({asset_type})")
            return asset

    def get_asset(self, name: str) -> Optional[Asset]:
        """Obter asset por nome (thread-safe)"""
        with self._lock:
            return self.assets_cache.get(name)

    def get_asset_value(self, name: str, decrypt: bool = True) -> Any:
        """Obter valor do asset (com descriptografia se necessário)"""
        with self._lock:
            asset = self.get_asset(name)
            if not asset:
                return None

            value = asset.value

            # Descriptografar se necessário
            if asset.is_encrypted and decrypt:
                try:
                    # Integração com sistema de credenciais (com fallback)
                    try:
                        from src.security.credential_vault import get_credential_vault
                        vault = get_credential_vault()
                        value = vault.encryption.decrypt_with_dpapi(value)
                    except (ImportError, AttributeError):
                        self.logger.warning("Sistema de criptografia não disponível, retornando valor criptografado")
                except Exception as e:
                    self.logger.warning(f"Erro na descriptografia: {e}")

            # Converter de JSON se necessário
            if asset.type in ["json", "list", "dict"]:
                try:
                    return json.loads(value)
                except json.JSONDecodeError:
                    return value

            return value

    def update_asset(self, name: str, value: Any = None, description: Optional[str] = None,
                    file_path: Optional[str] = None) -> bool:
        """Atualizar asset existente (thread-safe)"""
        with self._lock:
            if name not in self.assets_cache:
                return False

            asset = self.assets_cache[name]

            # Atualizar valor
            if value is not None:
                if asset.type == "file" and file_path:
                    asset.value = self._store_file(file_path, name)
                else:
                    asset.value = json.dumps(value) if isinstance(value, (dict, list)) else str(value)

                # Atualizar hash e tamanho
                asset.file_hash = self._calculate_hash(asset.value)
                asset.size_bytes = len(str(asset.value))

            # Atualizar descrição
            if description is not None:
                asset.description = description

            asset.updated_at = datetime.now()

            # Salvar metadados
            self.save_metadata()
            self.logger.info(f"Asset atualizado: {name}")
            return True

    def delete_asset(self, name: str, force: bool = False) -> bool:
        """Deletar asset (thread-safe)"""
        with self._lock:
            if name not in self.assets_cache:
                return False

            # Verificar se há referências
            if not force and name in self.references and self.references[name]:
                raise ValueError(f"Asset '{name}' está em uso por {len(self.references[name])} workflow(s)")

            asset = self.assets_cache[name]

            # Remover arquivo físico se for asset de arquivo
            if asset.type == "file" and asset.value:
                try:
                    file_path = self.assets_dir / "files" / asset.value
                    if file_path.exists():
                        file_path.unlink()
                except Exception as e:
                    self.logger.warning(f"Erro ao remover arquivo: {e}")

            # Remover do cache
            del self.assets_cache[name]
            if name in self.references:
                del self.references[name]

            # Salvar metadados
            self.save_metadata()
            self.logger.info(f"Asset deletado: {name}")
            return True

    def list_assets(self, asset_type: Optional[str] = None) -> List[Asset]:
        """Listar assets (filtrado por tipo se especificado)"""
        with self._lock:
            assets = list(self.assets_cache.values())
            if asset_type:
                assets = [a for a in assets if a.type == asset_type]
            return sorted(assets, key=lambda x: x.name)

    def add_reference(self, asset_name: str, workflow_id: str, activity_id: str,
                     parameter_name: str, usage_type: str = "input"):
        """Adicionar referência de uso do asset (thread-safe)"""
        with self._lock:
            if asset_name not in self.references:
                self.references[asset_name] = []

            ref = AssetReference(
                workflow_id=workflow_id,
                activity_id=activity_id,
                parameter_name=parameter_name,
                usage_type=usage_type
            )

            # Evitar duplicatas
            existing = [r for r in self.references[asset_name]
                       if (r.workflow_id == workflow_id and
                           r.activity_id == activity_id and
                           r.parameter_name == parameter_name)]

            if not existing:
                self.references[asset_name].append(ref)
                self.save_metadata()

    def _store_file(self, source_path: str, asset_name: str) -> str:
        """Armazenar arquivo no diretório de assets"""
        source_path = Path(source_path)
        
        # Gerar nome único para o arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{asset_name}_{timestamp}{source_path.suffix}"

        # Copiar arquivo
        target_path = self.assets_dir / "files" / filename
        shutil.copy2(source_path, target_path)

        return filename

    def _calculate_hash(self, content: str) -> str:
        """Calcular hash MD5 do conteúdo"""
        return hashlib.md5(content.encode('utf-8')).hexdigest()

    def save_metadata(self):
        """Salvar metadados dos assets"""
        try:
            metadata = {
                'version': '1.0',
                'updated_at': datetime.now().isoformat(),
                'assets': {},
                'references': {}
            }

            # Serializar assets
            for name, asset in self.assets_cache.items():
                asset_dict = asset.to_dict()
                metadata['assets'][name] = asset_dict

            # Serializar referências
            for asset_name, refs in self.references.items():
                metadata['references'][asset_name] = [
                    {
                        'workflow_id': ref.workflow_id,
                        'activity_id': ref.activity_id,
                        'parameter_name': ref.parameter_name,
                        'usage_type': ref.usage_type
                    }
                    for ref in refs
                ]

            # Salvar arquivo
            with open(self.metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)

        except Exception as e:
            self.logger.error(f"Erro ao salvar metadados: {e}")

    def load_assets(self):
        """Carregar assets dos metadados"""
        try:
            if not self.metadata_file.exists():
                return

            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                metadata = json.load(f)

            # Carregar assets
            for name, asset_data in metadata.get('assets', {}).items():
                asset = Asset.from_dict(asset_data)
                self.assets_cache[name] = asset

            # Carregar referências
            for asset_name, refs_data in metadata.get('references', {}).items():
                refs = []
                for ref_data in refs_data:
                    ref = AssetReference(
                        workflow_id=ref_data['workflow_id'],
                        activity_id=ref_data['activity_id'],
                        parameter_name=ref_data['parameter_name'],
                        usage_type=ref_data['usage_type']
                    )
                    refs.append(ref)
                self.references[asset_name] = refs

            self.logger.info(f"Assets carregados: {len(self.assets_cache)} assets")

        except Exception as e:
            self.logger.error(f"Erro ao carregar assets: {e}")


# Instância global do gerenciador (thread-safe)
_assets_manager = None
_manager_lock = threading.Lock()

def get_assets_manager() -> AssetManager:
    """Obter instância singleton do gerenciador de assets (thread-safe)"""
    global _assets_manager
    
    if _assets_manager is None:
        with _manager_lock:
            if _assets_manager is None:  # Double-check locking
                _assets_manager = AssetManager()
    
    return _assets_manager