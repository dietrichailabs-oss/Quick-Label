"""Integrated window controls with OS-managed dragging and native fallback."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget,QHBoxLayout,QLabel,QToolButton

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
        self.title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(self.title); layout.addStretch()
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
