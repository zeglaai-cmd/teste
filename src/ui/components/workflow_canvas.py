"""
Workflow Canvas - Canvas completo com QGraphicsView
Arquivo: src/ui/components/workflow_canvas.py
"""

from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
import logging
import math
from typing import Dict, List, Optional, Any, Tuple

from src.core.models import Workflow, Activity, Connection, ActivityType, get_activity_info

class ActivityItem(QGraphicsRectItem):
    """Item gráfico representando uma atividade no workflow"""
    
    def __init__(self, activity: Activity, parent=None):
        super().__init__(parent)
        
        self.activity = activity
        self.logger = logging.getLogger("activity_item")
        
        # Configurações visuais
        self.width = 120
        self.height = 60
        self.setRect(0, 0, self.width, self.height)
        
        # Configurações de interação
        self.setFlags(
            QGraphicsItem.ItemIsMovable |
            QGraphicsItem.ItemIsSelectable |
            QGraphicsItem.ItemSendsGeometryChanges |
            QGraphicsItem.ItemIsFocusable
        )
        
        # Posição inicial
        self.setPos(activity.position['x'], activity.position['y'])
        
        # Componentes visuais
        self.text_item = None
        self.icon_item = None
        self.status_indicator = None
        
        self.setup_appearance()
        self.setup_text()
        self.setup_status_indicator()
        
        self.logger.debug(f"📦 ActivityItem criado: {activity.name}")
    
    def setup_appearance(self):
        """Configurar aparência visual baseada no tipo de atividade"""
        
        activity_info = get_activity_info(self.activity.type)
        base_color = QColor(activity_info.get('color', '#4a90e2'))
        
        # Definir cores baseado no status
        if self.activity.status.value == 'running':
            color = QColor('#f0ad4e')  # Amarelo para executando
        elif self.activity.status.value == 'completed':
            color = QColor('#5cb85c')  # Verde para concluído
        elif self.activity.status.value == 'failed':
            color = QColor('#d9534f')  # Vermelho para falha
        else:
            color = base_color  # Cor padrão do tipo
        
        # Brush principal
        gradient = QLinearGradient(0, 0, 0, self.height)
        gradient.setColorAt(0, color.lighter(120))
        gradient.setColorAt(1, color.darker(110))
        
        brush = QBrush(gradient)
        self.setBrush(brush)
        
        # Pen da borda
        if self.isSelected():
            pen = QPen(QColor('#4a90e2'), 3)
        else:
            pen = QPen(color.darker(130), 2)
        
        pen.setStyle(Qt.SolidLine)
        self.setPen(pen)
        
        # Sombra
        if not self.graphicsEffect():
            shadow = QGraphicsDropShadowEffect()
            shadow.setBlurRadius(10)
            shadow.setOffset(3, 3)
            shadow.setColor(QColor(0, 0, 0, 100))
            self.setGraphicsEffect(shadow)
    
    def setup_text(self):
        """Configurar texto da atividade"""
        
        # Remover texto anterior se existir
        if self.text_item:
            self.text_item.setParentItem(None)
            self.text_item = None
        
        # Criar novo texto
        self.text_item = QGraphicsTextItem(self)
        
        # Configurar fonte
        font = QFont("Segoe UI", 9)
        font.setBold(True)
        self.text_item.setFont(font)
        
        # Definir texto
        display_text = self.activity.name
        if len(display_text) > 15:
            display_text = display_text[:12] + "..."
        
        self.text_item.setPlainText(display_text)
        self.text_item.setDefaultTextColor(Qt.white)
        
        # Posicionar texto
        text_rect = self.text_item.boundingRect()
        x = (self.width - text_rect.width()) / 2
        y = (self.height - text_rect.height()) / 2 + 5  # Offset para baixo por causa do ícone
        
        self.text_item.setPos(x, y)
        
        # Adicionar ícone
        if self.icon_item:
            self.icon_item.setParentItem(None)
            self.icon_item = None
        
        activity_info = get_activity_info(self.activity.type)
        icon = activity_info.get('icon', '⚙️')
        
        self.icon_item = QGraphicsTextItem(self)
        icon_font = QFont("Segoe UI Emoji", 12)
        self.icon_item.setFont(icon_font)
        self.icon_item.setPlainText(icon)
        self.icon_item.setDefaultTextColor(Qt.white)
        
        # Posicionar ícone
        icon_rect = self.icon_item.boundingRect()
        icon_x = (self.width - icon_rect.width()) / 2
        icon_y = 8
        
        self.icon_item.setPos(icon_x, icon_y)
    
    def setup_status_indicator(self):
        """Configurar indicador de status"""
        
        if self.status_indicator:
            self.status_indicator.setParentItem(None)
            self.status_indicator = None
        
        # Criar indicador de status no canto superior direito
        self.status_indicator = QGraphicsEllipseItem(self)
        self.status_indicator.setRect(self.width - 15, 3, 12, 12)
        
        # Cor baseada no status
        status_colors = {
            'pending': QColor('#6c757d'),
            'running': QColor('#f0ad4e'), 
            'completed': QColor('#5cb85c'),
            'failed': QColor('#d9534f'),
            'skipped': QColor('#17a2b8')
        }
        
        status_color = status_colors.get(self.activity.status.value, QColor('#6c757d'))
        
        self.status_indicator.setBrush(QBrush(status_color))
        self.status_indicator.setPen(QPen(status_color.darker(120), 1))
    
    def itemChange(self, change, value):
        """Tratar mudanças no item"""
        
        if change == QGraphicsItem.ItemPositionHasChanged:
            # Atualizar posição na atividade
            new_pos = self.pos()
            self.activity.position = {'x': new_pos.x(), 'y': new_pos.y()}
            
            # Notificar a scene
            if self.scene():
                self.scene().activity_moved.emit(self.activity.id, new_pos.toPoint())
            
            self.logger.debug(f"📍 Atividade movida: {self.activity.name} para ({new_pos.x():.0f}, {new_pos.y():.0f})")
        
        elif change == QGraphicsItem.ItemSelectedHasChanged:
            # Atualizar aparência quando selecionado/desselecionado
            self.setup_appearance()
            
            if value and self.scene():  # Selecionado
                self.scene().activity_selected.emit(self.activity.id)
        
        return super().itemChange(change, value)
    
    def update_activity(self, activity: Activity):
        """Atualizar dados da atividade"""
        
        self.activity = activity
        self.setup_appearance()
        self.setup_text()
        self.setup_status_indicator()
        
        self.logger.debug(f"🔄 ActivityItem atualizado: {activity.name}")
    
    def mousePressEvent(self, event):
        """Tratar clique do mouse"""
        
        if event.button() == Qt.LeftButton:
            self.logger.debug(f"🖱️ Click em atividade: {self.activity.name}")
        
        super().mousePressEvent(event)
    
    def mouseDoubleClickEvent(self, event):
        """Tratar duplo clique"""
        
        if event.button() == Qt.LeftButton:
            self.logger.info(f"🖱️ Duplo click em atividade: {self.activity.name}")
            # Emitir sinal para edição rápida
            if self.scene():
                self.scene().activity_double_clicked.emit(self.activity.id)
        
        super().mouseDoubleClickEvent(event)
    
    def contextMenuEvent(self, event):
        """Menu de contexto"""
        
        menu = QMenu()
        
        # Ações do menu
        edit_action = menu.addAction("✏️ Editar Propriedades")
        duplicate_action = menu.addAction("📋 Duplicar")
        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Deletar")
        
        # Executar menu
        action = menu.exec(event.screenPos())
        
        if action == edit_action:
            if self.scene():
                self.scene().activity_selected.emit(self.activity.id)
        
        elif action == duplicate_action:
            if self.scene():
                self.scene().activity_duplicate.emit(self.activity.id)
        
        elif action == delete_action:
            if self.scene():
                self.scene().activity_delete.emit(self.activity.id)

