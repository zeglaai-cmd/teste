"""
File Handling Activities - Processamento completo de arquivos com logs
Arquivo: src/activities/file_handling.py
"""

import os
import shutil
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
import json
import csv
from datetime import datetime
import tempfile

# === EXCEL PROCESSING ===
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    import pandas as pd
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    print("⚠️ Excel libraries não disponíveis. Execute: pip install openpyxl pandas")

# === PDF PROCESSING ===
try:
    import PyPDF2
    import pdfplumber
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("⚠️ PDF libraries não disponíveis. Execute: pip install PyPDF2 pdfplumber reportlab")

# === WORD PROCESSING ===
try:
    from docx import Document
    from docx.shared import Inches
    WORD_AVAILABLE = True
except ImportError:
    WORD_AVAILABLE = False
    print("⚠️ Word library não disponível. Execute: pip install python-docx")

# === IMAGE PROCESSING ===
try:
    from PIL import Image, ImageDraw, ImageFont
    IMAGE_AVAILABLE = True
except ImportError:
    IMAGE_AVAILABLE = False
    print("⚠️ Pillow não disponível. Execute: pip install Pillow")

def execute_read_file_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para ler arquivo de texto
    
    Parâmetros:
    - file_path: Caminho do arquivo
    - encoding: Codificação do arquivo (utf-8, latin1, etc.)
    - variable_name: Nome da variável para armazenar conteúdo
    """
    
    file_path = parameters.get('file_path', '')
    encoding = parameters.get('encoding', 'utf-8')
    variable_name = parameters.get('variable_name', 'file_content')
    
    if not file_path:
        raise ValueError("Caminho do arquivo é obrigatório")
    
    # Resolver variáveis no caminho
    if isinstance(file_path, str) and '${' in file_path:
        file_path = context.resolve_variable_references(file_path)
    
    context.log(f"🔍 Lendo arquivo: {file_path}")
    
    try:
        file_path = Path(file_path)
        
        # Verificar se arquivo existe
        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        # Log de informações do arquivo
        file_stats = file_path.stat()
        file_size = file_stats.st_size
        modified_time = datetime.fromtimestamp(file_stats.st_mtime)
        
        context.log(f"📊 Arquivo: {file_size} bytes, modificado em {modified_time}")
        
        # Ler conteúdo
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        
        # Estatísticas do conteúdo
        lines_count = len(content.splitlines())
        chars_count = len(content)
        
        context.log(f"📝 Conteúdo lido: {lines_count} linhas, {chars_count} caracteres")
        
        # Armazenar em variável
        context.set_variable(variable_name, content)
        
        return {
            'file_path': str(file_path),
            'content_length': chars_count,
            'lines_count': lines_count,
            'encoding': encoding,
            'variable_name': variable_name,
            'file_size': file_size,
            'modified_time': modified_time.isoformat(),
            'status': 'success'
        }
    
    except UnicodeDecodeError as e:
        error_msg = f"Erro de codificação: {str(e)}. Tente uma codificação diferente."
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)
    
    except Exception as e:
        error_msg = f"Erro ao ler arquivo: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_write_file_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para escrever arquivo de texto
    
    Parâmetros:
    - file_path: Caminho do arquivo
    - content: Conteúdo a escrever
    - encoding: Codificação do arquivo
    - mode: Modo de escrita (write, append)
    - create_dirs: Criar diretórios se não existirem
    """
    
    file_path = parameters.get('file_path', '')
    content = parameters.get('content', '')
    encoding = parameters.get('encoding', 'utf-8')
    mode = parameters.get('mode', 'write')  # write ou append
    create_dirs = parameters.get('create_dirs', True)
    
    if not file_path:
        raise ValueError("Caminho do arquivo é obrigatório")
    
    # Resolver variáveis
    if isinstance(file_path, str) and '${' in file_path:
        file_path = context.resolve_variable_references(file_path)
    
    if isinstance(content, str) and '${' in content:
        content = context.resolve_variable_references(content)
    
    context.log(f"✏️ Escrevendo arquivo: {file_path}")
    
    try:
        file_path = Path(file_path)
        
        # Criar diretórios se necessário
        if create_dirs:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            context.log(f"📁 Diretório criado: {file_path.parent}")
        
        # Determinar modo de abertura
        write_mode = 'a' if mode == 'append' else 'w'
        
        # Escrever arquivo
        with open(file_path, write_mode, encoding=encoding) as f:
            f.write(content)
        
        # Estatísticas
        file_stats = file_path.stat()
        content_length = len(content)
        lines_count = len(content.splitlines())
        
        context.log(f"💾 Arquivo escrito: {content_length} caracteres, {lines_count} linhas")
        context.log(f"📊 Tamanho final: {file_stats.st_size} bytes")
        
        return {
            'file_path': str(file_path),
            'content_length': content_length,
            'lines_count': lines_count,
            'encoding': encoding,
            'mode': mode,
            'file_size': file_stats.st_size,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao escrever arquivo: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

# ==================== EXCEL ACTIVITIES ====================

def execute_excel_read_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para ler planilha Excel
    
    Parâmetros:
    - file_path: Caminho do arquivo Excel
    - sheet_name: Nome da planilha (padrão: primeira)
    - range: Intervalo de células (ex: A1:C10)
    - has_header: Primeira linha é cabeçalho
    - variable_name: Nome da variável para dados
    """
    
    if not EXCEL_AVAILABLE:
        raise RuntimeError("Bibliotecas Excel não disponíveis")
    
    file_path = parameters.get('file_path', '')
    sheet_name = parameters.get('sheet_name', None)  # None = primeira planilha
    cell_range = parameters.get('range', None)
    has_header = parameters.get('has_header', True)
    variable_name = parameters.get('variable_name', 'excel_data')
    
    if not file_path:
        raise ValueError("Caminho do arquivo é obrigatório")
    
    # Resolver variáveis
    if isinstance(file_path, str) and '${' in file_path:
        file_path = context.resolve_variable_references(file_path)
    
    context.log(f"📊 Lendo Excel: {file_path}")
    
    try:
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo Excel não encontrado: {file_path}")
        
        # Abrir workbook
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        
        # Log das planilhas disponíveis
        context.log(f"📋 Planilhas disponíveis: {', '.join(workbook.sheetnames)}")
        
        # Selecionar planilha
        if sheet_name:
            if sheet_name not in workbook.sheetnames:
                raise ValueError(f"Planilha '{sheet_name}' não encontrada")
            worksheet = workbook[sheet_name]
        else:
            worksheet = workbook.active
            sheet_name = worksheet.title
        
        context.log(f"📄 Planilha selecionada: {sheet_name}")
        
        # Determinar intervalo
        if cell_range:
            cells = worksheet[cell_range]
            context.log(f"🎯 Intervalo: {cell_range}")
        else:
            # Usar dados úteis da planilha
            max_row = worksheet.max_row
            max_col = worksheet.max_column
            cells = worksheet[f"A1:{openpyxl.utils.get_column_letter(max_col)}{max_row}"]
            context.log(f"🎯 Intervalo automático: A1:{openpyxl.utils.get_column_letter(max_col)}{max_row}")
        
        # Extrair dados
        data = []
        header = None
        
        for row_idx, row in enumerate(cells):
            row_data = []
            for cell in row:
                value = cell.value
                # Converter para string se necessário
                if value is None:
                    value = ""
                elif isinstance(value, datetime):
                    value = value.isoformat()
                row_data.append(value)
            
            if row_idx == 0 and has_header:
                header = row_data
                context.log(f"📋 Cabeçalho: {header}")
            else:
                data.append(row_data)
        
        # Criar estrutura de dados
        if has_header and header:
            # Lista de dicionários
            structured_data = []
            for row in data:
                row_dict = {}
                for col_idx, col_name in enumerate(header):
                    if col_idx < len(row):
                        row_dict[col_name] = row[col_idx]
                structured_data.append(row_dict)
            data = structured_data
        
        # Armazenar dados
        context.set_variable(variable_name, data)
        
        context.log(f"✅ Excel lido: {len(data)} linhas de dados")
        
        return {
            'file_path': str(file_path),
            'sheet_name': sheet_name,
            'rows_count': len(data),
            'columns_count': len(header) if header else (len(data[0]) if data else 0),
            'has_header': has_header,
            'variable_name': variable_name,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao ler Excel: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_excel_write_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para escrever planilha Excel
    
    Parâmetros:
    - file_path: Caminho do arquivo Excel
    - data: Dados a escrever (lista de dicionários ou lista de listas)
    - sheet_name: Nome da planilha
    - start_cell: Célula inicial (ex: A1)
    - include_header: Incluir cabeçalho
    - overwrite: Sobrescrever arquivo existente
    """
    
    if not EXCEL_AVAILABLE:
        raise RuntimeError("Bibliotecas Excel não disponíveis")
    
    file_path = parameters.get('file_path', '')
    data = parameters.get('data', [])
    sheet_name = parameters.get('sheet_name', 'Dados')
    start_cell = parameters.get('start_cell', 'A1')
    include_header = parameters.get('include_header', True)
    overwrite = parameters.get('overwrite', True)
    
    if not file_path:
        raise ValueError("Caminho do arquivo é obrigatório")
    
    if not data:
        raise ValueError("Dados são obrigatórios")
    
    # Resolver variáveis
    if isinstance(file_path, str) and '${' in file_path:
        file_path = context.resolve_variable_references(file_path)
    
    # Obter dados de variável se necessário
    if isinstance(data, str) and data.startswith('${'):
        data = context.get_variable(data.replace('${', '').replace('}', ''))
    
    context.log(f"📊 Escrevendo Excel: {file_path}")
    
    try:
        file_path = Path(file_path)
        
        # Criar diretório se necessário
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Criar ou abrir workbook
        if file_path.exists() and not overwrite:
            workbook = openpyxl.load_workbook(file_path)
            if sheet_name in workbook.sheetnames:
                worksheet = workbook[sheet_name]
            else:
                worksheet = workbook.create_sheet(sheet_name)
        else:
            workbook = openpyxl.Workbook()
            worksheet = workbook.active
            worksheet.title = sheet_name
        
        context.log(f"📄 Planilha: {sheet_name}")
        
        # Processar dados
        if not data:
            context.log("⚠️ Nenhum dado para escrever")
            return {'status': 'no_data'}
        
        # Determinar estrutura dos dados
        first_item = data[0]
        is_dict_data = isinstance(first_item, dict)
        
        # Obter célula inicial
        start_row, start_col = openpyxl.utils.coordinate_from_string(start_cell)
        start_row_num = start_row
        start_col_num = openpyxl.utils.column_index_from_string(start_col)
        
        current_row = start_row_num
        
        # Escrever cabeçalho se necessário
        if include_header and is_dict_data:
            headers = list(first_item.keys())
            for col_idx, header in enumerate(headers):
                cell = worksheet.cell(row=current_row, column=start_col_num + col_idx)
                cell.value = header
                # Estilo do cabeçalho
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            
            current_row += 1
            context.log(f"📋 Cabeçalho escrito: {headers}")
        
        # Escrever dados
        rows_written = 0
        for item in data:
            if is_dict_data:
                # Dicionário - usar ordem das chaves do primeiro item
                values = [item.get(key, '') for key in first_item.keys()]
            else:
                # Lista
                values = item if isinstance(item, (list, tuple)) else [item]
            
            for col_idx, value in enumerate(values):
                cell = worksheet.cell(row=current_row, column=start_col_num + col_idx)
                cell.value = value
            
            current_row += 1
            rows_written += 1
        
        # Ajustar largura das colunas
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            
            adjusted_width = min(max_length + 2, 50)  # Máximo 50
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Salvar arquivo
        workbook.save(file_path)
        
        context.log(f"✅ Excel salvo: {rows_written} linhas escritas")
        
        return {
            'file_path': str(file_path),
            'sheet_name': sheet_name,
            'rows_written': rows_written,
            'columns_count': len(first_item) if is_dict_data else len(values),
            'include_header': include_header,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao escrever Excel: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

# ==================== PDF ACTIVITIES ====================

def execute_pdf_read_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para ler texto de PDF
    
    Parâmetros:
    - file_path: Caminho do arquivo PDF
    - pages: Páginas a extrair (ex: "1-3" ou "all")
    - method: Método de extração (pypdf2, pdfplumber)
    - variable_name: Nome da variável para texto
    """
    
    if not PDF_AVAILABLE:
        raise RuntimeError("Bibliotecas PDF não disponíveis")
    
    file_path = parameters.get('file_path', '')
    pages = parameters.get('pages', 'all')
    method = parameters.get('method', 'pdfplumber')
    variable_name = parameters.get('variable_name', 'pdf_text')
    
    if not file_path:
        raise ValueError("Caminho do arquivo PDF é obrigatório")
    
    # Resolver variáveis
    if isinstance(file_path, str) and '${' in file_path:
        file_path = context.resolve_variable_references(file_path)
    
    context.log(f"📄 Lendo PDF: {file_path}")
    
    try:
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo PDF não encontrado: {file_path}")
        
        extracted_text = ""
        pages_processed = 0
        
        if method == 'pdfplumber':
            # Usando pdfplumber (melhor para texto estruturado)
            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)
                context.log(f"📋 Total de páginas: {total_pages}")
                
                # Determinar páginas a processar
                if pages == 'all':
                    pages_to_process = range(total_pages)
                else:
                    # Parse de intervalo (ex: "1-3")
                    if '-' in pages:
                        start, end = pages.split('-')
                        pages_to_process = range(int(start) - 1, min(int(end), total_pages))
                    else:
                        page_num = int(pages) - 1
                        pages_to_process = [page_num] if page_num < total_pages else []
                
                # Extrair texto
                for page_idx in pages_to_process:
                    page = pdf.pages[page_idx]
                    page_text = page.extract_text()
                    
                    if page_text:
                        extracted_text += f"\n--- Página {page_idx + 1} ---\n"
                        extracted_text += page_text + "\n"
                    
                    pages_processed += 1
        
        else:
            # Usando PyPDF2 (fallback)
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                total_pages = len(pdf_reader.pages)
                context.log(f"📋 Total de páginas: {total_pages}")
                
                # Determinar páginas a processar
                if pages == 'all':
                    pages_to_process = range(total_pages)
                else:
                    if '-' in pages:
                        start, end = pages.split('-')
                        pages_to_process = range(int(start) - 1, min(int(end), total_pages))
                    else:
                        page_num = int(pages) - 1
                        pages_to_process = [page_num] if page_num < total_pages else []
                
                # Extrair texto
                for page_idx in pages_to_process:
                    page = pdf_reader.pages[page_idx]
                    page_text = page.extract_text()
                    
                    if page_text:
                        extracted_text += f"\n--- Página {page_idx + 1} ---\n"
                        extracted_text += page_text + "\n"
                    
                    pages_processed += 1
        
        # Estatísticas
        text_length = len(extracted_text)
        lines_count = len(extracted_text.splitlines())
        words_count = len(extracted_text.split())
        
        context.log(f"📝 Texto extraído: {text_length} caracteres, {words_count} palavras, {lines_count} linhas")
        
        # Armazenar texto
        context.set_variable(variable_name, extracted_text)
        
        return {
            'file_path': str(file_path),
            'pages_processed': pages_processed,
            'text_length': text_length,
            'words_count': words_count,
            'lines_count': lines_count,
            'method': method,
            'variable_name': variable_name,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao ler PDF: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_pdf_create_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para criar PDF simples
    
    Parâmetros:
    - file_path: Caminho do arquivo PDF a criar
    - content: Texto a incluir no PDF
    - title: Título do documento
    - author: Autor do documento
    """
    
    if not PDF_AVAILABLE:
        raise RuntimeError("Bibliotecas PDF não disponíveis")
    
    file_path = parameters.get('file_path', '')
    content = parameters.get('content', '')
    title = parameters.get('title', 'Documento RPA Studio')
    author = parameters.get('author', 'RPA Studio')
    
    if not file_path:
        raise ValueError("Caminho do arquivo PDF é obrigatório")
    
    # Resolver variáveis
    if isinstance(file_path, str) and '${' in file_path:
        file_path = context.resolve_variable_references(file_path)
    
    if isinstance(content, str) and '${' in content:
        content = context.resolve_variable_references(content)
    
    context.log(f"📄 Criando PDF: {file_path}")
    
    try:
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Criar PDF com reportlab
        c = canvas.Canvas(str(file_path), pagesize=letter)
        
        # Metadados
        c.setTitle(title)
        c.setAuthor(author)
        c.setCreator("RPA Studio")
        
        # Configurações
        width, height = letter
        margin = 50
        line_height = 14
        max_chars_per_line = 80
        
        # Título
        c.setFont("Helvetica-Bold", 16)
        c.drawString(margin, height - margin, title)
        
        # Linha horizontal
        c.line(margin, height - margin - 20, width - margin, height - margin - 20)
        
        # Conteúdo
        c.setFont("Helvetica", 10)
        
        # Quebrar texto em linhas
        lines = []
        for paragraph in content.split('\n'):
            if len(paragraph) <= max_chars_per_line:
                lines.append(paragraph)
            else:
                # Quebrar linhas longas
                words = paragraph.split(' ')
                current_line = ""
                for word in words:
                    if len(current_line + word) <= max_chars_per_line:
                        current_line += word + " "
                    else:
                        if current_line:
                            lines.append(current_line.strip())
                        current_line = word + " "
                if current_line:
                    lines.append(current_line.strip())
        
        # Escrever linhas
        y_position = height - margin - 50
        page_number = 1
        
        for line in lines:
            if y_position < margin + 50:  # Nova página
                c.showPage()
                page_number += 1
                y_position = height - margin
                c.setFont("Helvetica", 10)
            
            c.drawString(margin, y_position, line)
            y_position -= line_height
        
        # Rodapé com número da página
        for page in range(1, page_number + 1):
            if page > 1:
                c.showPage()
            c.setFont("Helvetica", 8)
            footer_text = f"Página {page} - Gerado pelo RPA Studio em {datetime.now().strftime('%d/%m/%Y %H:%M')}"
            c.drawString(margin, 30, footer_text)
        
        # Salvar PDF
        c.save()
        
        # Estatísticas
        file_stats = file_path.stat()
        lines_count = len(lines)
        words_count = len(content.split())
        
        context.log(f"✅ PDF criado: {lines_count} linhas, {words_count} palavras")
        context.log(f"📊 Arquivo: {file_stats.st_size} bytes")
        
        return {
            'file_path': str(file_path),
            'title': title,
            'lines_count': lines_count,
            'words_count': words_count,
            'file_size': file_stats.st_size,
            'pages': page_number,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao criar PDF: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

# ==================== UTILITY FUNCTIONS ====================

def execute_copy_file_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para copiar arquivo
    
    Parâmetros:
    - source_path: Caminho do arquivo origem
    - dest_path: Caminho do arquivo destino
    - overwrite: Sobrescrever se existir
    """
    
    source_path = parameters.get('source_path', '')
    dest_path = parameters.get('dest_path', '')
    overwrite = parameters.get('overwrite', False)
    
    if not source_path or not dest_path:
        raise ValueError("Caminhos de origem e destino são obrigatórios")
    
    # Resolver variáveis
    if isinstance(source_path, str) and '${' in source_path:
        source_path = context.resolve_variable_references(source_path)
    
    if isinstance(dest_path, str) and '${' in dest_path:
        dest_path = context.resolve_variable_references(dest_path)
    
    context.log(f"📋 Copiando arquivo: {source_path} → {dest_path}")
    
    try:
        source_path = Path(source_path)
        dest_path = Path(dest_path)
        
        # Verificar se origem existe
        if not source_path.exists():
            raise FileNotFoundError(f"Arquivo origem não encontrado: {source_path}")
        
        # Verificar se destino existe
        if dest_path.exists() and not overwrite:
            raise FileExistsError(f"Arquivo destino já existe: {dest_path}")
        
        # Criar diretório destino se necessário
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Copiar arquivo
        shutil.copy2(source_path, dest_path)
        
        # Verificar resultado
        if dest_path.exists():
            source_size = source_path.stat().st_size
            dest_size = dest_path.stat().st_size
            
            context.log(f"✅ Arquivo copiado: {dest_size} bytes")
            
            if source_size != dest_size:
                context.log("⚠️ Tamanhos diferentes - possível erro na cópia", "WARNING")
        
        return {
            'source_path': str(source_path),
            'dest_path': str(dest_path),
            'file_size': dest_size,
            'overwrite': overwrite,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao copiar arquivo: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_move_file_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para mover/renomear arquivo
    
    Parâmetros:
    - source_path: Caminho do arquivo origem
    - dest_path: Caminho do arquivo destino
    - overwrite: Sobrescrever se existir
    """
    
    source_path = parameters.get('source_path', '')
    dest_path = parameters.get('dest_path', '')
    overwrite = parameters.get('overwrite', False)
    
    if not source_path or not dest_path:
        raise ValueError("Caminhos de origem e destino são obrigatórios")
    
    # Resolver variáveis
    if isinstance(source_path, str) and '${' in source_path:
        source_path = context.resolve_variable_references(source_path)
    
    if isinstance(dest_path, str) and '${' in dest_path:
        dest_path = context.resolve_variable_references(dest_path)
    
    context.log(f"📦 Movendo arquivo: {source_path} → {dest_path}")
    
    try:
        source_path = Path(source_path)
        dest_path = Path(dest_path)
        
        # Verificar se origem existe
        if not source_path.exists():
            raise FileNotFoundError(f"Arquivo origem não encontrado: {source_path}")
        
        # Verificar se destino existe
        if dest_path.exists() and not overwrite:
            raise FileExistsError(f"Arquivo destino já existe: {dest_path}")
        
        # Obter tamanho antes da movimentação
        source_size = source_path.stat().st_size
        
        # Criar diretório destino se necessário
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Mover arquivo
        shutil.move(str(source_path), str(dest_path))
        
        # Verificar resultado
        if dest_path.exists() and not source_path.exists():
            context.log(f"✅ Arquivo movido: {source_size} bytes")
        else:
            context.log("⚠️ Movimento pode não ter sido bem-sucedido", "WARNING")
        
        return {
            'source_path': str(source_path),
            'dest_path': str(dest_path),
            'file_size': source_size,
            'overwrite': overwrite,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao mover arquivo: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

def execute_delete_file_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para deletar arquivo
    
    Parâmetros:
    - file_path: Caminho do arquivo
    - confirm: Confirmação obrigatória
    """
    
    file_path = parameters.get('file_path', '')
    confirm = parameters.get('confirm', False)
    
    if not file_path:
        raise ValueError("Caminho do arquivo é obrigatório")
    
    if not confirm:
        raise ValueError("Confirmação obrigatória para deletar arquivo")
    
    # Resolver variáveis
    if isinstance(file_path, str) and '${' in file_path:
        file_path = context.resolve_variable_references(file_path)
    
    context.log(f"🗑️ Deletando arquivo: {file_path}")
    
    try:
        file_path = Path(file_path)
        
        # Verificar se arquivo existe
        if not file_path.exists():
            context.log(f"⚠️ Arquivo não existe: {file_path}", "WARNING")
            return {'status': 'not_found', 'file_path': str(file_path)}
        
        # Obter informações antes de deletar
        file_size = file_path.stat().st_size
        file_name = file_path.name
        
        # Deletar arquivo
        file_path.unlink()
        
        # Verificar se foi deletado
        if not file_path.exists():
            context.log(f"✅ Arquivo deletado: {file_name} ({file_size} bytes)")
        else:
            raise Exception("Arquivo não foi deletado")
        
        return {
            'file_path': str(file_path),
            'file_name': file_name,
            'file_size': file_size,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao deletar arquivo: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)

# ==================== FILE LISTING ====================

def execute_list_files_activity(context, parameters: Dict[str, Any]):
    """
    Atividade para listar arquivos em diretório
    
    Parâmetros:
    - directory_path: Caminho do diretório
    - pattern: Padrão de arquivos (ex: *.txt)
    - recursive: Buscar recursivamente
    - include_dirs: Incluir diretórios
    - sort_by: Ordenar por (name, size, date)
    - variable_name: Nome da variável para lista
    """
    
    directory_path = parameters.get('directory_path', '')
    pattern = parameters.get('pattern', '*')
    recursive = parameters.get('recursive', False)
    include_dirs = parameters.get('include_dirs', False)
    sort_by = parameters.get('sort_by', 'name')
    variable_name = parameters.get('variable_name', 'file_list')
    
    if not directory_path:
        raise ValueError("Caminho do diretório é obrigatório")
    
    # Resolver variáveis
    if isinstance(directory_path, str) and '${' in directory_path:
        directory_path = context.resolve_variable_references(directory_path)
    
    context.log(f"📂 Listando arquivos: {directory_path}")
    
    try:
        directory_path = Path(directory_path)
        
        if not directory_path.exists():
            raise FileNotFoundError(f"Diretório não encontrado: {directory_path}")
        
        if not directory_path.is_dir():
            raise ValueError(f"Caminho não é um diretório: {directory_path}")
        
        # Listar arquivos
        if recursive:
            files = list(directory_path.rglob(pattern))
        else:
            files = list(directory_path.glob(pattern))
        
        # Filtrar apenas arquivos se necessário
        if not include_dirs:
            files = [f for f in files if f.is_file()]
        
        # Criar lista de informações
        file_list = []
        for file_path in files:
            try:
                stats = file_path.stat()
                file_info = {
                    'name': file_path.name,
                    'path': str(file_path),
                    'size': stats.st_size,
                    'modified': datetime.fromtimestamp(stats.st_mtime).isoformat(),
                    'is_file': file_path.is_file(),
                    'is_dir': file_path.is_dir(),
                    'extension': file_path.suffix.lower()
                }
                file_list.append(file_info)
            except Exception as e:
                context.log(f"⚠️ Erro ao obter info do arquivo {file_path}: {e}", "WARNING")
        
        # Ordenar lista
        if sort_by == 'name':
            file_list.sort(key=lambda x: x['name'].lower())
        elif sort_by == 'size':
            file_list.sort(key=lambda x: x['size'], reverse=True)
        elif sort_by == 'date':
            file_list.sort(key=lambda x: x['modified'], reverse=True)
        
        # Estatísticas
        total_files = len([f for f in file_list if f['is_file']])
        total_dirs = len([f for f in file_list if f['is_dir']])
        total_size = sum(f['size'] for f in file_list if f['is_file'])
        
        context.log(f"📊 Encontrados: {total_files} arquivos, {total_dirs} diretórios")
        context.log(f"📊 Tamanho total: {total_size} bytes")
        
        # Armazenar lista
        context.set_variable(variable_name, file_list)
        
        return {
            'directory_path': str(directory_path),
            'pattern': pattern,
            'recursive': recursive,
            'total_files': total_files,
            'total_dirs': total_dirs,
            'total_size': total_size,
            'variable_name': variable_name,
            'status': 'success'
        }
    
    except Exception as e:
        error_msg = f"Erro ao listar arquivos: {str(e)}"
        context.log(error_msg, "ERROR")
        raise Exception(error_msg)