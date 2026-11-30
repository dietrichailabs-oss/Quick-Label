"""Shared Qt painter renderer. All drawing coordinates are millimetres.

The caller sets the device-to-mm transform. Preview, PDF, raster export and
printer output use the same paint_page/paint_label path. No external URLs,
HTML rendering or externally referenced image sources are accepted.
"""
from __future__ import annotations
import base64
import math
import os
import tempfile
from collections import defaultdict
from pathlib import Path

from PySide6.QtCore import Qt, QRectF, QSizeF, QMarginsF, QPointF
from PySide6.QtGui import (QPainter, QColor, QPen, QFont, QImage, QPageSize,
                           QPageLayout, QPdfWriter, QTransform)
from .model import Document, Element
from .codes import linear_bars, qr_matrix
from .layout import Sheet

MM_PER_POINT = 25.4 / 72
MAX_RASTER_PIXELS = 48_000_000

def element_transform(e):
    t = QTransform()
    t.translate(e.x, e.y)
    t.rotate(e.rotation)
    return t

def _font_text(painter, e, rect, value, points=None):
    # Use a scaled pixel font, independent of the paint device's logical DPI.
    painter.save()
    try:
        painter.scale(MM_PER_POINT / 10, MM_PER_POINT / 10)
        factor = 10 / MM_PER_POINT
        font = QFont(e.font)
        font.setPixelSize(max(1, round((points or e.font_size) * 10)))
        font.setBold(e.bold)
        font.setItalic(e.italic)
        painter.setFont(font)
        painter.setPen(QColor(e.foreground))
        alignment = {'left': Qt.AlignmentFlag.AlignLeft,
                     'center': Qt.AlignmentFlag.AlignHCenter,
                     'right': Qt.AlignmentFlag.AlignRight}[e.align]
        painter.drawText(QRectF(rect.x()*factor, rect.y()*factor,
                                rect.width()*factor, rect.height()*factor),
                         (alignment | Qt.AlignmentFlag.AlignVCenter).value |
                         Qt.TextFlag.TextWordWrap.value, value)
    finally:
        painter.restore()

