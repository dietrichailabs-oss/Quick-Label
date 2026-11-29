"""Interactive visual canvas, with the same renderer as output."""
import math
from PySide6.QtCore import Qt, QPointF, QRectF, QSize, Signal
from PySide6.QtGui import QPainter, QColor, QPen
from PySide6.QtWidgets import QWidget
from .render import paint_label, element_transform

def ruler_ticks(length_mm,scale,units):
    """Return major tick positions in mm with labels in the selected unit."""
    factor=25.4 if units=='in' else 1.0
    choices=(.125,.25,.5,1,2,5,10,20,50) if units=='in' else (1,2,5,10,20,25,50,100,200,500)
    step=next((n for n in choices if n*factor*scale>=40),choices[-1])
    return [(i*step*factor,f'{i*step:g}') for i in range(math.floor(length_mm/(step*factor)+1e-9)+1)]

class Canvas(QWidget):
    selected=Signal(int)
    edit_started=Signal()
    edit_finished=Signal()
    zoom_requested=Signal(int)
    margin=32

    def __init__(self,doc,parent=None):
        super().__init__(parent)
        self.doc=doc
        self.index=-1
        self.zoom=100
        self.grid=True
        self.snap=True
        self.guides=True
        self.guide_x=None; self.guide_y=None
        self.grid_mm=2
        self.units='mm'
        self.drag=None
        self.dark=True
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    @property
    def scale(self): return 96/25.4*self.zoom/100

    def set_units(self,units):
        self.units=units
        self.grid_mm=3.175 if units=='in' else 2
        self.update()

    def sizeHint(self):
        return QSize(int(self.doc.width*self.scale)+2*self.margin,
                     int(self.doc.height*self.scale)+2*self.margin)

    def refresh(self):
        self.setMinimumSize(self.sizeHint())
        self.updateGeometry()
        self.update()

    def label_origin(self):
        return QPointF(max(self.margin,(self.width()-self.doc.width*self.scale)/2),
                       max(self.margin,(self.height()-self.doc.height*self.scale)/2))

    def logical(self,pos):
        return (pos-self.label_origin())/self.scale

    def paintEvent(self,event):
        p=QPainter(self)
        p.fillRect(self.rect(),QColor('#303b49' if self.dark else '#e4e9ef'))
        origin=self.label_origin(); s=self.scale
        p.setRenderHint(QPainter.RenderHint.Antialiasing,True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,True)
        p.save()
        p.translate(origin); p.scale(s,s)
        paint_label(p,self.doc,strict=False)
        if self.grid and s*self.grid_mm>=5:
            pen=QPen(QColor(100,120,150,65)); pen.setCosmetic(True)
            p.setPen(pen)
            x=self.grid_mm
            while x<self.doc.width:
                p.drawLine(QPointF(x,0),QPointF(x,self.doc.height)); x+=self.grid_mm
            y=self.grid_mm
            while y<self.doc.height:
                p.drawLine(QPointF(0,y),QPointF(self.doc.width,y)); y+=self.grid_mm
        if 0<=self.index<len(self.doc.elements):
            e=self.doc.elements[self.index]
            p.save(); p.setWorldTransform(element_transform(e),True)
            pen=QPen(QColor('#228de7')); pen.setCosmetic(True); pen.setWidth(2)
            p.setPen(pen); p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRect(QRectF(0,0,e.width,e.height))
            size=8/s
            p.setBrush(QColor('#228de7'))
            p.drawRect(QRectF(e.width-size/2,e.height-size/2,size,size))
            p.restore()
        if self.guides and self.drag is not None:
            guide=QPen(QColor('#20b4d8')); guide.setCosmetic(True); guide.setStyle(Qt.PenStyle.DashLine); p.setPen(guide)
            if self.guide_x is not None: p.drawLine(QPointF(self.guide_x,0),QPointF(self.guide_x,self.doc.height))
            if self.guide_y is not None: p.drawLine(QPointF(0,self.guide_y),QPointF(self.doc.width,self.guide_y))
        p.restore()
        p.setPen(QColor('#c2ceda' if self.dark else '#415267'))
        for x,label in ruler_ticks(self.doc.width,s,self.units):
            px=origin.x()+x*s
            p.drawLine(QPointF(px,origin.y()-7),QPointF(px,origin.y()-2))
            p.drawText(QPointF(px+2,origin.y()-10),label)
        for y,label in ruler_ticks(self.doc.height,s,self.units):
            py=origin.y()+y*s
            p.drawLine(QPointF(origin.x()-7,py),QPointF(origin.x()-2,py))
            p.drawText(QPointF(max(1,origin.x()-29),py+3),label)
        p.end()

    def mousePressEvent(self,event):
        if event.button()!=Qt.MouseButton.LeftButton: return
        point=self.logical(event.position())
        if 0<=self.index<len(self.doc.elements):
            e=self.doc.elements[self.index]
            inv,ok=element_transform(e).inverted()
            local=inv.map(point)
            if ok and abs(local.x()-e.width)<6/self.scale and abs(local.y()-e.height)<6/self.scale:
                self.edit_started.emit()
                self.drag=('resize',point,e.x,e.y,e.width,e.height)
                return
        for i in range(len(self.doc.elements)-1,-1,-1):
            e=self.doc.elements[i]
            inv,ok=element_transform(e).inverted()
            if ok and QRectF(0,0,e.width,e.height).contains(inv.map(point)):
                self.index=i; self.selected.emit(i); self.edit_started.emit()
                self.drag=('move',point,e.x,e.y,e.width,e.height)
                self.update(); return
        self.index=-1; self.selected.emit(-1); self.update()

    def mouseMoveEvent(self,event):
        if self.drag is None or not 0<=self.index<len(self.doc.elements): return
        mode,start,x,y,w,h=self.drag
        e=self.doc.elements[self.index]
        point=self.logical(event.position())
        def snap(v): return round(v/self.grid_mm)*self.grid_mm if self.snap else v
        if mode=='move':
            delta=point-start
            raw_x=x+delta.x(); raw_y=y+delta.y()
            nx,ny=snap(raw_x),snap(raw_y)
            self.guide_x=self.guide_y=None
            if self.guides:
                bounds=element_transform(e).mapRect(QRectF(0,0,e.width,e.height))
                ox=(bounds.left()-e.x,bounds.center().x()-e.x,bounds.right()-e.x)
                oy=(bounds.top()-e.y,bounds.center().y()-e.y,bounds.bottom()-e.y)
                xs=[0,self.doc.width/2,self.doc.width]; ys=[0,self.doc.height/2,self.doc.height]
                for j,other in enumerate(self.doc.elements):
                    if j==self.index: continue
                    b=element_transform(other).mapRect(QRectF(0,0,other.width,other.height))
                    xs.extend((b.left(),b.center().x(),b.right())); ys.extend((b.top(),b.center().y(),b.bottom()))
                def aligned(raw,default,offsets,targets):
                    distance,offset,target=min((abs(raw+offset-target),offset,target) for offset in offsets for target in targets)
                    if distance<=5/self.scale: return (target-offset if self.snap else raw),target
                    return default,None
                nx,self.guide_x=aligned(raw_x,nx,ox,xs)
                ny,self.guide_y=aligned(raw_y,ny,oy,ys)
            e.x=max(-1000,min(1000,nx)); e.y=max(-1000,min(1000,ny))
        else:
            inv,ok=element_transform(e).inverted()
            if ok:
                local=inv.map(point)
                e.width=max(.1,min(1000,snap(local.x())))
                e.height=max(.1,min(1000,snap(local.y())))
        self.update()

    def mouseReleaseEvent(self,event):
        if self.drag is not None:
            self.drag=None; self.guide_x=self.guide_y=None; self.edit_finished.emit(); self.update()

    def wheelEvent(self,event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            self.zoom_requested.emit(25 if event.angleDelta().y()>0 else -25)
            event.accept()
        else: event.ignore()
