"""Original Dietrich AI Labs application artwork; bundled, never fetched."""
from pathlib import Path
from PySide6.QtCore import QRectF,Qt
from PySide6.QtGui import QImage,QPainter,QIcon,QPixmap
from PySide6.QtSvg import QSvgRenderer

def icon_image(size=256):
    source=Path(__file__).parent/'assets'/'quick-label.svg'
    renderer=QSvgRenderer(str(source))
    if not renderer.isValid(): raise RuntimeError('Bundled Quick Label icon missing or invalid')
    image=QImage(size,size,QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter=QPainter(image)
    try:
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        renderer.render(painter,QRectF(0,0,size,size))
    finally: painter.end()
    return image

def application_icon():
    icon=QIcon()
    for size in (16,24,32,48,64,128,256):
        icon.addPixmap(QPixmap.fromImage(icon_image(size)))
    return icon