def code_palette(e):
    """Opaque light quiet zones and dark marks; no silent color overrides.

    This is a conservative digital contrast guard, not a physical scanner
    certification. Colored stock and red-light laser readers need real tests.
    """
    foreground=QColor(e.foreground)
    background=QColor(e.background if e.filled else '#ffffff')
    def luminance(color):
        def linear(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
        return sum(weight*linear(value) for weight,value in
                   zip((.2126,.7152,.0722),(color.redF(),color.greenF(),color.blueF())))
    light,dark=luminance(background),luminance(foreground)
    if light<.45 or dark>.18 or (light+.05)/(dark+.05)<4.5:
        raise ValueError('Codes need dark foreground and light background with strong contrast')
    return foreground,background

def code_geometry(e):
    """Conservative initial geometry guard, not a certification of scanability."""
    if e.kind == 'barcode':
        raw, w, h = linear_bars(e.barcode, e.text)
        w *= MM_PER_POINT
        h *= MM_PER_POINT
        caption = max(3.2, e.font_size * MM_PER_POINT * 1.35)
        scale = min(e.width / w, (e.height - caption) / h)
        if scale < 1:
            raise ValueError(f'{e.barcode} needs at least {w:.2f} × {h+caption:.2f} mm')
        return tuple((x*MM_PER_POINT*scale,y*MM_PER_POINT*scale,bw*MM_PER_POINT*scale,bh*MM_PER_POINT*scale) for x,y,bw,bh in raw), w*scale, h*scale, caption
    matrix = qr_matrix(e.text)
    size = min(e.width, e.height)
    if size / len(matrix) < 0.4:
        raise ValueError(f'QR code needs at least {len(matrix)*0.4:.1f} mm square')
    return matrix, size

def _draw_element(p, e):
    r = QRectF(0, 0, e.width, e.height)
    p.setClipRect(r, Qt.ClipOperation.IntersectClip)
    if e.filled and e.kind not in ('barcode','qr'):
        p.fillRect(r, QColor(e.background))
    pen = QPen(QColor(e.foreground))
    pen.setWidthF(0.25)
    p.setPen(pen)
    if e.kind == 'text':
        _font_text(p, e, r, e.text)
    elif e.kind == 'image':
        im = QImage.fromData(base64.b64decode(e.image))
        if im.isNull():
            raise ValueError('Cannot decode embedded image')
        ratio = min(e.width/im.width(), e.height/im.height())
        w, h = im.width()*ratio, im.height()*ratio
        p.drawImage(QRectF((e.width-w)/2, (e.height-h)/2, w, h), im)
    elif e.kind in ('rectangle', 'circle'):
        p.setBrush(QColor(e.background) if e.filled else QColor(0,0,0,0))
        inset = r.adjusted(.125,.125,-.125,-.125)
        if e.kind == 'rectangle':
            p.drawRect(inset)
        else:
            p.drawEllipse(inset)
    elif e.kind == 'line':
        p.drawLine(QPointF(0,e.height/2), QPointF(e.width,e.height/2))
    elif e.kind == 'barcode':
        data,w,h,caption = code_geometry(e)
        # Quiet zones remain opaque and use the selected light background.
        foreground,background=code_palette(e)
        p.fillRect(r, background)
        p.setRenderHint(QPainter.RenderHint.Antialiasing,False)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(foreground)
        x0,y0=(e.width-w)/2,(e.height-h-caption)/2
        for x,y,bw,bh in data:
            p.drawRect(QRectF(x0+x,y0+y,bw,bh))
        from dataclasses import replace
        label = replace(e, align='center')
        _font_text(p,label,QRectF(0,(e.height+h-caption)/2,e.width,caption),e.text)
    elif e.kind == 'qr':
        matrix,size = code_geometry(e)
        x,y = (e.width-size)/2,(e.height-size)/2
        module = size/len(matrix)
        foreground,background=code_palette(e)
        p.fillRect(r,background)
        p.setRenderHint(QPainter.RenderHint.Antialiasing,False)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(foreground)
        # Coalesce contiguous modules to reduce seams and vector objects.
        for row, bits in enumerate(matrix):
            start = None
            for col, bit in enumerate([*bits,False]):
                if bit and start is None: start=col
                if not bit and start is not None:
                    p.drawRect(QRectF(x+start*module,y+row*module,(col-start)*module,module))
                    start=None

def paint_label(p, doc, strict=True):
    p.save()
    try:
        bounds = QRectF(0,0,doc.width,doc.height)
        p.setClipRect(bounds,Qt.ClipOperation.IntersectClip)
        p.fillRect(bounds,QColor(doc.background))
        for e in doc.elements:
            p.save()
            try:
                p.setWorldTransform(element_transform(e),True)
                _draw_element(p,e)
            except (ValueError, TypeError, RuntimeError) as exc:
                if strict: raise
                r=QRectF(0,0,e.width,e.height)
                p.fillRect(r,QColor('#ffe4e4'))
                from dataclasses import replace
                _font_text(p,replace(e,foreground='#b91c1c',align='center'),r,str(exc),8)
            finally:
                p.restore()
    finally:
        p.restore()

def preflight(doc):
    doc.validate()
    for n,e in enumerate(doc.elements,1):
        try:
            if e.kind in ('barcode','qr'):
                code_geometry(e); code_palette(e)
            # Do not silently crop rotated objects at the physical label edge.
            bounds=element_transform(e).mapRect(QRectF(0,0,e.width,e.height))
            if (bounds.left() < -0.001 or bounds.top() < -0.001 or
                bounds.right() > doc.width+0.001 or bounds.bottom() > doc.height+0.001):
                raise ValueError('Element extends outside label')
        except ValueError as exc:
            raise ValueError(f'Element {n} ({e.kind}): {exc}') from exc

def pages_for(labels, sheet):
    if not labels: raise ValueError('No labels selected')
    first=labels[0]
    if any(d.width != first.width or d.height != first.height for d in labels):
        raise ValueError('All batch labels must have matching dimensions')
    seen=set()
    for doc in labels:
        if id(doc) not in seen: preflight(doc); seen.add(id(doc))
    pages=defaultdict(list)
    for doc,(page,x,y) in zip(labels,sheet.positions(first.width,first.height,len(labels))):
        pages[page].append((doc,x,y))
    return list(pages.values())

def paint_page(p, sheet, placements):
    p.save()
    try:
        p.setRenderHint(QPainter.RenderHint.Antialiasing,True)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform,True)
        p.fillRect(QRectF(0,0,sheet.width,sheet.height),QColor('white'))
        for doc,x,y in placements:
            p.save()
            try:
                p.translate(x,y)
                paint_label(p,doc)
            finally: p.restore()
    finally: p.restore()

