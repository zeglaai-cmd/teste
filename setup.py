"""
Setup Script - Instalação do RPA Studio
Arquivo: setup.py
"""

from setuptools import setup, find_packages
from pathlib import Path

# Ler README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Ler requirements
requirements = []
try:
    with open('requirements.txt', 'r', encoding='utf-8') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
except FileNotFoundError:
    print("⚠️ requirements.txt não encontrado")

setup(
    # === INFORMAÇÕES BÁSICAS ===
    name="rpa-studio",
    version="1.0.0",
    author="RPA Studio Team",
    author_email="contato@rpa-studio.com",
    description="Plataforma RPA completa e profissional em Python",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/rpa-studio/rpa-studio",
    
    # === PACKAGES ===
    packages=find_packages(),
    include_package_data=True,
    
    # === DEPENDÊNCIAS ===
    python_requires=">=3.9",
    install_requires=requirements,
    
    # === EXTRAS ===
    extras_require={
        'dev': [
            'pytest>=7.4.0',
            'pytest-qt>=4.2.0',
            'black>=23.0.0',
            'flake8>=6.0.0',
            'mypy>=1.5.0',
        ],
        'ai': [
            'openai>=1.0.0',
            'anthropic>=0.5.0',
            'langchain>=0.0.300',
            'transformers>=4.35.0',
        ],
        'ocr': [
            'pytesseract>=0.3.10',
            'opencv-python>=4.8.0',
        ],
        'full': [
            'openai>=1.0.0',
            'anthropic>=0.5.0',
            'pytesseract>=0.3.10',
            'opencv-python>=4.8.0',
        ]
    },
    
    # === CLASSIFICAÇÃO ===
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Office/Business :: Office Suites",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
        "Operating System :: MacOS",
        "Environment :: Win32 (MS Windows)",
        "Environment :: X11 Applications :: Qt",
    ],
    
    # === KEYWORDS ===
    keywords="rpa automation workflow gui desktop pyside6 selenium ai chatgpt",
    
    # === ENTRY POINTS ===
    entry_points={
        'console_scripts': [
            'rpa-studio=src.app.app:main',
            'rpa-studio-cli=src.cli.cli:main',
        ],
        'gui_scripts': [
            'rpa-studio-gui=src.app.app:main',
        ]
    },
    
    # === ARQUIVOS DE DADOS ===
    package_data={
        'src': [
            'ui/themes/*.qss',
            'ui/resources/icons/*.png',
            'ui/resources/images/*.png',
            'ui/resources/ui_files/*.ui',
        ],
        '': [
            'README.md',
            'LICENSE',
            'requirements.txt',
        ]
    },
    
    # === METADADOS ADICIONAIS ===
    project_urls={
        'Homepage': 'https://rpa-studio.com',
        'Documentation': 'https://docs.rpa-studio.com',
        'Repository': 'https://github.com/rpa-studio/rpa-studio',
        'Bug Tracker': 'https://github.com/rpa-studio/rpa-studio/issues',
        'Funding': 'https://github.com/sponsors/rpa-studio',
        'Community': 'https://discord.gg/rpa-studio',
    },
    
    # === CONFIGURAÇÕES ESPECIAIS ===
    zip_safe=False,  # Necessário para PySide6
    
    # === LICENÇA ===
    license="MIT",
    license_files=("LICENSE",),
)