"""
Package Manager - Sistema completo de packages com versionamento
Arquivo: src/packages/package_manager.py
"""

import json
import logging
import shutil
import zipfile
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass, field, asdict
import tempfile
import requests

from src.core.models import Workflow, Asset, Package

# ==================== PACKAGE MODELS ====================

@dataclass
class PackageDependency:
    """Dependência de um package"""
    name: str
    version: str
    source: str = "local"  # local, marketplace, git, url
    required: bool = True
    
    def __str__(self) -> str:
        return f"{self.name}@{self.version}"

@dataclass 
class PackageMetadata:
    """Metadados completos do package"""
    name: str
    version: str
    description: str = ""
    author: str = ""
    license: str = ""
    keywords: List[str] = field(default_factory=list)
    dependencies: List[PackageDependency] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    # Metadados técnicos
    workflow_count: int = 0
    asset_count: int = 0
    activity_count: int = 0
    
    # Validação e integridade
    checksum: str = ""
    signature: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Converter para dicionário"""
        result = asdict(self)
        result['created_at'] = self.created_at.isoformat()
        result['updated_at'] = self.updated_at.isoformat()
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PackageMetadata':
        """Criar de dicionário"""
        # Converter dependências
        deps = []
        for dep_data in data.get('dependencies', []):
            if isinstance(dep_data, dict):
                deps.append(PackageDependency(**dep_data))
            else:
                deps.append(dep_data)
        
        return cls(
            name=data['name'],
            version=data['version'],
            description=data.get('description', ''),
            author=data.get('author', ''),
            license=data.get('license', ''),
            keywords=data.get('keywords', []),
            dependencies=deps,
            created_at=datetime.fromisoformat(data['created_at']),
            updated_at=datetime.fromisoformat(data['updated_at']),
            workflow_count=data.get('workflow_count', 0),
            asset_count=data.get('asset_count', 0),
            activity_count=data.get('activity_count', 0),
            checksum=data.get('checksum', ''),
            signature=data.get('signature', '')
        )

# ==================== PACKAGE MANAGER ====================

class PackageManager:
    """Gerenciador de packages do RPA Studio"""
    
    def __init__(self, packages_dir: str = "data/packages"):
        self.packages_dir = Path(packages_dir)
        self.installed_dir = self.packages_dir / "installed"
        self.cache_dir = self.packages_dir / "cache"
        self.temp_dir = self.packages_dir / "temp"
        
        # Criar diretórios
        for directory in [self.packages_dir, self.installed_dir, self.cache_dir, self.temp_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        # Configurar logging
        self.logger = logging.getLogger("package_manager")
        self.logger.info("📦 Package Manager inicializado")
        
        # Metadados
        self.installed_packages: Dict[str, PackageMetadata] = {}
        self.load_installed_packages()
    
    def load_installed_packages(self):
        """Carregar packages instalados"""
        self.logger.info("📋 Carregando packages instalados...")
        
        try:
            metadata_file = self.packages_dir / "installed_packages.json"
            
            if metadata_file.exists():
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                for pkg_name, pkg_data in data.items():
                    try:
                        metadata = PackageMetadata.from_dict(pkg_data)
                        self.installed_packages[pkg_name] = metadata
                        self.logger.debug(f"✅ Package carregado: {pkg_name} v{metadata.version}")
                    except Exception as e:
                        self.logger.warning(f"⚠️ Erro ao carregar package {pkg_name}: {e}")
                
                self.logger.info(f"📦 {len(self.installed_packages)} packages carregados")
            else:
                self.logger.info("📦 Nenhum package instalado encontrado")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar packages instalados: {e}")
    
    def save_installed_packages(self):
        """Salvar lista de packages instalados"""
        try:
            metadata_file = self.packages_dir / "installed_packages.json"
            
            data = {}
            for pkg_name, metadata in self.installed_packages.items():
                data[pkg_name] = metadata.to_dict()
            
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.debug("💾 Lista de packages salvos")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao salvar packages instalados: {e}")
    
    def create_package(self, workflow: Workflow, metadata: PackageMetadata, 
                      assets: List[Asset] = None, output_path: str = None) -> str:
        """Criar package a partir de workflow e assets"""
        
        self.logger.info(f"📦 Criando package '{metadata.name}' v{metadata.version}")
        
        try:
            # === Preparar diretório temporário ===
            temp_pkg_dir = self.temp_dir / f"build_{metadata.name}_{int(datetime.now().timestamp())}"
            temp_pkg_dir.mkdir(exist_ok=True)
            
            self.logger.debug(f"📁 Diretório temporário: {temp_pkg_dir}")
            
            # === Salvar workflow ===
            workflow_file = temp_pkg_dir / "workflow.json"
            with open(workflow_file, 'w', encoding='utf-8') as f:
                f.write(workflow.to_json())
            
            self.logger.debug(f"💾 Workflow salvo: {workflow_file}")
            
            # === Salvar assets ===
            assets = assets or []
            assets_dir = temp_pkg_dir / "assets"
            
            if assets:
                assets_dir.mkdir(exist_ok=True)
                
                assets_manifest = []
                for i, asset in enumerate(assets):
                    asset_file = assets_dir / f"asset_{i}_{asset.name}.json"
                    
                    with open(asset_file, 'w', encoding='utf-8') as f:
                        json.dump(asset.to_dict(), f, indent=2, ensure_ascii=False)
                    
                    assets_manifest.append(asset.to_dict())
                    self.logger.debug(f"💾 Asset salvo: {asset.name}")
                
                # Salvar manifest de assets
                with open(assets_dir / "manifest.json", 'w', encoding='utf-8') as f:
                    json.dump(assets_manifest, f, indent=2, ensure_ascii=False)
            
            # === Atualizar metadados ===
            metadata.workflow_count = 1
            metadata.asset_count = len(assets)
            metadata.activity_count = len(workflow.activities)
            metadata.updated_at = datetime.now()
            
            # === Calcular checksum ===
            metadata.checksum = self._calculate_package_checksum(temp_pkg_dir)
            
            # === Salvar metadados ===
            metadata_file = temp_pkg_dir / "package.json"
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(metadata.to_dict(), f, indent=2, ensure_ascii=False)
            
            self.logger.debug(f"💾 Metadados salvos: {metadata_file}")
            
            # === Criar arquivo ZIP ===
            if not output_path:
                output_path = self.packages_dir / f"{metadata.name}-{metadata.version}.rpapkg"
            
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in temp_pkg_dir.rglob('*'):
                    if file_path.is_file():
                        arcname = file_path.relative_to(temp_pkg_dir)
                        zipf.write(file_path, arcname)
                        self.logger.debug(f"📦 Adicionado ao ZIP: {arcname}")
            
            # === Limpar temporários ===
            shutil.rmtree(temp_pkg_dir)
            
            self.logger.info(f"✅ Package criado: {output_path}")
            self.logger.info(f"📊 Estatísticas: {metadata.activity_count} atividades, {metadata.asset_count} assets")
            
            return str(output_path)
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao criar package: {e}")
            # Limpar temporários em caso de erro
            if 'temp_pkg_dir' in locals() and temp_pkg_dir.exists():
                shutil.rmtree(temp_pkg_dir)
            raise
    
    def install_package(self, package_path: str, force: bool = False) -> PackageMetadata:
        """Instalar package a partir de arquivo"""
        
        package_path = Path(package_path)
        self.logger.info(f"📦 Instalando package: {package_path.name}")
        
        if not package_path.exists():
            raise FileNotFoundError(f"Package não encontrado: {package_path}")
        
        try:
            # === Extrair para diretório temporário ===
            temp_extract_dir = self.temp_dir / f"extract_{int(datetime.now().timestamp())}"
            temp_extract_dir.mkdir(exist_ok=True)
            
            with zipfile.ZipFile(package_path, 'r') as zipf:
                zipf.extractall(temp_extract_dir)
            
            self.logger.debug(f"📂 Package extraído para: {temp_extract_dir}")
            
            # === Carregar metadados ===
            metadata_file = temp_extract_dir / "package.json"
            if not metadata_file.exists():
                raise ValueError("Package inválido: package.json não encontrado")
            
            with open(metadata_file, 'r', encoding='utf-8') as f:
                metadata_data = json.load(f)
            
            metadata = PackageMetadata.from_dict(metadata_data)
            
            self.logger.info(f"📋 Package: {metadata.name} v{metadata.version}")
            self.logger.info(f"👤 Autor: {metadata.author}")
            self.logger.info(f"📝 Descrição: {metadata.description}")
            
            # === Verificar se já existe ===
            if metadata.name in self.installed_packages and not force:
                existing = self.installed_packages[metadata.name]
                raise ValueError(f"Package já instalado: {metadata.name} v{existing.version}. Use force=True para substituir.")
            
            # === Validar checksum ===
            if metadata.checksum:
                calculated_checksum = self._calculate_package_checksum(temp_extract_dir, exclude_metadata=True)
                if calculated_checksum != metadata.checksum:
                    self.logger.warning(f"⚠️ Checksum não confere: esperado {metadata.checksum}, calculado {calculated_checksum}")
            
            # === Verificar dependências ===
            missing_deps = self._check_dependencies(metadata)
            if missing_deps:
                self.logger.warning(f"⚠️ Dependências não encontradas: {', '.join(missing_deps)}")
            
            # === Instalar arquivos ===
            package_install_dir = self.installed_dir / metadata.name
            
            if package_install_dir.exists():
                self.logger.debug(f"🗑️ Removendo instalação anterior: {package_install_dir}")
                shutil.rmtree(package_install_dir)
            
            shutil.move(str(temp_extract_dir), str(package_install_dir))
            
            self.logger.debug(f"📁 Package instalado em: {package_install_dir}")
            
            # === Registrar instalação ===
            self.installed_packages[metadata.name] = metadata
            self.save_installed_packages()
            
            self.logger.info(f"✅ Package instalado com sucesso: {metadata.name} v{metadata.version}")
            
            return metadata
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao instalar package: {e}")
            # Limpar temporários em caso de erro
            if 'temp_extract_dir' in locals() and temp_extract_dir.exists():
                shutil.rmtree(temp_extract_dir)
            raise
    
    def uninstall_package(self, package_name: str) -> bool:
        """Desinstalar package"""
        
        self.logger.info(f"🗑️ Desinstalando package: {package_name}")
        
        if package_name not in self.installed_packages:
            self.logger.warning(f"⚠️ Package não está instalado: {package_name}")
            return False
        
        try:
            # === Verificar dependências ===
            dependents = self._find_dependent_packages(package_name)
            if dependents:
                self.logger.warning(f"⚠️ Packages dependentes encontrados: {', '.join(dependents)}")
                raise ValueError(f"Não é possível desinstalar {package_name}: packages dependentes: {', '.join(dependents)}")
            
            # === Remover arquivos ===
            package_dir = self.installed_dir / package_name
            if package_dir.exists():
                shutil.rmtree(package_dir)
                self.logger.debug(f"📁 Diretório removido: {package_dir}")
            
            # === Remover do registro ===
            del self.installed_packages[package_name]
            self.save_installed_packages()
            
            self.logger.info(f"✅ Package desinstalado: {package_name}")
            return True
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao desinstalar package: {e}")
            raise
    
    def load_package_workflow(self, package_name: str) -> Optional[Workflow]:
        """Carregar workflow de package instalado"""
        
        if package_name not in self.installed_packages:
            self.logger.warning(f"⚠️ Package não instalado: {package_name}")
            return None
        
        try:
            package_dir = self.installed_dir / package_name
            workflow_file = package_dir / "workflow.json"
            
            if not workflow_file.exists():
                self.logger.error(f"❌ Workflow não encontrado no package: {package_name}")
                return None
            
            with open(workflow_file, 'r', encoding='utf-8') as f:
                workflow_data = f.read()
            
            workflow = Workflow.from_json(workflow_data)
            
            self.logger.info(f"📋 Workflow carregado do package: {package_name}")
            self.logger.debug(f"🎯 Workflow: {workflow.name} ({len(workflow.activities)} atividades)")
            
            return workflow
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar workflow do package {package_name}: {e}")
            return None
    
    def load_package_assets(self, package_name: str) -> List[Asset]:
        """Carregar assets de package instalado"""
        
        if package_name not in self.installed_packages:
            self.logger.warning(f"⚠️ Package não instalado: {package_name}")
            return []
        
        try:
            package_dir = self.installed_dir / package_name
            assets_dir = package_dir / "assets"
            
            if not assets_dir.exists():
                self.logger.debug(f"📁 Nenhum asset encontrado no package: {package_name}")
                return []
            
            # Carregar manifest
            manifest_file = assets_dir / "manifest.json"
            if not manifest_file.exists():
                self.logger.warning(f"⚠️ Manifest de assets não encontrado: {package_name}")
                return []
            
            with open(manifest_file, 'r', encoding='utf-8') as f:
                assets_data = json.load(f)
            
            assets = []
            for asset_data in assets_data:
                try:
                    asset = Asset.from_dict(asset_data)
                    assets.append(asset)
                except Exception as e:
                    self.logger.warning(f"⚠️ Erro ao carregar asset: {e}")
            
            self.logger.info(f"📦 {len(assets)} assets carregados do package: {package_name}")
            return assets
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao carregar assets do package {package_name}: {e}")
            return []
    
    def list_installed_packages(self) -> List[PackageMetadata]:
        """Listar packages instalados"""
        return list(self.installed_packages.values())
    
    def search_packages(self, query: str) -> List[PackageMetadata]:
        """Buscar packages por nome, descrição ou keywords"""
        query = query.lower()
        results = []
        
        for metadata in self.installed_packages.values():
            if (query in metadata.name.lower() or
                query in metadata.description.lower() or
                query in metadata.author.lower() or
                any(query in keyword.lower() for keyword in metadata.keywords)):
                results.append(metadata)
        
        self.logger.debug(f"🔍 Busca por '{query}': {len(results)} resultados")
        return results
    
    def get_package_info(self, package_name: str) -> Optional[PackageMetadata]:
        """Obter informações de package instalado"""
        return self.installed_packages.get(package_name)
    
    def export_package(self, package_name: str, output_path: str) -> str:
        """Exportar package instalado para arquivo"""
        
        if package_name not in self.installed_packages:
            raise ValueError(f"Package não instalado: {package_name}")
        
        try:
            package_dir = self.installed_dir / package_name
            output_path = Path(output_path)
            
            self.logger.info(f"📤 Exportando package: {package_name} → {output_path}")
            
            with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in package_dir.rglob('*'):
                    if file_path.is_file():
                        arcname = file_path.relative_to(package_dir)
                        zipf.write(file_path, arcname)
            
            self.logger.info(f"✅ Package exportado: {output_path}")
            return str(output_path)
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao exportar package: {e}")
            raise
    
    def validate_package(self, package_path: str) -> Tuple[bool, List[str]]:
        """Validar package antes da instalação"""
        
        package_path = Path(package_path)
        errors = []
        
        self.logger.info(f"🔍 Validando package: {package_path.name}")
        
        try:
            if not package_path.exists():
                errors.append("Arquivo de package não encontrado")
                return False, errors
            
            # === Verificar se é ZIP válido ===
            if not zipfile.is_zipfile(package_path):
                errors.append("Arquivo não é um ZIP válido")
                return False, errors
            
            # === Extrair temporariamente ===
            temp_dir = self.temp_dir / f"validate_{int(datetime.now().timestamp())}"
            temp_dir.mkdir(exist_ok=True)
            
            try:
                with zipfile.ZipFile(package_path, 'r') as zipf:
                    zipf.extractall(temp_dir)
                
                # === Verificar estrutura ===
                required_files = ['package.json']
                for req_file in required_files:
                    if not (temp_dir / req_file).exists():
                        errors.append(f"Arquivo obrigatório não encontrado: {req_file}")
                
                # === Validar metadados ===
                if (temp_dir / "package.json").exists():
                    try:
                        with open(temp_dir / "package.json", 'r', encoding='utf-8') as f:
                            metadata_data = json.load(f)
                        
                        # Verificar campos obrigatórios
                        required_fields = ['name', 'version']
                        for field in required_fields:
                            if field not in metadata_data:
                                errors.append(f"Campo obrigatório não encontrado: {field}")
                        
                        # Validar formato da versão
                        if 'version' in metadata_data:
                            version = metadata_data['version']
                            if not self._validate_version(version):
                                errors.append(f"Formato de versão inválido: {version}")
                        
                    except json.JSONDecodeError:
                        errors.append("package.json contém JSON inválido")
                
                # === Validar workflow se existe ===
                if (temp_dir / "workflow.json").exists():
                    try:
                        with open(temp_dir / "workflow.json", 'r', encoding='utf-8') as f:
                            workflow_data = f.read()
                        
                        workflow = Workflow.from_json(workflow_data)
                        workflow_errors = workflow.validate()
                        
                        if workflow_errors:
                            errors.extend([f"Workflow inválido: {err}" for err in workflow_errors])
                        
                    except Exception as e:
                        errors.append(f"Erro ao validar workflow: {str(e)}")
            
            finally:
                # Limpar temporários
                if temp_dir.exists():
                    shutil.rmtree(temp_dir)
            
            is_valid = len(errors) == 0
            
            if is_valid:
                self.logger.info(f"✅ Package válido: {package_path.name}")
            else:
                self.logger.warning(f"❌ Package inválido: {len(errors)} erros encontrados")
                for error in errors:
                    self.logger.warning(f"  • {error}")
            
            return is_valid, errors
        
        except Exception as e:
            error_msg = f"Erro durante validação: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            errors.append(error_msg)
            return False, errors
    
    def _calculate_package_checksum(self, directory: Path, exclude_metadata: bool = False) -> str:
        """Calcular checksum MD5 do conteúdo do package"""
        
        hasher = hashlib.md5()
        
        for file_path in sorted(directory.rglob('*')):
            if file_path.is_file():
                # Excluir package.json se solicitado (para validação)
                if exclude_metadata and file_path.name == 'package.json':
                    continue
                
                with open(file_path, 'rb') as f:
                    for chunk in iter(lambda: f.read(4096), b""):
                        hasher.update(chunk)
        
        return hasher.hexdigest()
    
    def _check_dependencies(self, metadata: PackageMetadata) -> List[str]:
        """Verificar dependências não atendidas"""
        missing = []
        
        for dependency in metadata.dependencies:
            if dependency.required and dependency.name not in self.installed_packages:
                missing.append(str(dependency))
        
        return missing
    
    def _find_dependent_packages(self, package_name: str) -> List[str]:
        """Encontrar packages que dependem do package especificado"""
        dependents = []
        
        for pkg_name, metadata in self.installed_packages.items():
            for dependency in metadata.dependencies:
                if dependency.name == package_name:
                    dependents.append(pkg_name)
                    break
        
        return dependents
    
    def _validate_version(self, version: str) -> bool:
        """Validar formato de versão (semver básico)"""
        import re
        # Padrão semver simplificado: X.Y.Z
        pattern = r'^\d+\.\d+\.\d+$'
        return bool(re.match(pattern, version))
    
    def get_manager_stats(self) -> Dict[str, Any]:
        """Obter estatísticas do gerenciador"""
        
        total_workflows = sum(pkg.workflow_count for pkg in self.installed_packages.values())
        total_assets = sum(pkg.asset_count for pkg in self.installed_packages.values())
        total_activities = sum(pkg.activity_count for pkg in self.installed_packages.values())
        
        return {
            "installed_packages": len(self.installed_packages),
            "total_workflows": total_workflows,
            "total_assets": total_assets,
            "total_activities": total_activities,
            "packages_dir": str(self.packages_dir),
            "cache_size": self._get_directory_size(self.cache_dir),
            "temp_size": self._get_directory_size(self.temp_dir)
        }
    
    def _get_directory_size(self, directory: Path) -> int:
        """Obter tamanho total de um diretório em bytes"""
        total_size = 0
        
        try:
            for file_path in directory.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except:
            pass
        
        return total_size
    
    def cleanup_temp(self):
        """Limpar arquivos temporários"""
        
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                self.temp_dir.mkdir(exist_ok=True)
                self.logger.info("🧹 Arquivos temporários limpos")
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao limpar temporários: {e}")

# ==================== FACTORY FUNCTION ====================

def create_package_manager(packages_dir: str = "data/packages") -> PackageManager:
    """Criar gerenciador de packages configurado"""
    
    manager = PackageManager(packages_dir)
    
    # Log inicial
    stats = manager.get_manager_stats()
    manager.logger.info(f"📊 Estatísticas: {stats['installed_packages']} packages instalados")
    
    return manager