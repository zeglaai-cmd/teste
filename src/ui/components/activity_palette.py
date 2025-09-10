"""
Activity Palette - Corrigido com tipos atualizados
Arquivo: src/ui/components/activity_palette.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import logging
from typing import Dict, List

from src.core.models import ActivityType, get_activity_info

class ActivityButton(QPushButton):
    """Botão de atividade com drag and drop"""
    
    def __init__(self, activity_type: ActivityType, parent=None):
        super().__init__(parent)
        
        self.activity_type = activity_type
        self.activity_info = get_activity_info(activity_type)
        
        # Configurar aparência
        self.setup_ui()
        
        # Configurar drag
        self.setAttribute(Qt.WA_DeleteOnClose)
    
    def setup_ui(self):
        """Configurar interface do botão"""
        
        # Texto do botão
        icon = self.activity_info.get('icon', '⚙️')
        name = self.activity_info.get('name', self.activity_type.value)
        self.setText(f"{icon} {name}")
        
        # Tooltip
        description = self.activity_info.get('description', '')
        category = self.activity_info.get('category', '')
        required_params = self.activity_info.get('required_params', [])
        
        tooltip = f"<b>{name}</b><br/>"
        tooltip += f"<i>{description}</i><br/>"
        tooltip += f"<small>Categoria: {category}</small>"
        
        if required_params:
            tooltip += f"<br/><small>Parâmetros: {', '.join(required_params)}</small>"
        
        self.setToolTip(tooltip)
        
        # Estilo baseado na cor
        color = self.activity_info.get('color', '#4a90e2')
        
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                border: 1px solid {self._darken_color(color)};
                border-radius: 6px;
                padding: 8px;
                margin: 2px;
                text-align: left;
                color: white;
                font-weight: 500;
                min-height: 20px;
            }}
            QPushButton:hover {{
                background-color: {self._lighten_color(color)};
                border-width: 2px;
            }}
            QPushButton:pressed {{
                background-color: {self._darken_color(color)};
            }}
        """)
    
    def _darken_color(self, color_hex: str, factor: float = 0.8) -> str:
        """Escurecer cor"""
        try:
            color = QColor(color_hex)
            h, s, v, a = color.getHsv()
            color.setHsv(h, s, int(v * factor), a)
            return color.name()
        except:
            return color_hex
    
    def _lighten_color(self, color_hex: str, factor: float = 1.2) -> str:
        """Clarear cor"""
        try:
            color = QColor(color_hex)
            h, s, v, a = color.getHsv()
            color.setHsv(h, s, min(255, int(v * factor)), a)
            return color.name()
        except:
            return color_hex
    
    def mousePressEvent(self, event):
        """Iniciar drag and drop"""
        if event.button() == Qt.LeftButton:
            self.drag_start_position = event.pos()
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Executar drag and drop"""
        if not (event.buttons() & Qt.LeftButton):
            return
        
        if not hasattr(self, 'drag_start_position'):
            return
        
        if ((event.pos() - self.drag_start_position).manhattanLength() < 
            QApplication.startDragDistance()):
            return
        
        # Criar drag
        drag = QDrag(self)
        mime_data = QMimeData()
        
        # Dados da atividade - USAR ENUM VALUE
        mime_data.setText(self.activity_type.value)
        mime_data.setData("application/x-activity-type", self.activity_type.value.encode())
        
        drag.setMimeData(mime_data)
        
        # Pixmap para drag
        pixmap = QPixmap(100, 30)
        pixmap.fill(QColor(self.activity_info.get('color', '#4a90e2')))
        
        painter = QPainter(pixmap)
        painter.setPen(Qt.white)
        painter.setFont(self.font())
        painter.drawText(pixmap.rect(), Qt.AlignCenter, self.activity_info.get('name', ''))
        painter.end()
        
        drag.setPixmap(pixmap)
        
        # Executar drag
        drop_action = drag.exec(Qt.CopyAction)

class CategoryWidget(QWidget):
    """Widget de categoria de atividades"""
    
    def __init__(self, category_name: str, activities: List[ActivityType], parent=None):
        super().__init__(parent)
        
        self.category_name = category_name
        self.activities = activities
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configurar interface"""
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        
        # Header da categoria
        header = QPushButton(f"📁 {self.category_name}")
        header.setObjectName("categoryHeader")
        header.setCheckable(True)
        header.setChecked(True)
        header.toggled.connect(self.toggle_visibility)
        
        header.setStyleSheet("""
            QPushButton#categoryHeader {
                background-color: #4a90e2;
                border: 1px solid #357abd;
                border-radius: 4px;
                padding: 8px;
                margin: 2px 0;
                text-align: left;
                font-weight: bold;
                color: white;
            }
            QPushButton#categoryHeader:hover {
                background-color: #5ba0f2;
            }
            QPushButton#categoryHeader:checked {
                background-color: #357abd;
            }
        """)
        
        layout.addWidget(header)
        
        # Container das atividades
        self.activities_container = QWidget()
        activities_layout = QVBoxLayout(self.activities_container)
        activities_layout.setContentsMargins(8, 0, 0, 0)
        activities_layout.setSpacing(2)
        
        # Adicionar botões das atividades
        for activity_type in self.activities:
            button = ActivityButton(activity_type)
            activities_layout.addWidget(button)
        
        layout.addWidget(self.activities_container)
    
    def toggle_visibility(self, visible: bool):
        """Alternar visibilidade das atividades"""
        self.activities_container.setVisible(visible)

