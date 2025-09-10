"""
Utility Functions - Funções utilitárias centralizadas com logs
Arquivo: src/utils/file_utils.py
"""

import os
import shutil
import hashlib
import zipfile
import tarfile
import tempfile
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime
import json
import mimetypes
import stat

class FileUtils:
    """Utilitários completos para manipulação de arquivos"""
    
    def __init__(self):
        self.logger = logging.getLogger("file_utils")
        self.logger.info("📁 File Utils inicializado")
    
    def ensure_directory(self, directory_path: Union[str, Path], 
                        create_parents: bool = True) -> Path:
        """
        Garantir que diretório existe
        
        Args:
            directory_path: Caminho do diretório
            create_parents: Criar diretórios pai se necessário
        
        Returns:
            Path do diretório criado
        """
        
        directory_path = Path(directory_path)
        
        if not directory_path.exists():
            self.logger.info(f"📁 Criando diretório: {directory_path}")
            directory_path.mkdir(parents=create_parents, exist_ok=True)
        
        elif not directory_path.is_dir():
            raise ValueError(f"Caminho não é um diretório: {directory_path}")
        
        return directory_path
    
    def copy_file(self, source_path: Union[str, Path], 
                  dest_path: Union[str, Path], 
                  overwrite: bool = False,
                  preserve_metadata: bool = True) -> Dict[str, Any]:
        """
        Copiar arquivo com logs detalhados
        
        Args:
            source_path: Arquivo origem
            dest_path: Arquivo destino
            overwrite: Sobrescrever se existir
            preserve_metadata: Preservar metadados (timestamps, permissões)
        
        Returns:
            Informações da operação
        """
        
        source_path = Path(source_path)
        dest_path = Path(dest_path)
        
        self.logger.info(f"📋 Copiando: {source_path} → {dest_path}")
        
        # Verificações
        if not source_path.exists():
            raise FileNotFoundError(f"Arquivo origem não encontrado: {source_path}")
        
        if dest_path.exists() and not overwrite:
            raise FileExistsError(f"Arquivo destino já existe: {dest_path}")
        
        # Criar diretório destino se necessário
        self.ensure_directory(dest_path.parent)
        
        # Obter informações do arquivo origem
        source_stats = source_path.stat()
        start_time = datetime.now()
        
        try:
            # Copiar arquivo
            if preserve_metadata:
                shutil.copy2(source_path, dest_path)  # Preserva metadados
            else:
                shutil.copy(source_path, dest_path)   # Apenas conteúdo
            
            # Verificar resultado
            dest_stats = dest_path.stat()
            copy_time = (datetime.now() - start_time).total_seconds()
            
            self.logger.info(f"✅ Arquivo copiado em {copy_time:.2f}s")
            self.logger.debug(f"📊 Tamanho: {source_stats.st_size:,} bytes")
            
            return {
                'source_path': str(source_path),
                'dest_path': str(dest_path),
                'source_size': source_stats.st_size,
                'dest_size': dest_stats.st_size,
                'copy_time_seconds': copy_time,
                'preserve_metadata': preserve_metadata,
                'status': 'success'
            }
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao copiar arquivo: {e}")
            raise
    
    def move_file(self, source_path: Union[str, Path], 
                  dest_path: Union[str, Path],
                  overwrite: bool = False) -> Dict[str, Any]:
        """
        Mover/renomear arquivo
        
        Args:
            source_path: Arquivo origem
            dest_path: Arquivo destino
            overwrite: Sobrescrever se existir
        
        Returns:
            Informações da operação
        """
        
        source_path = Path(source_path)
        dest_path = Path(dest_path)
        
        self.logger.info(f"📦 Movendo: {source_path} → {dest_path}")
        
        # Verificações
        if not source_path.exists():
            raise FileNotFoundError(f"Arquivo origem não encontrado: {source_path}")
        
        if dest_path.exists() and not overwrite:
            raise FileExistsError(f"Arquivo destino já existe: {dest_path}")
        
        # Obter informações antes da movimentação
        source_stats = source_path.stat()
        start_time = datetime.now()
        
        # Criar diretório destino se necessário
        self.ensure_directory(dest_path.parent)
        
        try:
            # Mover arquivo
            shutil.move(str(source_path), str(dest_path))
            
            move_time = (datetime.now() - start_time).total_seconds()
            
            self.logger.info(f"✅ Arquivo movido em {move_time:.2f}s")
            self.logger.debug(f"📊 Tamanho: {source_stats.st_size:,} bytes")
            
            return {
                'source_path': str(source_path),
                'dest_path': str(dest_path),
                'file_size': source_stats.st_size,
                'move_time_seconds': move_time,
                'status': 'success'
            }
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao mover arquivo: {e}")
            raise
    
    def delete_file(self, file_path: Union[str, Path], 
                   force: bool = False) -> Dict[str, Any]:
        """
        Deletar arquivo com segurança
        
        Args:
            file_path: Caminho do arquivo
            force: Forçar deleção (remover proteção de escrita)
        
        Returns:
            Informações da operação
        """
        
        file_path = Path(file_path)
        
        self.logger.info(f"🗑️ Deletando arquivo: {file_path}")
        
        if not file_path.exists():
            self.logger.warning(f"⚠️ Arquivo não existe: {file_path}")
            return {'status': 'not_found', 'file_path': str(file_path)}
        
        # Obter informações antes de deletar
        file_stats = file_path.stat()
        file_size = file_stats.st_size
        file_name = file_path.name
        
        try:
            # Remover proteção de escrita se necessário
            if force and not os.access(file_path, os.W_OK):
                os.chmod(file_path, stat.S_IWRITE)
                self.logger.debug("🔓 Proteção de escrita removida")
            
            # Deletar arquivo
            file_path.unlink()
            
            # Verificar se foi deletado
            if file_path.exists():
                raise Exception("Arquivo não foi deletado")
            
            self.logger.info(f"✅ Arquivo deletado: {file_name}")
            self.logger.debug(f"📊 Tamanho: {file_size:,} bytes")
            
            return {
                'file_path': str(file_path),
                'file_name': file_name,
                'file_size': file_size,
                'status': 'success'
            }
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao deletar arquivo: {e}")
            raise
    
    def get_file_info(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Obter informações detalhadas do arquivo
        
        Args:
            file_path: Caminho do arquivo
        
        Returns:
            Dicionário com informações do arquivo
        """
        
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        try:
            stats = file_path.stat()
            
            # Informações básicas
            info = {
                'name': file_path.name,
                'path': str(file_path.absolute()),
                'parent': str(file_path.parent),
                'size': stats.st_size,
                'size_human': self._format_size(stats.st_size),
                'extension': file_path.suffix.lower(),
                'is_file': file_path.is_file(),
                'is_dir': file_path.is_dir(),
                'is_symlink': file_path.is_symlink(),
                'created': datetime.fromtimestamp(stats.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stats.st_mtime).isoformat(),
                'accessed': datetime.fromtimestamp(stats.st_atime).isoformat(),
                'permissions': oct(stats.st_mode)[-3:],
                'is_readable': os.access(file_path, os.R_OK),
                'is_writable': os.access(file_path, os.W_OK),
                'is_executable': os.access(file_path, os.X_OK)
            }
            
            # Tipo MIME se for arquivo
            if file_path.is_file():
                mime_type, encoding = mimetypes.guess_type(str(file_path))
                info['mime_type'] = mime_type
                info['encoding'] = encoding
            
            # Hash MD5 para arquivos pequenos (< 100MB)
            if file_path.is_file() and stats.st_size < 100 * 1024 * 1024:
                info['md5_hash'] = self.calculate_file_hash(file_path, 'md5')
            
            self.logger.debug(f"📊 Info obtida para: {file_path.name}")
            
            return info
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao obter info do arquivo: {e}")
            raise
    
    def calculate_file_hash(self, file_path: Union[str, Path], 
                          algorithm: str = 'md5') -> str:
        """
        Calcular hash do arquivo
        
        Args:
            file_path: Caminho do arquivo
            algorithm: Algoritmo de hash (md5, sha1, sha256)
        
        Returns:
            Hash hexadecimal do arquivo
        """
        
        file_path = Path(file_path)
        
        if not file_path.exists() or not file_path.is_file():
            raise ValueError(f"Arquivo inválido: {file_path}")
        
        # Escolher algoritmo
        if algorithm.lower() == 'md5':
            hasher = hashlib.md5()
        elif algorithm.lower() == 'sha1':
            hasher = hashlib.sha1()
        elif algorithm.lower() == 'sha256':
            hasher = hashlib.sha256()
        else:
            raise ValueError(f"Algoritmo não suportado: {algorithm}")
        
        self.logger.debug(f"🔐 Calculando {algorithm.upper()}: {file_path.name}")
        
        try:
            # Ler arquivo em chunks para arquivos grandes
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            
            hash_value = hasher.hexdigest()
            
            self.logger.debug(f"✅ {algorithm.upper()}: {hash_value}")
            
            return hash_value
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao calcular hash: {e}")
            raise
    
    def find_files(self, directory_path: Union[str, Path],
                  pattern: str = "*",
                  recursive: bool = True,
                  include_dirs: bool = False,
                  min_size: int = 0,
                  max_size: int = 0,
                  modified_after: datetime = None,
                  modified_before: datetime = None) -> List[Dict[str, Any]]:
        """
        Buscar arquivos com filtros avançados
        
        Args:
            directory_path: Diretório para busca
            pattern: Padrão de nome (glob)
            recursive: Busca recursiva
            include_dirs: Incluir diretórios
            min_size: Tamanho mínimo em bytes
            max_size: Tamanho máximo em bytes
            modified_after: Modificado após esta data
            modified_before: Modificado antes desta data
        
        Returns:
            Lista de informações dos arquivos encontrados
        """
        
        directory_path = Path(directory_path)
        
        if not directory_path.exists() or not directory_path.is_dir():
            raise ValueError(f"Diretório inválido: {directory_path}")
        
        self.logger.info(f"🔍 Buscando arquivos em: {directory_path}")
        self.logger.debug(f"📋 Padrão: {pattern}, Recursivo: {recursive}")
        
        try:
            found_files = []
            
            # Usar glob para busca
            if recursive:
                files = directory_path.rglob(pattern)
            else:
                files = directory_path.glob(pattern)
            
            for file_path in files:
                try:
                    # Aplicar filtros
                    if not include_dirs and file_path.is_dir():
                        continue
                    
                    stats = file_path.stat()
                    
                    # Filtro de tamanho
                    if min_size > 0 and stats.st_size < min_size:
                        continue
                    
                    if max_size > 0 and stats.st_size > max_size:
                        continue
                    
                    # Filtro de data de modificação
                    mod_time = datetime.fromtimestamp(stats.st_mtime)
                    
                    if modified_after and mod_time < modified_after:
                        continue
                    
                    if modified_before and mod_time > modified_before:
                        continue
                    
                    # Adicionar à lista
                    file_info = {
                        'name': file_path.name,
                        'path': str(file_path),
                        'relative_path': str(file_path.relative_to(directory_path)),
                        'size': stats.st_size,
                        'size_human': self._format_size(stats.st_size),
                        'modified': mod_time.isoformat(),
                        'is_file': file_path.is_file(),
                        'is_dir': file_path.is_dir(),
                        'extension': file_path.suffix.lower()
                    }
                    
                    found_files.append(file_info)
                
                except Exception as e:
                    self.logger.warning(f"⚠️ Erro ao processar {file_path}: {e}")
                    continue
            
            # Ordenar por nome
            found_files.sort(key=lambda x: x['name'].lower())
            
            self.logger.info(f"✅ Encontrados {len(found_files)} arquivos")
            
            return found_files
        
        except Exception as e:
            self.logger.error(f"❌ Erro na busca: {e}")
            raise
    
    def compress_files(self, file_paths: List[Union[str, Path]],
                      output_path: Union[str, Path],
                      compression_type: str = 'zip',
                      compression_level: int = 6) -> Dict[str, Any]:
        """
        Comprimir arquivos
        
        Args:
            file_paths: Lista de arquivos para comprimir
            output_path: Arquivo de saída
            compression_type: Tipo de compressão (zip, tar, tar.gz)
            compression_level: Nível de compressão (0-9)
        
        Returns:
            Informações da compressão
        """
        
        output_path = Path(output_path)
        
        self.logger.info(f"📦 Comprimindo {len(file_paths)} arquivos")
        self.logger.info(f"📄 Saída: {output_path}")
        
        # Criar diretório de saída se necessário
        self.ensure_directory(output_path.parent)
        
        try:
            start_time = datetime.now()
            total_size = 0
            files_added = 0
            
            if compression_type == 'zip':
                with zipfile.ZipFile(output_path, 'w', 
                                   compression=zipfile.ZIP_DEFLATED,
                                   compresslevel=compression_level) as zipf:
                    
                    for file_path in file_paths:
                        file_path = Path(file_path)
                        
                        if file_path.exists() and file_path.is_file():
                            # Adicionar arquivo ao ZIP
                            zipf.write(file_path, file_path.name)
                            
                            total_size += file_path.stat().st_size
                            files_added += 1
                            
                            self.logger.debug(f"📄 Adicionado: {file_path.name}")
            
            elif compression_type in ['tar', 'tar.gz']:
                mode = 'w:gz' if compression_type == 'tar.gz' else 'w'
                
                with tarfile.open(output_path, mode) as tarf:
                    for file_path in file_paths:
                        file_path = Path(file_path)
                        
                        if file_path.exists() and file_path.is_file():
                            # Adicionar arquivo ao TAR
                            tarf.add(file_path, file_path.name)
                            
                            total_size += file_path.stat().st_size
                            files_added += 1
                            
                            self.logger.debug(f"📄 Adicionado: {file_path.name}")
            
            else:
                raise ValueError(f"Tipo de compressão não suportado: {compression_type}")
            
            # Estatísticas
            compress_time = (datetime.now() - start_time).total_seconds()
            compressed_size = output_path.stat().st_size
            compression_ratio = (1 - compressed_size / total_size) * 100 if total_size > 0 else 0
            
            self.logger.info(f"✅ Compressão concluída em {compress_time:.2f}s")
            self.logger.info(f"📊 {files_added} arquivos, {total_size:,} → {compressed_size:,} bytes")
            self.logger.info(f"📊 Taxa de compressão: {compression_ratio:.1f}%")
            
            return {
                'output_path': str(output_path),
                'files_added': files_added,
                'original_size': total_size,
                'compressed_size': compressed_size,
                'compression_ratio': compression_ratio,
                'compression_time_seconds': compress_time,
                'compression_type': compression_type,
                'status': 'success'
            }
        
        except Exception as e:
            self.logger.error(f"❌ Erro na compressão: {e}")
            raise
    
    def extract_archive(self, archive_path: Union[str, Path],
                       extract_path: Union[str, Path],
                       overwrite: bool = False) -> Dict[str, Any]:
        """
        Extrair arquivo comprimido
        
        Args:
            archive_path: Caminho do arquivo comprimido
            extract_path: Diretório de extração
            overwrite: Sobrescrever arquivos existentes
        
        Returns:
            Informações da extração
        """
        
        archive_path = Path(archive_path)
        extract_path = Path(extract_path)
        
        if not archive_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {archive_path}")
        
        self.logger.info(f"📦 Extraindo: {archive_path.name}")
        self.logger.info(f"📁 Destino: {extract_path}")
        
        # Criar diretório de extração
        self.ensure_directory(extract_path)
        
        try:
            start_time = datetime.now()
            files_extracted = 0
            
            # Determinar tipo do arquivo
            if zipfile.is_zipfile(archive_path):
                # Arquivo ZIP
                with zipfile.ZipFile(archive_path, 'r') as zipf:
                    for member in zipf.namelist():
                        member_path = extract_path / member
                        
                        # Verificar se deve sobrescrever
                        if member_path.exists() and not overwrite:
                            self.logger.warning(f"⚠️ Arquivo existe, pulando: {member}")
                            continue
                        
                        # Extrair arquivo
                        zipf.extract(member, extract_path)
                        files_extracted += 1
                        
                        self.logger.debug(f"📄 Extraído: {member}")
            
            elif tarfile.is_tarfile(archive_path):
                # Arquivo TAR
                with tarfile.open(archive_path, 'r:*') as tarf:
                    for member in tarf.getmembers():
                        member_path = extract_path / member.name
                        
                        # Verificar se deve sobrescrever
                        if member_path.exists() and not overwrite:
                            self.logger.warning(f"⚠️ Arquivo existe, pulando: {member.name}")
                            continue
                        
                        # Extrair arquivo
                        tarf.extract(member, extract_path)
                        files_extracted += 1
                        
                        self.logger.debug(f"📄 Extraído: {member.name}")
            
            else:
                raise ValueError(f"Formato de arquivo não suportado: {archive_path.suffix}")
            
            # Estatísticas
            extract_time = (datetime.now() - start_time).total_seconds()
            
            self.logger.info(f"✅ Extração concluída em {extract_time:.2f}s")
            self.logger.info(f"📊 {files_extracted} arquivos extraídos")
            
            return {
                'archive_path': str(archive_path),
                'extract_path': str(extract_path),
                'files_extracted': files_extracted,
                'extract_time_seconds': extract_time,
                'overwrite': overwrite,
                'status': 'success'
            }
        
        except Exception as e:
            self.logger.error(f"❌ Erro na extração: {e}")
            raise
    
    def _format_size(self, size_bytes: int) -> str:
        """Formatar tamanho em bytes para formato legível"""
        
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        import math
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        
        return f"{s} {size_names[i]}"

# ==================== GLOBAL INSTANCE ====================

# Instância global para uso conveniente
file_utils = FileUtils()

# ==================== CONVENIENCE FUNCTIONS ====================

def ensure_directory(directory_path: Union[str, Path]) -> Path:
    """Função conveniente para garantir que diretório existe"""
    return file_utils.ensure_directory(directory_path)

def copy_file(source_path: Union[str, Path], dest_path: Union[str, Path], 
             overwrite: bool = False) -> Dict[str, Any]:
    """Função conveniente para copiar arquivo"""
    return file_utils.copy_file(source_path, dest_path, overwrite)

def move_file(source_path: Union[str, Path], dest_path: Union[str, Path],
             overwrite: bool = False) -> Dict[str, Any]:
    """Função conveniente para mover arquivo"""
    return file_utils.move_file(source_path, dest_path, overwrite)

def delete_file(file_path: Union[str, Path], force: bool = False) -> Dict[str, Any]:
    """Função conveniente para deletar arquivo"""
    return file_utils.delete_file(file_path, force)

def get_file_info(file_path: Union[str, Path]) -> Dict[str, Any]:
    """Função conveniente para obter informações do arquivo"""
    return file_utils.get_file_info(file_path)

def calculate_file_hash(file_path: Union[str, Path], algorithm: str = 'md5') -> str:
    """Função conveniente para calcular hash do arquivo"""
    return file_utils.calculate_file_hash(file_path, algorithm)

def find_files(directory_path: Union[str, Path], pattern: str = "*", 
              recursive: bool = True, **kwargs) -> List[Dict[str, Any]]:
    """Função conveniente para buscar arquivos"""
    return file_utils.find_files(directory_path, pattern, recursive, **kwargs)