def single_sheet(doc):
    return Sheet(width=doc.width,height=doc.height,left=0,top=0,right=0,bottom=0,
                 gap_x=0,gap_y=0,cols=1,rows=1)

def page_layout(sheet):
    size=QPageSize(QSizeF(sheet.width,sheet.height),QPageSize.Unit.Millimeter,
                   'Quick Label custom',QPageSize.SizeMatchPolicy.ExactMatch)
    layout=QPageLayout(size,QPageLayout.Orientation.Portrait,QMarginsF(),
                       QPageLayout.Unit.Millimeter)
    layout.setMode(QPageLayout.Mode.FullPageMode)
    return layout

def configure_device(device,sheet):
    if not device.setPageLayout(page_layout(sheet)):
        raise ValueError('Device refused requested paper size')
    actual=device.pageLayout().fullRect(QPageLayout.Unit.Millimeter)
    if abs(actual.width()-sheet.width)>.25 or abs(actual.height()-sheet.height)>.25:
        raise ValueError('Device paper size differs from requested size; no automatic scaling')

def paint_device(device,sheet,pages,progress=None):
    p=QPainter()
    if not p.begin(device): raise OSError('Unable to start output device')
    try:
        for idx,page in enumerate(pages):
            if progress is not None and not progress(idx,len(pages)):
                if hasattr(device,'abort'): device.abort()
                raise InterruptedError('Print canceled; previously spooled pages may still print')
            if idx and not device.newPage(): raise OSError('Unable to create next page')
            p.save()
            try:
                p.scale(device.logicalDpiX()/25.4,device.logicalDpiY()/25.4)
                paint_page(p,sheet,page)
            finally: p.restore()
    finally:
        ended=p.end()
    if not ended: raise OSError('Output device could not complete the job')
    if hasattr(device,'printerState'):
        from PySide6.QtPrintSupport import QPrinter
        if device.printerState() in (QPrinter.PrinterState.Error,QPrinter.PrinterState.Aborted):
            raise OSError('Printer reported a failed or aborted job')

def raster_page(sheet,page,dpi):
    if not 36<=dpi<=1200: raise ValueError('Resolution must be 36–1200 DPI')
    w,h=math.ceil(sheet.width*dpi/25.4),math.ceil(sheet.height*dpi/25.4)
    if w*h>MAX_RASTER_PIXELS: raise ValueError('Raster exceeds 48 megapixels; reduce DPI')
    im=QImage(w,h,QImage.Format.Format_RGB32)
    if im.isNull(): raise MemoryError('Unable to allocate output raster')
    im.fill(QColor('white'))
    im.setDotsPerMeterX(round(dpi/0.0254)); im.setDotsPerMeterY(round(dpi/0.0254))
    p=QPainter(im)
    try:
        p.scale(dpi/25.4,dpi/25.4)
        paint_page(p,sheet,page)
    finally: p.end()
    return im

def _atomic_output(path, writer):
    path=Path(path)
    fd,tmp=tempfile.mkstemp(prefix='.quick-label-',suffix=path.suffix,dir=path.parent)
    os.close(fd)
    try:
        writer(tmp)
        if not os.path.getsize(tmp): raise OSError('Output file is empty')
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def export_pdf(path,sheet,labels):
    pages=pages_for(labels,sheet)
    def write(tmp):
        pdf=QPdfWriter(tmp)
        pdf.setResolution(720)
        pdf.setCreator('Quick Label — Dietrich AI Labs')
        configure_device(pdf,sheet)
        paint_device(pdf,sheet,pages)
        del pdf
    _atomic_output(path,write)

def export_png(path,doc,dpi):
    sheet=single_sheet(doc)
    page=pages_for([doc],sheet)[0]
    im=raster_page(sheet,page,dpi)
    def write(tmp):
        if not im.save(tmp,'PNG'): raise OSError('Unable to write PNG')
    _atomic_output(path,write)