class ConnectionItem(QGraphicsLineItem):
    """Item gráfico representando uma conexão entre atividades"""
    
    def __init__(self, connection: Connection, source_item: ActivityItem, target_item: ActivityItem, parent=None):
        super().__init__(parent)
        
        self.connection = connection
        self.source_item = source_item
        self.target_item = target_item
        
        # Configurar aparência
        pen = QPen(QColor('#4a90e2'), 2)
        pen.setStyle(Qt.SolidLine)
        self.setPen(pen)
        
        # Seta na ponta
        self.arrow_head = QGraphicsPolygonItem(self)
        arrow_pen = QPen(QColor('#4a90e2'), 2)
        arrow_brush = QBrush(QColor('#4a90e2'))
        self.arrow_head.setPen(arrow_pen)
        self.arrow_head.setBrush(arrow_brush)
        
        self.update_line()
    
    def update_line(self):
        """Atualizar linha de conexão"""
        
        # Pontos de conexão
        source_center = self.source_item.sceneBoundingRect().center()
        target_center = self.target_item.sceneBoundingRect().center()
        
        # Calcular pontos de conexão nas bordas dos retângulos
        source_point = self.get_connection_point(self.source_item, target_center)
        target_point = self.get_connection_point(self.target_item, source_center)
        
        # Definir linha
        self.setLine(QLineF(source_point, target_point))
        
        # Atualizar seta
        self.update_arrow_head(source_point, target_point)
    
    def get_connection_point(self, item: ActivityItem, target: QPointF) -> QPointF:
        """Obter ponto de conexão na borda do item"""
        
        rect = item.sceneBoundingRect()
        center = rect.center()
        
        # Determinar lado da conexão
        dx = target.x() - center.x()
        dy = target.y() - center.y()
        
        # Ponto na borda
        if abs(dx) > abs(dy):
            # Conexão horizontal
            if dx > 0:
                return QPointF(rect.right(), center.y())
            else:
                return QPointF(rect.left(), center.y())
        else:
            # Conexão vertical
            if dy > 0:
                return QPointF(center.x(), rect.bottom())
            else:
                return QPointF(center.x(), rect.top())
    
    def update_arrow_head(self, source: QPointF, target: QPointF):
        """Atualizar seta da conexão"""
        
        # Calcular ângulo
        line = QLineF(source, target)
        angle = math.atan2((target.y() - source.y()), (target.x() - source.x()))
        
        # Pontos da seta
        arrow_length = 10
        arrow_width = 6
        
        arrow_p1 = QPointF(
            target.x() - arrow_length * math.cos(angle - math.pi / 6),
            target.y() - arrow_length * math.sin(angle - math.pi / 6)
        )
        
        arrow_p2 = QPointF(
            target.x() - arrow_length * math.cos(angle + math.pi / 6),
            target.y() - arrow_length * math.sin(angle + math.pi / 6)
        )
        
        # Criar polígono da seta
        arrow_polygon = QPolygonF([target, arrow_p1, arrow_p2])
        self.arrow_head.setPolygon(arrow_polygon)

