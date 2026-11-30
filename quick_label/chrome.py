"""Integrated window controls with OS-managed dragging and native fallback."""
from PySide6.QtCore import Qt, Signal, QObject, QEvent, QPoint
from PySide6.QtWidgets import QWidget,QHBoxLayout,QLabel,QToolButton,QSizePolicy

class TitleBar(QWidget):
    def __init__(self,window):
        super().__init__(window)
        self.window=window
        self.setObjectName('titleBar')
        layout=QHBoxLayout(self); layout.setContentsMargins(12,4,4,4)
        icon=QLabel(); icon.setPixmap(window.windowIcon().pixmap(24,24))
        icon.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(icon)
        self.title=QLabel('Quick Label  ·  Dietrich AI Labs')
        self.title.setObjectName('appTitle')
        self.title.setTextFormat(Qt.TextFormat.PlainText)
        self.title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.title.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Preferred)
        layout.addWidget(self.title,1)
        for text,tip,action in [('—','Minimize',window.showMinimized),
                                ('□','Maximize or restore',self.toggle),
                                ('×','Close',window.close)]:
            b=QToolButton(); b.setText(text); b.setToolTip(tip); b.setAccessibleName(tip)
            b.setFixedSize(42,32); b.clicked.connect(action)
            if tip=='Close': b.setObjectName('closeWindow')
            layout.addWidget(b)

    def toggle(self):
        if self.window.isMaximized(): self.window.showNormal()
        else: self.window.showMaximized()

    def mousePressEvent(self,event):
        if event.button()==Qt.MouseButton.LeftButton:
            handle=self.window.windowHandle()
            if handle is not None: handle.startSystemMove()
            event.accept()

    def mouseDoubleClickEvent(self,event):
        if event.button()==Qt.MouseButton.LeftButton: self.toggle(); event.accept()


class WindowBorder(QObject):
    """Reserve a narrow border for OS-managed resize on frameless windows."""
    def __init__(self,window,root,margin=7):
        super().__init__(window)
        self.window=window; self.margin=margin
        for widget in (window,root):
            widget.setMouseTracking(True); widget.installEventFilter(self)

    def edges(self,point):
        if self.window.isMaximized() or self.window.isFullScreen(): return Qt.Edge(0)
        edge=Qt.Edge(0)
        if point.x()<self.margin: edge|=Qt.Edge.LeftEdge
        elif point.x()>=self.window.width()-self.margin: edge|=Qt.Edge.RightEdge
        if point.y()<self.margin: edge|=Qt.Edge.TopEdge
        elif point.y()>=self.window.height()-self.margin: edge|=Qt.Edge.BottomEdge
        return edge

    def eventFilter(self,watched,event):
        if event.type() in (QEvent.Type.MouseMove,QEvent.Type.MouseButtonPress):
            edge=self.edges(self.window.mapFromGlobal(event.globalPosition().toPoint()))
            if event.type()==QEvent.Type.MouseMove:
                if not edge: watched.unsetCursor()
                elif edge in (Qt.Edge.LeftEdge|Qt.Edge.TopEdge,Qt.Edge.RightEdge|Qt.Edge.BottomEdge):
                    watched.setCursor(Qt.CursorShape.SizeFDiagCursor)
                elif edge in (Qt.Edge.RightEdge|Qt.Edge.TopEdge,Qt.Edge.LeftEdge|Qt.Edge.BottomEdge):
                    watched.setCursor(Qt.CursorShape.SizeBDiagCursor)
                elif edge & (Qt.Edge.LeftEdge|Qt.Edge.RightEdge): watched.setCursor(Qt.CursorShape.SizeHorCursor)
                else: watched.setCursor(Qt.CursorShape.SizeVerCursor)
            elif edge and event.button()==Qt.MouseButton.LeftButton:
                handle=self.window.windowHandle()
                if handle is not None and handle.startSystemResize(edge): return True
        elif event.type()==QEvent.Type.Leave:
            watched.unsetCursor()
        return False
