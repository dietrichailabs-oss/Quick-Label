"""Sheet setup, batch preview and operating-system print dialog."""
from dataclasses import asdict
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap,QPageLayout
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QFormLayout,QDialogButtonBox,
    QDoubleSpinBox,QSpinBox,QComboBox,QLabel,QScrollArea,QHBoxLayout,QPushButton,
    QMessageBox,QProgressDialog,QApplication)
from PySide6.QtPrintSupport import QPrinter,QPrintDialog
from .layout import Sheet
from .render import pages_for,raster_page,configure_device,paint_device,single_sheet

class SheetDialog(QDialog):
    def __init__(self,doc,parent=None):
        super().__init__(parent)
        self.setWindowTitle('Paper and label layout')
        self.doc=doc
        self.fields={}
        layout=QVBoxLayout(self); form=QFormLayout(); layout.addLayout(form)
        self.preset=QComboBox()
        self.preset.addItems(['Single label','US Letter','A4','Custom'])
        form.addRow('Paper',self.preset)
        self.orientation=QComboBox(); self.orientation.addItems(['Portrait / original','Landscape / rotated'])
        form.addRow('Orientation',self.orientation)
        for k,label in [('width','Paper width (mm)'),('height','Paper height (mm)'),
            ('left','Left margin (mm)'),('top','Top margin (mm)'),('right','Right margin (mm)'),
            ('bottom','Bottom margin (mm)'),('gap_x','Horizontal gap (mm)'),('gap_y','Vertical gap (mm)'),
            ('offset_x','Horizontal calibration (mm)'),('offset_y','Vertical calibration (mm)')]:
            box=QDoubleSpinBox(); box.setDecimals(6)
            box.setRange(-100 if k.startswith('offset') else (1 if k in ('width','height') else 0),1000)
            self.fields[k]=box; form.addRow(label,box)
        for k,label,lo,hi in [('cols','Columns',1,100),('rows','Rows',1,100),('start','First slot (1-based)',1,10000)]:
            box=QSpinBox(); box.setRange(lo,hi)
            self.fields[k]=box; form.addRow(label,box)
        self.error=QLabel(); self.error.setWordWrap(True); layout.addWidget(self.error)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.check); buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.preset.currentIndexChanged.connect(self.reset)
        self.orientation.currentIndexChanged.connect(self.reset)
        self.reset()
        if self.doc.sheet is not None:
            self.preset.setCurrentIndex(3)
            values=asdict(self.doc.sheet); values['start']+=1
            for key,value in values.items(): self.fields[key].setValue(value)

    def reset(self,*_):
        idx=self.preset.currentIndex()
        if idx==3: return
        if idx==0: w,h=self.doc.width,self.doc.height; m,g=0,0
        elif idx==1: w,h=215.9,279.4; m,g=5,2
        else: w,h=210,297; m,g=5,2
        if self.orientation.currentIndex(): w,h=h,w
        cols=max(1,int((w-2*m+g)/(self.doc.width+g)))
        rows=max(1,int((h-2*m+g)/(self.doc.height+g)))
        values=dict(width=w,height=h,left=m,top=m,right=m,bottom=m,gap_x=g,gap_y=g,
                    offset_x=0,offset_y=0,cols=min(cols,100),rows=min(rows,100),start=1)
        for k,v in values.items(): self.fields[k].setValue(v)

    def sheet(self):
        data={k:box.value() for k,box in self.fields.items()}
        data['start']-=1
        return Sheet(**data)

    def check(self):
        try: list(self.sheet().positions(self.doc.width,self.doc.height,1))
        except ValueError as exc: self.error.setText(str(exc)); return
        self.accept()

def preview(parent,sheet,labels):
    pages=pages_for(labels,sheet)
    dlg=QDialog(parent); dlg.setWindowTitle('Print layout preview (screen scaled)')
    dlg.resize(820,760); layout=QVBoxLayout(dlg)
    head=QHBoxLayout(); layout.addLayout(head)
    head.addWidget(QLabel(f'{sheet.width:g} × {sheet.height:g} mm · {len(labels)} labels'))
    page=QSpinBox(); page.setRange(1,len(pages)); page.setSuffix(f' / {len(pages)} pages'); head.addWidget(page)
    scroll=QScrollArea(); scroll.setWidgetResizable(True); layout.addWidget(scroll)
    image=QLabel(); image.setAlignment(Qt.AlignmentFlag.AlignCenter); scroll.setWidget(image)
    def show(n):
        dpi=min(120,max(36,int(650*25.4/max(sheet.width,sheet.height))))
        image.setPixmap(QPixmap.fromImage(raster_page(sheet,pages[n-1],dpi)))
    page.valueChanged.connect(show); show(1)
    close=QPushButton('Close'); close.clicked.connect(dlg.accept); layout.addWidget(close)
    dlg.exec()

def print_labels(parent,sheet,labels):
    pages=pages_for(labels,sheet)
    printer=QPrinter(QPrinter.PrinterMode.HighResolution)
    configure_device(printer,sheet)
    printer.setFullPage(True)
    printer.setDocName('Quick Label')
    printer.setCopyCount(1)
    dlg=QPrintDialog(printer,parent)
    # App controls copies; don't silently honor unimplemented page-range/selection modes.
    from PySide6.QtPrintSupport import QAbstractPrintDialog
    dlg.setOptions(QAbstractPrintDialog.PrintDialogOption(0))
    if dlg.exec()!=QDialog.DialogCode.Accepted: return None
    mm=printer.pageLayout().fullRect(QPageLayout.Unit.Millimeter)
    if abs(mm.width()-sheet.width)>.25 or abs(mm.height()-sheet.height)>.25:
        raise ValueError('Selected printer uses a different paper size. Set the matching size before printing.')
    printer.setFullPage(True)
    printer.setCopyCount(1)
    # Output at the requested size, not scaled to driver margins.
    if QMessageBox.question(parent,'Actual size',
        'Print using actual label dimensions? The printer may clip content outside its printable area.',
        QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)!=QMessageBox.StandardButton.Yes:
        return None
    progress=QProgressDialog('Sending label pages to printer…','Cancel',0,len(pages),parent)
    progress.setWindowModality(Qt.WindowModality.ApplicationModal)
    progress.setMinimumDuration(0); progress.setAutoClose(False); progress.show()
    def report(index,total):
        progress.setValue(index); QApplication.processEvents(); return not progress.wasCanceled()
    try:
        paint_device(printer,sheet,pages,progress=report)
        progress.setValue(len(pages))
    except InterruptedError:
        QMessageBox.information(parent,'Print canceled','Print canceled. Previously spooled pages may still print.')
        return None
    finally: progress.close()
    return printer.printerName()