class WorkflowScene(QGraphicsScene):
    """Scene personalizada para o workflow com grid e funcionalidades avançadas"""
    
    # Sinais
    activity_dropped = Signal(str, QPoint)
    activity_selected = Signal(str)
    activity_moved = Signal(str, QPoint)
    activity_double_clicked = Signal(str)
    activity_duplicate = Signal(str)
    activity_delete = Signal(str)
    connection_created = Signal(str, str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("workflow_scene")
        
        # Dicionários de items
        self.activity_items: Dict[str, ActivityItem] = {}
        self.connection_items: Dict[str, ConnectionItem] = {}
        
        # Configurações
        self.grid_size = 20
        self.show_grid = True
        
        # Configurar scene
        self.setSceneRect(-2000, -2000, 4000, 4000)
        self.setBackgroundBrush(QBrush(QColor('#353535')))
        
        self.logger.info("🎨 WorkflowScene inicializada")
    
    def drawBackground(self, painter: QPainter, rect: QRectF):
        """Desenhar background com grid"""
        
        # Background base
        super().drawBackground(painter, rect)
        
        if not self.show_grid:
            return
        
        # Configurar pen do grid
        grid_pen = QPen(QColor('#4a4a4a'), 1, Qt.DotLine)
        painter.setPen(grid_pen)
        
        # Calcular linhas do grid
        left = int(rect.left()) - (int(rect.left()) % self.grid_size)
        top = int(rect.top()) - (int(rect.top()) % self.grid_size)
        
        # Desenhar linhas verticais
        x = left
        while x < rect.right():
            painter.drawLine(x, rect.top(), x, rect.bottom())
            x += self.grid_size
        
        # Desenhar linhas horizontais
        y = top
        while y < rect.bottom():
            painter.drawLine(rect.left(), y, rect.right(), y)
            y += self.grid_size
    
    def dragEnterEvent(self, event):
        """Aceitar drag de atividades"""
        
        if event.mimeData().hasText() or event.mimeData().hasFormat("application/x-activity-type"):
            event.acceptProposedAction()
            self.logger.debug("🎯 Drag aceito na scene")
        else:
            event.ignore()
    
    def dragMoveEvent(self, event):
        """Mover durante drag"""
        
        if event.mimeData().hasText() or event.mimeData().hasFormat("application/x-activity-type"):
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def dropEvent(self, event):
        """Drop de atividade"""
        
        if event.mimeData().hasText():
            activity_type = event.mimeData().text()
            scene_pos = event.scenePos()
            
            # Snap to grid
            if self.show_grid:
                x = round(scene_pos.x() / self.grid_size) * self.grid_size
                y = round(scene_pos.y() / self.grid_size) * self.grid_size
                position = QPoint(int(x), int(y))
            else:
                position = scene_pos.toPoint()
            
            self.logger.info(f"🎯 Drop na scene: {activity_type} em ({position.x()}, {position.y()})")
            
            # Emitir sinal
            self.activity_dropped.emit(activity_type, position)
            
            event.acceptProposedAction()
        else:
            event.ignore()
    
    def add_activity_item(self, activity: Activity) -> ActivityItem:
        """Adicionar item de atividade à scene"""
        
        item = ActivityItem(activity)
        self.addItem(item)
        self.activity_items[activity.id] = item
        
        self.logger.debug(f"➕ ActivityItem adicionado: {activity.name}")
        
        return item
    
    def remove_activity_item(self, activity_id: str):
        """Remover item de atividade"""
        
        if activity_id in self.activity_items:
            item = self.activity_items[activity_id]
            self.removeItem(item)
            del self.activity_items[activity_id]
            
            self.logger.debug(f"➖ ActivityItem removido: {activity_id}")
    
    def update_activity_item(self, activity_id: str, activity: Activity):
        """Atualizar item de atividade"""
        
        if activity_id in self.activity_items:
            item = self.activity_items[activity_id]
            item.update_activity(activity)
    
    def add_connection_item(self, connection: Connection) -> Optional[ConnectionItem]:
        """Adicionar conexão entre atividades"""
        
        source_item = self.activity_items.get(connection.source_activity_id)
        target_item = self.activity_items.get(connection.target_activity_id)
        
        if not source_item or not target_item:
            self.logger.warning(f"⚠️ Não foi possível criar conexão: atividades não encontradas")
            return None
        
        connection_item = ConnectionItem(connection, source_item, target_item)
        self.addItem(connection_item)
        self.connection_items[connection.id] = connection_item
        
        self.logger.debug(f"🔗 Conexão adicionada: {connection.source_activity_id} → {connection.target_activity_id}")
        
        return connection_item
    
    def toggle_grid(self):
        """Alternar exibição do grid"""
        
        self.show_grid = not self.show_grid
        self.update()
        
        self.logger.debug(f"🔲 Grid: {'ativado' if self.show_grid else 'desativado'}")

class WorkflowCanvas(QGraphicsView):
    """Canvas principal para edição de workflows com funcionalidades completas"""
    
    # Sinais
    activity_dropped = Signal(str, QPoint)
    activity_selected = Signal(str)
    activity_moved = Signal(str, QPoint)
    connection_created = Signal(str, str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.logger = logging.getLogger("workflow_canvas")
        self.logger.info("🎨 WorkflowCanvas inicializando...")
        
        # Scene personalizada
        self.workflow_scene = WorkflowScene()
        self.setScene(self.workflow_scene)
        
        # Estado
        self.current_workflow: Optional[Workflow] = None
        self.zoom_factor = 1.0
        self.min_zoom = 0.1
        self.max_zoom = 5.0
        
        # Configurações da view
        self.setup_view()
        self.connect_signals()
        
        self.logger.info("✅ WorkflowCanvas inicializado")
    
    def setup_view(self):
        """Configurar view"""
        
        # Configurações básicas
        self.setDragMode(QGraphicsView.RubberBandDrag)
        self.setRenderHints(
            QPainter.Antialiasing |
            QPainter.TextAntialiasing |
            QPainter.SmoothPixmapTransform
        )
        self.setViewportUpdateMode(QGraphicsView.FullViewportUpdate)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        
        # Scroll bars
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # Aceitar drops
        self.setAcceptDrops(True)
        
        # Estilo
        self.setStyleSheet("""
            QGraphicsView {
                background-color: #353535;
                border: 1px solid #4c4c4c;
                border-radius: 4px;
            }
        """)
    
    def connect_signals(self):
        """Conectar sinais da scene"""
        
        # Conectar todos os sinais da scene
        self.workflow_scene.activity_dropped.connect(self.activity_dropped)
        self.workflow_scene.activity_selected.connect(self.activity_selected)
        self.workflow_scene.activity_moved.connect(self.activity_moved)
        self.workflow_scene.activity_double_clicked.connect(self.activity_selected)  # Duplo clique = selecionar
        self.workflow_scene.activity_duplicate.connect(self.duplicate_activity)
        self.workflow_scene.activity_delete.connect(self.delete_activity)
        self.workflow_scene.connection_created.connect(self.connection_created)
    
    def load_workflow(self, workflow: Workflow):
        """Carregar workflow no canvas"""
        
        if not workflow:
            return
        
        self.logger.info(f"📂 Carregando workflow: {workflow.name}")
        
        # Limpar canvas
        self.clear()
        
        # Definir workflow atual
        self.current_workflow = workflow
        
        # Adicionar atividades
        for activity in workflow.activities:
            self.add_activity_item(activity)
        
        # Adicionar conexões
        for connection in workflow.connections:
            self.workflow_scene.add_connection_item(connection)
        
        # Ajustar view
        if workflow.activities:
            self.fit_to_contents()
        
        self.logger.info(f"✅ Workflow carregado: {len(workflow.activities)} atividades, {len(workflow.connections)} conexões")
    
    def add_activity_item(self, activity: Activity):
        """Adicionar item de atividade ao canvas"""
        
        try:
            item = self.workflow_scene.add_activity_item(activity)
            self.logger.debug(f"➕ Atividade adicionada ao canvas: {activity.name}")
            return item
        
        except Exception as e:
            self.logger.error(f"❌ Erro ao adicionar atividade: {e}")
            raise
    
    def update_activity_item(self, activity_id: str):
        """Atualizar item de atividade"""
        
        if not self.current_workflow:
            return
        
        activity = self.current_workflow.get_activity(activity_id)
        if activity:
            self.workflow_scene.update_activity_item(activity_id, activity)
            self.logger.debug(f"🔄 Atividade atualizada: {activity.name}")
    
    def select_activity(self, activity_id: str):
        """Selecionar atividade"""
        
        # Limpar seleção atual
        self.workflow_scene.clearSelection()
        
        # Selecionar nova atividade
        if activity_id in self.workflow_scene.activity_items:
            item = self.workflow_scene.activity_items[activity_id]
            item.setSelected(True)
            
            # Centralizar na view (opcional)
            self.centerOn(item)
            
            self.logger.debug(f"🎯 Atividade selecionada: {activity_id}")
    
    def duplicate_activity(self, activity_id: str):
        """Duplicar atividade"""
        
        if not self.current_workflow:
            return
        
        activity = self.current_workflow.get_activity(activity_id)
        if activity:
            # Criar cópia
            new_activity = Activity(
                name=f"{activity.name} (Cópia)",
                type=activity.type,
                parameters=activity.parameters.copy(),
                position={'x': activity.position['x'] + 30, 'y': activity.position['y'] + 30},
                timeout=activity.timeout,
                retry_count=activity.retry_count,
                continue_on_error=activity.continue_on_error,
                description=activity.description,
                notes=activity.notes,
                color=activity.color
            )
            
            # Adicionar ao workflow
            self.current_workflow.add_activity(new_activity)
            
            # Adicionar ao canvas
            self.add_activity_item(new_activity)
            
            self.logger.info(f"📋 Atividade duplicada: {activity.name}")
    
    def delete_activity(self, activity_id: str):
        """Deletar atividade"""
        
        if not self.current_workflow:
            return
        
        activity = self.current_workflow.get_activity(activity_id)
        if activity:
            # Confirmar exclusão
            reply = QMessageBox.question(
                self, "Confirmar Exclusão",
                f"Tem certeza que deseja deletar a atividade '{activity.name}'?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                # Remover do workflow
                self.current_workflow.remove_activity(activity_id)
                
                # Remover da scene
                self.workflow_scene.remove_activity_item(activity_id)
                
                self.logger.info(f"🗑️ Atividade deletada: {activity.name}")
    
    def clear(self):
        """Limpar canvas"""
        
        self.workflow_scene.clear()
        self.workflow_scene.activity_items.clear()
        self.workflow_scene.connection_items.clear()
        self.current_workflow = None
        
        self.logger.debug("🧹 Canvas limpo")
    
    # === ZOOM E NAVEGAÇÃO ===
    
    def zoom_in(self):
        """Aumentar zoom"""
        
        if self.zoom_factor < self.max_zoom:
            scale_factor = 1.25
            self.scale(scale_factor, scale_factor)
            self.zoom_factor *= scale_factor
            
            self.logger.debug(f"🔍+ Zoom: {self.zoom_factor:.2f}x")
    
    def zoom_out(self):
        """Diminuir zoom"""
        
        if self.zoom_factor > self.min_zoom:
            scale_factor = 0.8
            self.scale(scale_factor, scale_factor)
            self.zoom_factor *= scale_factor
            
            self.logger.debug(f"🔍- Zoom: {self.zoom_factor:.2f}x")
    
    def reset_zoom(self):
        """Resetar zoom"""
        
        self.resetTransform()
        self.zoom_factor = 1.0
        
        self.logger.debug("🔄 Zoom resetado")
    
    def fit_to_contents(self):
        """Ajustar view ao conteúdo"""
        
        if self.workflow_scene.activity_items:
            # Obter bounding rect de todos os itens
            items_rect = QRectF()
            
            for item in self.workflow_scene.activity_items.values():
                items_rect = items_rect.united(item.sceneBoundingRect())
            
            # Adicionar margem
            margin = 100
            items_rect.adjust(-margin, -margin, margin, margin)
            
            # Ajustar view
            self.fitInView(items_rect, Qt.KeepAspectRatio)
            
            # Atualizar zoom factor
            transform = self.transform()
            self.zoom_factor = transform.m11()
            
            self.logger.debug(f"📐 Ajustado ao conteúdo, zoom: {self.zoom_factor:.2f}x")
    
    # === EVENTOS ===
    
    def wheelEvent(self, event):
        """Zoom com roda do mouse"""
        
        if event.modifiers() & Qt.ControlModifier:
            # Zoom com Ctrl + Roda
            if event.angleDelta().y() > 0:
                self.zoom_in()
            else:
                self.zoom_out()
            
            event.accept()
        else:
            # Scroll normal
            super().wheelEvent(event)
    
    def mousePressEvent(self, event):
        """Press do mouse"""
        
        if event.button() == Qt.MiddleButton:
            # Pan com botão do meio
            self.setDragMode(QGraphicsView.ScrollHandDrag)
            # Simular clique esquerdo para o pan
            fake_event = QMouseEvent(
                event.type(), event.position(), event.globalPosition(),
                Qt.LeftButton, Qt.LeftButton, event.modifiers()
            )
            super().mousePressEvent(fake_event)
        else:
            super().mousePressEvent(event)
    
    def mouseReleaseEvent(self, event):
        """Release do mouse"""
        
        if event.button() == Qt.MiddleButton:
            # Voltar ao modo normal
            self.setDragMode(QGraphicsView.RubberBandDrag)
            # Simular release esquerdo
            fake_event = QMouseEvent(
                event.type(), event.position(), event.globalPosition(),
                Qt.LeftButton, Qt.LeftButton, event.modifiers()
            )
            super().mouseReleaseEvent(fake_event)
        else:
            super().mouseReleaseEvent(event)
    
    def keyPressEvent(self, event):
        """Teclas de atalho"""
        
        if event.key() == Qt.Key_Delete:
            # Deletar itens selecionados
            selected_items = self.workflow_scene.selectedItems()
            for item in selected_items:
                if isinstance(item, ActivityItem):
                    self.delete_activity(item.activity.id)
        
        elif event.key() == Qt.Key_Escape:
            # Limpar seleção
            self.workflow_scene.clearSelection()
        
        elif event.modifiers() & Qt.ControlModifier:
            if event.key() == Qt.Key_Plus or event.key() == Qt.Key_Equal:
                self.zoom_in()
            elif event.key() == Qt.Key_Minus:
                self.zoom_out()
            elif event.key() == Qt.Key_0:
                self.reset_zoom()
            elif event.key() == Qt.Key_F:
                self.fit_to_contents()
            elif event.key() == Qt.Key_G:
                self.workflow_scene.toggle_grid()
        
        else:
            super().keyPressEvent(event)
    
    # === PROPRIEDADES ===
    
    def get_activities_count(self) -> int:
        """Obter número de atividades no canvas"""
        return len(self.workflow_scene.activity_items)
    
    def get_current_workflow(self) -> Optional[Workflow]:
        """Obter workflow atual"""
        return self.current_workflow
    
    def set_grid_visible(self, visible: bool):
        """Definir visibilidade do grid"""
        self.workflow_scene.show_grid = visible
        self.workflow_scene.update()
    
    def is_grid_visible(self) -> bool:
        """Verificar se grid está visível"""
        return self.workflow_scene.show_grid