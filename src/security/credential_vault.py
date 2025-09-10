"""
Credential Vault - Cofre de credenciais com DPAPI (Windows)
Arquivo: src/security/credential_vault.py
"""

import os
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict

try:
    import win32crypt
    DPAPI_AVAILABLE = True
except ImportError:
    DPAPI_AVAILABLE = False
    print("⚠️ pywin32 não instalado. Execute: pip install pywin32")

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64

@dataclass
class Credential:
    """Modelo de credencial"""
    name: str
    username: str = ""
    password: str = ""
    url: str = ""
    description: str = ""
    tags: List[str] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Converter para dicionário"""
        return {
            'name': self.name,
            'username': self.username,
            'password': self.password,  # Será encriptado
            'url': self.url,
            'description': self.description,
            'tags': self.tags,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Credential':
        """Criar de dicionário"""
        return cls(
            name=data['name'],
            username=data.get('username', ''),
            password=data.get('password', ''),  # Será descriptografado
            url=data.get('url', ''),
            description=data.get('description', ''),
            tags=data.get('tags', []),
            created_at=datetime.fromisoformat(data['created_at']),
            updated_at=datetime.fromisoformat(data['updated_at'])
        )

class CredentialEncryption:
    """Gerenciamento de criptografia de credenciais"""
    
    def __init__(self):
        self.logger = logging.getLogger("credential_encryption")
        
    def encrypt_with_dpapi(self, plaintext: str) -> str:
        """Criptografar usando DPAPI (Windows)"""
        if not DPAPI_AVAILABLE:
            raise RuntimeError("DPAPI não disponível. Instale pywin32")
        
        try:
            # Converter para bytes
            plaintext_bytes = plaintext.encode('utf-8')
            
            # Criptografar com DPAPI
            encrypted_bytes = win32crypt.CryptProtectData(
                plaintext_bytes,
                "RPA Studio Credential",  # Descrição
                None,  # Entropy opcional
                None,  # Reserved
                None,  # Prompt struct
                0      # Flags
            )
            
            # Converter para base64 para armazenamento
            return base64.b64encode(encrypted_bytes).decode('utf-8')
        
        except Exception as e:
            self.logger.error(f"Erro na criptografia DPAPI: {e}")
            raise
    
    def decrypt_with_dpapi(self, encrypted_data: str) -> str:
        """Descriptografar usando DPAPI (Windows)"""
        if not DPAPI_AVAILABLE:
            raise RuntimeError("DPAPI não disponível. Instale pywin32")
        
        try:
            # Converter de base64
            encrypted_bytes = base64.b64decode(encrypted_data.encode('utf-8'))
            
            # Descriptografar com DPAPI
            plaintext_bytes, description = win32crypt.CryptUnprotectData(
                encrypted_bytes,
                None,  # Entropy
                0      # Flags
            )
            
            return plaintext_bytes.decode('utf-8')
        
        except Exception as e:
            self.logger.error(f"Erro na descriptografia DPAPI: {e}")
            raise
    
    def encrypt_with_key(self, plaintext: str, password: str) -> str:
        """Criptografar usando chave derivada de senha (fallback)"""
        try:
            # Gerar salt
            salt = os.urandom(16)
            
            # Derivar chave da senha
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            
            # Criptografar
            fernet = Fernet(key)
            encrypted = fernet.encrypt(plaintext.encode())
            
            # Combinar salt + dados criptografados
            result = salt + encrypted
            return base64.b64encode(result).decode('utf-8')
        
        except Exception as e:
            self.logger.error(f"Erro na criptografia com chave: {e}")
            raise
    
    def decrypt_with_key(self, encrypted_data: str, password: str) -> str:
        """Descriptografar usando chave derivada de senha (fallback)"""
        try:
            # Decodificar dados
            data = base64.b64decode(encrypted_data.encode('utf-8'))
            
            # Separar salt e dados criptografados
            salt = data[:16]
            encrypted = data[16:]
            
            # Derivar chave da senha
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            
            # Descriptografar
            fernet = Fernet(key)
            plaintext = fernet.decrypt(encrypted)
            
            return plaintext.decode('utf-8')
        
        except Exception as e:
            self.logger.error(f"Erro na descriptografia com chave: {e}")
            raise

class CredentialVault:
    """Cofre principal de credenciais"""
    
    def __init__(self, vault_path: str = "data/config/credentials_vault.json"):
        self.vault_path = Path(vault_path)
        self.logger = logging.getLogger("credential_vault")
        self.encryption = CredentialEncryption()
        self.credentials: Dict[str, Credential] = {}
        self.master_password = None
        
        # Criar diretório se não existir
        self.vault_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Carregar credenciais
        self.load_vault()
    
    def set_master_password(self, password: str) -> None:
        """Definir senha mestre do cofre"""
        self.master_password = password
        self.logger.info("Senha mestre definida")
    
    def encrypt_password(self, password: str) -> str:
        """Criptografar senha"""
        if DPAPI_AVAILABLE and os.name == 'nt':  # Windows
            return self.encryption.encrypt_with_dpapi(password)
        elif self.master_password:
            return self.encryption.encrypt_with_key(password, self.master_password)
        else:
            self.logger.warning("Usando armazenamento não criptografado")
            return password  # Fallback não seguro
    
    def decrypt_password(self, encrypted_password: str) -> str:
        """Descriptografar senha"""
        if not encrypted_password:
            return ""
        
        try:
            if DPAPI_AVAILABLE and os.name == 'nt':  # Windows
                return self.encryption.decrypt_with_dpapi(encrypted_password)
            elif self.master_password:
                return self.encryption.decrypt_with_key(encrypted_password, self.master_password)
            else:
                return encrypted_password  # Fallback não seguro
        
        except Exception as e:
            self.logger.error(f"Erro ao descriptografar senha: {e}")
            return ""
    
    def add_credential(self, name: str, username: str = "", password: str = "", 
                      url: str = "", description: str = "", tags: List[str] = None) -> Credential:
        """Adicionar nova credencial"""
        
        if name in self.credentials:
            raise ValueError(f"Credencial '{name}' já existe")
        
        # Criptografar senha
        encrypted_password = self.encrypt_password(password) if password else ""
        
        # Criar credencial
        credential = Credential(
            name=name,
            username=username,
            password=encrypted_password,
            url=url,
            description=description,
            tags=tags or []
        )
        
        # Armazenar
        self.credentials[name] = credential
        
        # Salvar
        self.save_vault()
        
        self.logger.info(f"Credencial adicionada: {name}")
        return credential
    
    def get_credential(self, name: str) -> Optional[Credential]:
        """Obter credencial (com senha descriptografada)"""
        if name not in self.credentials:
            return None
        
        credential = self.credentials[name]
        
        # Crear cópia com senha descriptografada
        decrypted_credential = Credential(
            name=credential.name,
            username=credential.username,
            password=self.decrypt_password(credential.password),
            url=credential.url,
            description=credential.description,
            tags=credential.tags.copy(),
            created_at=credential.created_at,
            updated_at=credential.updated_at
        )
        
        return decrypted_credential
    
    def update_credential(self, name: str, username: str = None, password: str = None,
                         url: str = None, description: str = None, tags: List[str] = None) -> bool:
        """Atualizar credencial existente"""
        
        if name not in self.credentials:
            return False
        
        credential = self.credentials[name]
        
        # Atualizar campos fornecidos
        if username is not None:
            credential.username = username
        if password is not None:
            credential.password = self.encrypt_password(password)
        if url is not None:
            credential.url = url
        if description is not None:
            credential.description = description
        if tags is not None:
            credential.tags = tags
        
        credential.updated_at = datetime.now()
        
        # Salvar
        self.save_vault()
        
        self.logger.info(f"Credencial atualizada: {name}")
        return True
    
    def delete_credential(self, name: str) -> bool:
        """Deletar credencial"""
        if name not in self.credentials:
            return False
        
        del self.credentials[name]
        self.save_vault()
        
        self.logger.info(f"Credencial deletada: {name}")
        return True
    
    def list_credentials(self) -> List[str]:
        """Listar nomes das credenciais"""
        return list(self.credentials.keys())
    
    def search_credentials(self, query: str) -> List[Credential]:
        """Buscar credenciais por nome, descrição ou tags"""
        query = query.lower()
        results = []
        
        for credential in self.credentials.values():
            if (query in credential.name.lower() or
                query in credential.description.lower() or
                query in credential.username.lower() or
                any(query in tag.lower() for tag in credential.tags)):
                
                # Retornar com senha descriptografada
                results.append(self.get_credential(credential.name))
        
        return results
    
    def get_credentials_by_tag(self, tag: str) -> List[Credential]:
        """Obter credenciais por tag"""
        results = []
        
        for credential in self.credentials.values():
            if tag in credential.tags:
                results.append(self.get_credential(credential.name))
        
        return results
    
    def save_vault(self) -> None:
        """Salvar cofre em arquivo"""
        try:
            vault_data = {
                'version': '1.0',
                'created_at': datetime.now().isoformat(),
                'credentials': {}
            }
            
            # Converter credenciais para dict (senhas já criptografadas)
            for name, credential in self.credentials.items():
                vault_data['credentials'][name] = credential.to_dict()
            
            # Salvar arquivo
            with open(self.vault_path, 'w', encoding='utf-8') as f:
                json.dump(vault_data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug("Cofre salvo com sucesso")
        
        except Exception as e:
            self.logger.error(f"Erro ao salvar cofre: {e}")
            raise
    
    def load_vault(self) -> None:
        """Carregar cofre de arquivo"""
        try:
            if not self.vault_path.exists():
                self.logger.info("Cofre não existe, será criado")
                return
            
            with open(self.vault_path, 'r', encoding='utf-8') as f:
                vault_data = json.load(f)
            
            # Carregar credenciais
            for name, cred_data in vault_data.get('credentials', {}).items():
                credential = Credential.from_dict(cred_data)
                self.credentials[name] = credential
            
            self.logger.info(f"Cofre carregado: {len(self.credentials)} credenciais")
        
        except Exception as e:
            self.logger.error(f"Erro ao carregar cofre: {e}")
            # Continuar com cofre vazio
    
    def export_vault(self, export_path: str, include_passwords: bool = False) -> None:
        """Exportar cofre para arquivo"""
        export_data = {
            'version': '1.0',
            'exported_at': datetime.now().isoformat(),
            'include_passwords': include_passwords,
            'credentials': []
        }
        
        for credential in self.credentials.values():
            cred_dict = credential.to_dict()
            
            # Remover senha se não deve incluir
            if not include_passwords:
                cred_dict['password'] = '[REDACTED]'
            else:
                # Descriptografar para exportação
                cred_dict['password'] = self.decrypt_password(credential.password)
            
            export_data['credentials'].append(cred_dict)
        
        with open(export_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Cofre exportado: {export_path}")
    
    def import_vault(self, import_path: str, merge: bool = True) -> int:
        """Importar credenciais de arquivo"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            imported_count = 0
            
            for cred_data in import_data.get('credentials', []):
                name = cred_data['name']
                
                # Verificar se já existe
                if name in self.credentials and not merge:
                    continue
                
                # Adicionar/atualizar credencial
                self.add_credential(
                    name=name,
                    username=cred_data.get('username', ''),
                    password=cred_data.get('password', ''),
                    url=cred_data.get('url', ''),
                    description=cred_data.get('description', ''),
                    tags=cred_data.get('tags', [])
                )
                
                imported_count += 1
            
            self.logger.info(f"Importadas {imported_count} credenciais")
            return imported_count
        
        except Exception as e:
            self.logger.error(f"Erro ao importar cofre: {e}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """Obter estatísticas do cofre"""
        if not self.credentials:
            return {
                'total_credentials': 0,
                'tags': [],
                'oldest_credential': None,
                'newest_credential': None
            }
        
        # Contar tags
        all_tags = []
        for cred in self.credentials.values():
            all_tags.extend(cred.tags)
        
        tag_counts = {}
        for tag in all_tags:
            tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Datas
        dates = [cred.created_at for cred in self.credentials.values()]
        
        return {
            'total_credentials': len(self.credentials),
            'tags': tag_counts,
            'oldest_credential': min(dates).isoformat() if dates else None,
            'newest_credential': max(dates).isoformat() if dates else None,
            'encryption_available': DPAPI_AVAILABLE and os.name == 'nt'
        }

# Instância global do cofre
_vault_instance = None

def get_credential_vault() -> CredentialVault:
    """Obter instância singleton do cofre"""
    global _vault_instance
    if _vault_instance is None:
        _vault_instance = CredentialVault()
    return _vault_instance

def get_credential(name: str) -> Optional[Credential]:
    """Função de conveniência para obter credencial"""
    vault = get_credential_vault()
    return vault.get_credential(name)

def add_credential(name: str, username: str = "", password: str = "", 
                  url: str = "", description: str = "", tags: List[str] = None) -> Credential:
    """Função de conveniência para adicionar credencial"""
    vault = get_credential_vault()
    return vault.add_credential(name, username, password, url, description, tags)