class ActivityPalette(QScrollArea):
    """Paleta de atividades com categorias"""
    
    # Sinal emitido quando atividade é arrastada
    activity_dragged = Signal(str, QMimeData)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.logger = logging.getLogger("activity_palette")
        
        self.setup_ui()
        self.populate_activities()
        
        self.logger.info("🎨 Activity Palette inicializado")
    
    def setup_ui(self):
        """Configurar interface"""
        
        # Configurações da scroll area
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # Widget principal
        self.main_widget = QWidget()
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(4, 4, 4, 4)
        self.main_layout.setSpacing(4)
        
        self.setWidget(self.main_widget)
        
        # Barra de busca
        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(0, 0, 0, 8)
        
        search_label = QLabel("🔍")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar atividades...")
        self.search_input.textChanged.connect(self.filter_activities)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        
        self.main_layout.addLayout(search_layout)
    
    def populate_activities(self):
        """Popular atividades por categoria"""
        
        # Organizar atividades por categoria
        categories = self.organize_by_category()
        
        # Criar widgets de categoria
        for category_name, activities in categories.items():
            if activities:  # Só adicionar se tem atividades
                category_widget = CategoryWidget(category_name, activities)
                self.main_layout.addWidget(category_widget)
        
        # Espaçador
        self.main_layout.addStretch()
    
    def organize_by_category(self) -> Dict[str, List[ActivityType]]:
        """Organizar atividades por categoria"""
        
        categories = {}
        
        for activity_type in ActivityType:
            try:
                activity_info = get_activity_info(activity_type)
                category = activity_info.get('category', 'Other')
                
                if category not in categories:
                    categories[category] = []
                
                categories[category].append(activity_type)
                
            except Exception as e:
                self.logger.warning(f"⚠️ Erro ao processar atividade {activity_type}: {e}")
                continue
        
        # Ordenar categorias e atividades
        sorted_categories = {}
        category_order = [
            'Basic',
            'UI Automation', 
            'Web Automation',
            'File Handling',
            'AI Integration',
            'Flow Control',
            'Database',
            'HTTP',
            'Queue Operations',
            'Other'
        ]
        
        # Adicionar categorias na ordem definida
        for category in category_order:
            if category in categories:
                sorted_categories[category] = sorted(categories[category], 
                                                   key=lambda x: get_activity_info(x).get('name', x.value))
                del categories[category]
        
        # Adicionar categorias restantes
        for category, activities in sorted(categories.items()):
            sorted_categories[category] = sorted(activities,
                                               key=lambda x: get_activity_info(x).get('name', x.value))
        
        return sorted_categories
    
    def filter_activities(self, search_text: str):
        """Filtrar atividades por texto de busca"""
        
        search_text = search_text.lower().strip()
        
        # Se busca vazia, mostrar tudo
        if not search_text:
            self.show_all_activities()
            return
        
        # Esconder/mostrar atividades baseado na busca
        for i in range(self.main_layout.count()):
            widget = self.main_layout.itemAt(i).widget()
            
            if isinstance(widget, CategoryWidget):
                category_visible = False
                
                # Verificar se nome da categoria coincide
                if search_text in widget.category_name.lower():
                    category_visible = True
                    widget.show()
                    continue
                
                # Verificar atividades da categoria
                activities_container = widget.activities_container
                activities_layout = activities_container.layout()
                
                for j in range(activities_layout.count()):
                    activity_widget = activities_layout.itemAt(j).widget()
                    
                    if isinstance(activity_widget, ActivityButton):
                        activity_name = activity_widget.activity_info.get('name', '').lower()
                        activity_desc = activity_widget.activity_info.get('description', '').lower()
                        
                        # Verificar se coincide com busca
                        if (search_text in activity_name or 
                            search_text in activity_desc or 
                            search_text in activity_widget.activity_type.value.lower()):
                            activity_widget.show()
                            category_visible = True
                        else:
                            activity_widget.hide()
                
                # Mostrar/esconder categoria baseado na visibilidade das atividades
                if category_visible:
                    widget.show()
                    # Expandir categoria se há busca
                    header_button = widget.findChild(QPushButton, "categoryHeader")
                    if header_button:
                        header_button.setChecked(True)
                else:
                    widget.hide()
    
    def show_all_activities(self):
        """Mostrar todas as atividades"""
        
        for i in range(self.main_layout.count()):
            widget = self.main_layout.itemAt(i).widget()
            
            if isinstance(widget, CategoryWidget):
                widget.show()
                
                # Mostrar todas as atividades
                activities_container = widget.activities_container
                activities_layout = activities_container.layout()
                
                for j in range(activities_layout.count()):
                    activity_widget = activities_layout.itemAt(j).widget()
                    if activity_widget:
                        activity_widget.show()
    
    def get_activity_count(self) -> int:
        """Obter número total de atividades"""
        return len(ActivityType)
    
    def get_category_count(self) -> int:
        """Obter número de categorias"""
        categories = set()
        for activity_type in ActivityType:
            activity_info = get_activity_info(activity_type)
            categories.add(activity_info.get('category', 'Other'))
        return len(categories)