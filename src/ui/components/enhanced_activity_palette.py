"""
Enhanced Activity Palette - Paleta com atividades de controle de fluxo e coordenadas
Arquivo: src/ui/components/enhanced_activity_palette.py  
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import logging
from typing import Dict, List

from src.core.models import ActivityType

class EnhancedActivityPalette(QScrollArea):
    """Paleta de atividades melhorada com controle de fluxo e coordenadas"""
    
    activity_dragged = Signal(str, QMimeData)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("enhanced_activity_palette")
        self.logger.info("🎨 Enhanced Activity Palette inicializando...")
        
        self.setup_ui()
        
        self.logger.info("✅ Enhanced Activity Palette inicializado")
    
    def setup_ui(self):
        """Configurar interface"""
        
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setMinimumWidth(280)
        self.setMaximumWidth(350)
        
        # Widget principal
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(12)
        
        # Busca
        search_widget = self.create_search_widget()
        main_layout.addWidget(search_widget)
        
        # Categorias de atividades
        categories = self.get_activity_categories()
        
        for category_name, activities in categories.items():
            category_widget = self.create_category_widget(category_name, activities)
            main_layout.addWidget(category_widget)
        
        main_layout.addStretch()
        self.setWidget(main_widget)
    
    def create_search_widget(self):
        """Criar widget de busca"""
        
        search_widget = QWidget()
        search_layout = QVBoxLayout(search_widget)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.setSpacing(4)
        
        # Campo de busca
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("🔍 Buscar atividades...")
        self.search_edit.textChanged.connect(self.filter_activities)
        self.search_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px 12px;
                border: 2px solid #4c4c4c;
                border-radius: 6px;
                background-color: #3c3c3c;
                color: #ffffff;
                font-size: 12px;
            }
            QLineEdit:focus {
                border-color: #4a90e2;
            }
        """)
        search_layout.addWidget(self.search_edit)
        
        return search_widget
    
    def get_activity_categories(self) -> Dict[str, List[Dict]]:
        """Obter categorias de atividades melhoradas"""
        
        return {
            "🎯 Controle de Fluxo": [
                {
                    'type': 'start',
                    'name': '🟢 Início', 
                    'description': 'Ponto de início do workflow',
                    'icon': '🟢',
                    'color': '#28a745'
                },
                {
                    'type': 'end',
                    'name': '🔴 Fim',
                    'description': 'Ponto de fim do workflow', 
                    'icon': '🔴',
                    'color': '#dc3545'
                },
                {
                    'type': 'decision',
                    'name': '💎 Decisão',
                    'description': 'Ponto de decisão condicional',
                    'icon': '💎', 
                    'color': '#ffc107'
                },
                {
                    'type': 'parallel_start',
                    'name': '🔀 Início Paralelo',
                    'description': 'Início de execução paralela',
                    'icon': '🔀',
                    'color': '#17a2b8'
                },
                {
                    'type': 'parallel_end',
                    'name': '🔄 Fim Paralelo', 
                    'description': 'Fim de execução paralela',
                    'icon': '🔄',
                    'color': '#17a2b8'
                }
            ],
            
            "🖱️ UI com Coordenadas": [
                {
                    'type': 'ui_click_coords',
                    'name': '🖱️ Clique (X,Y)',
                    'description': 'Clique em coordenadas específicas',
                    'icon': '🖱️',
                    'color': '#6f42c1'
                },
                {
                    'type': 'ui_double_click_coords',
                    'name': '🖱️ Duplo Clique (X,Y)',
                    'description': 'Duplo clique em coordenadas',
                    'icon': '🖱️',
                    'color': '#6f42c1'
                },
                {
                    'type': 'ui_right_click_coords', 
                    'name': '🖱️ Clique Direito (X,Y)',
                    'description': 'Clique direito em coordenadas',
                    'icon': '🖱️',
                    'color': '#6f42c1'
                }
            ],
            
            "📝 Básicas": [
                {
                    'type': 'log_message',
                    'name': '📝 Log Message',
                    'description': 'Registrar mensagem no log',
                    'icon': '📝',
                    'color': '#4a90e2'
                },
                {
                    'type': 'delay',
                    'name': '⏱️ Delay',
                    'description': 'Pausar execução por tempo determinado',
                    'icon': '⏱️',
                    'color': '#6c757d'
                },
                {
                    'type': 'set_variable',
                    'name': '📊 Set Variable',
                    'description': 'Definir valor de variável',
                    'icon': '📊',
                    'color': '#28a745'
                }
            ],
            
            "🖥️ Interface de Usuário": [
                {
                    'type': 'ui_click',
                    'name': '🖱️ UI Click',
                    'description': 'Clique em elemento da interface',
                    'icon': '🖱️',
                    'color': '#17a2b8'
                },
                {
                    'type': 'ui_type',
                    'name': '⌨️ UI Type',
                    'description': 'Digitar texto em campo',
                    'icon': '⌨️',
                    'color': '#17a2b8'
                },
                {
                    'type': 'ui_get_text',
                    'name': '📄 UI Get Text',
                    'description': 'Obter texto de elemento',
                    'icon': '📄',
                    'color': '#17a2b8'
                }
            ],
            
            "🌐 Web": [
                {
                    'type': 'web_navigate',
                    'name': '🌐 Web Navigate',
                    'description': 'Navegar para URL',
                    'icon': '🌐',
                    'color': '#fd7e14'
                },
                {
                    'type': 'web_click',
                    'name': '🖱️ Web Click',
                    'description': 'Clique em elemento web',
                    'icon': '🖱️',
                    'color': '#fd7e14'
                },
                {
                    'type': 'web_form_fill',
                    'name': '📝 Web Form Fill',
                    'description': 'Preencher formulário web',
                    'icon': '📝',
                    'color': '#fd7e14'
                }
            ],
            
            "📁 Arquivos": [
                {
                    'type': 'read_file',
                    'name': '📂 Read File',
                    'description': 'Ler conteúdo de arquivo',
                    'icon': '📂',
                    'color': '#6610f2'
                },
                {
                    'type': 'write_file',
                    'name': '💾 Write File',
                    'description': 'Escrever conteúdo em arquivo',
                    'icon': '💾',
                    'color': '#6610f2'
                },
                {
                    'type': 'file_exists',
                    'name': '📋 File Exists',
                    'description': 'Verificar se arquivo existe',
                    'icon': '📋',
                    'color': '#6610f2'
                }
            ],
            
            "🤖 Inteligência Artificial": [
                {
                    'type': 'ai_chat',
                    'name': '🤖 AI Chat',
                    'description': 'Conversar com IA',
                    'icon': '🤖',
                    'color': '#e83e8c'
                },
                {
                    'type': 'ai_analyze_image',
                    'name': '👁️ AI Analyze Image',
                    'description': 'Analisar imagem com IA',
                    'icon': '👁️',
                    'color': '#e83e8c'
                },
                {
                    'type': 'ai_text_to_speech',
                    'name': '🔊 AI Text to Speech',
                    'description': 'Converter texto em fala',
                    'icon': '🔊',
                    'color': '#e83e8c'
                }
            ]
        }
    
    def create_category_widget(self, category_name: str, activities: List[Dict]):
        """Criar widget de categoria"""
        
        category_widget = QFrame()
        category_widget.setObjectName("categoryFrame")
        category_widget.setFrameStyle(QFrame.StyledPanel)
        
        category_layout = QVBoxLayout(category_widget)
        category_layout.setContentsMargins(8, 8, 8, 8)
        category_layout.setSpacing(4)
        
        # Cabeçalho da categoria
        header = QLabel(category_name)
        header.setStyleSheet("""
            QLabel {
                font-weight: bold;
                font-size: 12px;
                color: #4a90e2;
                padding: 6px 8px;
                background-color: rgba(74, 144, 226, 0.1);
                border-radius: 4px;
                border: 1px solid rgba(74, 144, 226, 0.3);
            }
        """)
        category_layout.addWidget(header)
        
        # Container para atividades
        activities_container = QWidget()
        activities_layout = QVBoxLayout(activities_container)
        activities_layout.setContentsMargins(0, 0, 0, 0)
        activities_layout.setSpacing(2)
        
        # Criar botões de atividades
        for activity in activities:
            activity_btn = self.create_activity_button(activity)
            activities_layout.addWidget(activity_btn)
        
        category_layout.addWidget(activities_container)
        
        # Aplicar estilo à categoria
        category_widget.setStyleSheet("""
            QFrame#categoryFrame {
                background-color: rgba(60, 60, 60, 0.3);
                border: 1px solid #4c4c4c;
                border-radius: 6px;
                margin-bottom: 4px;
            }
        """)
        
        return category_widget
    
    def create_activity_button(self, activity: Dict):
        """Criar botão de atividade"""
        
        btn = QPushButton()
        btn.setFixedHeight(40)
        btn.setCursor(Qt.PointingHandCursor)
        
        # Layout horizontal para ícone e texto
        layout = QHBoxLayout(btn)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)
        
        # Ícone
        icon_label = QLabel(activity['icon'])
        icon_label.setStyleSheet("font-size: 16px;")
        icon_label.setFixedSize(20, 20)
        layout.addWidget(icon_label)
        
        # Texto
        text_widget = QWidget()
        text_layout = QVBoxLayout(text_widget)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(0)
        
        name_label = QLabel(activity['name'].replace(activity['icon'] + ' ', ''))
        name_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                font-size: 11px;
                color: #ffffff;
            }
        """)
        text_layout.addWidget(name_label)
        
        desc_label = QLabel(activity['description'])
        desc_label.setStyleSheet("""
            QLabel {
                font-size: 9px;
                color: #cccccc;
            }
        """)
        desc_label.setWordWrap(True)
        text_layout.addWidget(desc_label)
        
        layout.addWidget(text_widget, 1)
        
        # Estilo do botão
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: rgba({self.hex_to_rgb(activity['color'])}, 0.2);
                border: 1px solid rgba({self.hex_to_rgb(activity['color'])}, 0.5);
                border-radius: 6px;
                text-align: left;
                padding: 4px;
            }}
            QPushButton:hover {{
                background-color: rgba({self.hex_to_rgb(activity['color'])}, 0.3);
                border: 1px solid {activity['color']};
            }}
            QPushButton:pressed {{
                background-color: rgba({self.hex_to_rgb(activity['color'])}, 0.4);
            }}
        """)
        
        # Conectar clique
        btn.clicked.connect(lambda checked, t=activity['type']: self.handle_activity_click(t))
        
        # Configurar drag
        btn.setProperty('activity_type', activity['type'])
        btn.mousePressEvent = lambda event, btn=btn: self.start_drag(event, btn)
        
        # Tooltip
        btn.setToolTip(f"{activity['name']}\n{activity['description']}")
        
        return btn
    
    def hex_to_rgb(self, hex_color: str) -> str:
        """Converter cor hex para RGB"""
        
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        return f"{rgb[0]}, {rgb[1]}, {rgb[2]}"
    
    def handle_activity_click(self, activity_type: str):
        """Tratar clique em atividade"""
        
        self.logger.info(f"🖱️ Atividade clicada: {activity_type}")
        
        # Criar mime data para simular drag
        mime_data = QMimeData()
        mime_data.setText(activity_type)
        
        # Emitir sinal
        self.activity_dragged.emit(activity_type, mime_data)
    
    def start_drag(self, event: QMouseEvent, button: QPushButton):
        """Iniciar drag da atividade"""
        
        if event.button() == Qt.LeftButton:
            activity_type = button.property('activity_type')
            
            # Criar drag
            drag = QDrag(button)
            mime_data = QMimeData()
            mime_data.setText(activity_type)
            mime_data.setData("application/x-activity-type", activity_type.encode())
            drag.setMimeData(mime_data)
            
            # Pixmap do drag
            pixmap = button.grab()
            painter = QPainter(pixmap)
            painter.setCompositionMode(QPainter.CompositionMode_DestinationIn)
            painter.fillRect(pixmap.rect(), QColor(0, 0, 0, 150))
            painter.end()
            
            drag.setPixmap(pixmap)
            drag.setHotSpot(event.position().toPoint())
            
            # Executar drag
            self.logger.debug(f"🎯 Iniciando drag: {activity_type}")
            drag.exec(Qt.CopyAction)
            
            # Emitir sinal
            self.activity_dragged.emit(activity_type, mime_data)
    
    def filter_activities(self, search_text: str):
        """Filtrar atividades por texto de busca"""
        
        search_text = search_text.lower()
        
        # Percorrer todas as categorias
        main_widget = self.widget()
        
        for i in range(main_widget.layout().count()):
            item = main_widget.layout().itemAt(i)
            
            if item and item.widget() and hasattr(item.widget(), 'objectName'):
                widget = item.widget()
                
                if widget.objectName() == "categoryFrame":
                    # É uma categoria
                    category_visible = False
                    
                    # Verificar atividades da categoria
                    for j in range(widget.layout().count()):
                        category_item = widget.layout().itemAt(j)
                        
                        if category_item and category_item.widget():
                            category_child = category_item.widget()
                            
                            # Se é o container de atividades
                            if hasattr(category_child, 'layout') and category_child.layout():
                                for k in range(category_child.layout().count()):
                                    activity_item = category_child.layout().itemAt(k)
                                    
                                    if activity_item and activity_item.widget():
                                        activity_btn = activity_item.widget()
                                        
                                        if isinstance(activity_btn, QPushButton):
                                            # Verificar se o texto está no tooltip
                                            tooltip = activity_btn.toolTip().lower()
                                            
                                            if search_text in tooltip or not search_text:
                                                activity_btn.setVisible(True)
                                                category_visible = True
                                            else:
                                                activity_btn.setVisible(False)
                    
                    # Mostrar/ocultar categoria baseado na visibilidade das atividades
                    widget.setVisible(category_visible or not search_text)