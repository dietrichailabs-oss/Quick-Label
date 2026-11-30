"""Sheet setup, batch preview and operating-system print dialog."""
from dataclasses import asdict,replace
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap,QPageLayout
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QFormLayout,QDialogButtonBox,
    QDoubleSpinBox,QSpinBox,QComboBox,QLabel,QScrollArea,QHBoxLayout,QPushButton,
    QMessageBox,QProgressDialog,QApplication)
from PySide6.QtPrintSupport import QPrinter,QPrintDialog,QPrinterInfo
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

class PrintPreviewDialog(QDialog):
    """Application-owned preview; the OS printer dialog need not render it."""
    def __init__(self,parent,sheet,labels,print_mode=False,allow_page_setup=True):
        super().__init__(parent)
        self.setWindowTitle('Quick Label — Print preview')
        self.resize(880,760)
        self.sheet=sheet; self.labels=labels; self.pages=pages_for(labels,sheet)
        layout=QVBoxLayout(self)
        self.summary=QLabel(); self.summary.setWordWrap(True); layout.addWidget(self.summary)
        head=QHBoxLayout(); layout.addLayout(head)
        head.addWidget(QLabel('Page'))
        self.page=QSpinBox(); head.addWidget(self.page); head.addStretch()
        if print_mode and allow_page_setup:
            setup=QPushButton('Page setup…'); setup.clicked.connect(self.change_sheet); head.addWidget(setup)
        scroll=QScrollArea(); scroll.setWidgetResizable(True); layout.addWidget(scroll,1)
        self.image=QLabel(); self.image.setAlignment(Qt.AlignmentFlag.AlignCenter); scroll.setWidget(self.image)
        if print_mode:
            note=QLabel('Preview shows the actual layout at screen scale. The operating system printer dialog may not display its own preview. No pages are sent until you confirm printing.')
            note.setWordWrap(True); layout.addWidget(note)
        controls=QHBoxLayout(); controls.addStretch(); layout.addLayout(controls)
        self.cancel_btn=QPushButton('Cancel' if print_mode else 'Close')
        self.cancel_btn.clicked.connect(self.reject); controls.addWidget(self.cancel_btn)
        if print_mode:
            self.print_btn=QPushButton('Choose printer…'); self.print_btn.setObjectName('primary')
            self.print_btn.clicked.connect(self.accept); controls.addWidget(self.print_btn)
        self.page.valueChanged.connect(self.render_page)
        self.refresh_preview()
    def refresh_preview(self):
        self.summary.setText(f'{self.sheet.width:g} × {self.sheet.height:g} mm · {len(self.labels)} labels · {len(self.pages)} page(s)')
        self.page.blockSignals(True)
        self.page.setRange(1,len(self.pages)); self.page.setValue(1)
        self.page.setSuffix(f' / {len(self.pages)}')
        self.page.blockSignals(False)
        self.render_page(1)
    def render_page(self,n):
        dpi=min(144,max(36,int(620*25.4/max(self.sheet.width,self.sheet.height))))
        self.image.setPixmap(QPixmap.fromImage(raster_page(self.sheet,self.pages[n-1],dpi)))
    def change_sheet(self):
        # Local to this print job: don't silently change saved document stock.
        dlg=SheetDialog(replace(self.labels[0],sheet=self.sheet),self)
        if dlg.exec()!=QDialog.DialogCode.Accepted: return
        try:
            sheet=dlg.sheet(); pages=pages_for(self.labels,sheet)
        except (ValueError,OSError,RuntimeError,MemoryError) as exc:
            QMessageBox.warning(self,'Print preview',str(exc)); return
        self.sheet=sheet; self.pages=pages; self.refresh_preview()

def preview(parent,sheet,labels):
    PrintPreviewDialog(parent,sheet,labels).exec()

def preview_and_print(parent,sheet,labels,allow_page_setup=True):
    resolved=labels() if callable(labels) else labels
    dlg=PrintPreviewDialog(parent,sheet,resolved,print_mode=True,allow_page_setup=allow_page_setup)
    if dlg.exec()!=QDialog.DialogCode.Accepted: return None
    return print_labels(parent,dlg.sheet,resolved)

def select_printer(parent):
    """Show the native device picker before imposing custom label geometry."""
    if not QPrinterInfo.availablePrinterNames():
        raise ValueError('No printers are installed or available. Add or enable a printer in your operating system printer settings, then try again.')
    printer=QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setDocName('Quick Label')
    printer.setCopyCount(1)
    dlg=QPrintDialog(printer,parent)
    from PySide6.QtPrintSupport import QAbstractPrintDialog
    dlg.setOptions(QAbstractPrintDialog.PrintDialogOption(0))
    if dlg.exec()!=QDialog.DialogCode.Accepted: return None
    if not printer.isValid() or not printer.printerName():
        raise ValueError('The selected printer is unavailable. Check your printer connection or driver.')
    return printer

def prepare_selected_printer(printer,sheet):
    """Only configure the selected printer; never scale to a different size."""
    def matches():
        mm=printer.pageLayout().fullRect(QPageLayout.Unit.Millimeter)
        return abs(mm.width()-sheet.width)<=.25 and abs(mm.height()-sheet.height)<=.25
    if not matches():
        try:
            configure_device(printer,sheet)
        except (ValueError,RuntimeError) as exc:
            raise ValueError(f'The selected printer does not accept {sheet.width:g} × {sheet.height:g} mm paper. Choose matching stock in Page setup or configure a custom paper size in the printer driver. No pages sent.') from exc
    printer.setFullPage(True)
    printer.setCopyCount(1)
    if not matches():
        raise ValueError('Selected printer changed the requested paper size. No pages sent; configure matching paper or use PDF export.')

def print_labels(parent,sheet,labels):
    # Opening the printer picker is independent of CSV/label preflight.
    # All validation still occurs before any pages are sent to the spooler.
    printer=select_printer(parent)
    if printer is None: return None
    resolved=labels() if callable(labels) else labels
    pages=pages_for(resolved,sheet)
    prepare_selected_printer(printer,sheet)
    if QMessageBox.question(parent,'Actual size',
        f'Print {len(pages)} page(s) on {printer.printerName()} at {sheet.width:g} × {sheet.height:g} mm? The printer may clip content outside its printable area.',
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
