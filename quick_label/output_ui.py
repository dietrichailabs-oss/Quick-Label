"""Sheet setup, unified print preview, and direct native-driver printing."""
from dataclasses import asdict,replace
from PySide6.QtCore import Qt,QMarginsF
from PySide6.QtGui import QPixmap,QPageLayout,QPageSize,QImage
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QFormLayout,QDialogButtonBox,
    QDoubleSpinBox,QSpinBox,QComboBox,QLabel,QScrollArea,QHBoxLayout,QPushButton,
    QMessageBox,QProgressDialog,QApplication,QGroupBox,QSizePolicy)
from PySide6.QtPrintSupport import QPrinter,QPrinterInfo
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

MAX_PRINT_PAGES=10000

def paper_dimensions(size):
    mm=size.size(QPageSize.Unit.Millimeter)
    return mm.width(),mm.height()

def generic_sheet(doc,width,height,single=False):
    """Explicit paper change: reflow the grid, never scale the label."""
    if single:
        return Sheet(width=width,height=height,left=0,right=0,top=0,bottom=0,
                     gap_x=0,gap_y=0,cols=1,rows=1)
    margin,gap=5,2
    cols=max(1,min(100,int((width-2*margin+gap)/(doc.width+gap))))
    rows=max(1,min(100,int((height-2*margin+gap)/(doc.height+gap))))
    return Sheet(width=width,height=height,left=margin,right=margin,top=margin,bottom=margin,
                 gap_x=gap,gap_y=gap,cols=cols,rows=rows)

def matching_page_layouts(sheet,sizes):
    """Prefer driver-defined media IDs rather than generic custom forms."""
    for size in sizes:
        if not size.isValid(): continue
        w,h=paper_dimensions(size)
        for orientation,width,height in ((QPageLayout.Orientation.Portrait,w,h),
                                         (QPageLayout.Orientation.Landscape,h,w)):
            if abs(width-sheet.width)<=.25 and abs(height-sheet.height)<=.25:
                layout=QPageLayout(size,orientation,QMarginsF(),QPageLayout.Unit.Millimeter)
                layout.setMode(QPageLayout.Mode.FullPageMode)
                yield layout

def printer_capabilities(name):
    info=QPrinterInfo.printerInfo(name)
    if info.isNull(): raise ValueError('Selected printer is unavailable. Refresh the printer list.')
    return {
        'sizes':info.supportedPageSizes(),
        'colors':info.supportedColorModes(),
        'default_color':info.defaultColorMode(),
        'resolutions':info.supportedResolutions(),
        'duplex':info.supportedDuplexModes(),
    }

def open_printer(name):
    if not name or name not in QPrinterInfo.availablePrinterNames():
        raise ValueError('Selected printer is unavailable. Refresh the printer list.')
    printer=QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setPrinterName(name)
    if not printer.isValid() or printer.printerName()!=name or printer.outputFormat()!=QPrinter.OutputFormat.NativeFormat:
        raise ValueError('The selected printer could not be opened. Check your printer connection or driver.')
    printer.setDocName('Quick Label')
    return printer

def prepare_selected_printer(printer,sheet,sizes=()):
    """Configure the chosen device only. Refuse mismatched physical size."""
    def matches():
        mm=printer.pageLayout().fullRect(QPageLayout.Unit.Millimeter)
        return abs(mm.width()-sheet.width)<=.25 and abs(mm.height()-sheet.height)<=.25
    if not matches():
        for layout in matching_page_layouts(sheet,sizes):
            if printer.setPageLayout(layout) and matches(): break
        if not matches():
            try: configure_device(printer,sheet)
            except (ValueError,RuntimeError) as exc:
                raise ValueError(f'The selected printer does not accept {sheet.width:g} × {sheet.height:g} mm paper. Choose matching stock or configure a custom paper size in the driver. No pages sent.') from exc
    printer.setFullPage(True)
    # Copies are generated once by the application, not multiplied by the driver.
    printer.setCopyCount(1)
    if not matches():
        raise ValueError('Selected printer changed the requested paper size. No pages sent; configure matching paper or use PDF export.')

def print_job_pages(pages,copies,duplex):
    if type(copies) is not int or not 1<=copies<=100 or not pages or len(pages)*copies>MAX_PRINT_PAGES:
        raise ValueError(f'Print job must contain 1–{MAX_PRINT_PAGES:,} pages and 1–100 copies.')
    if duplex not in (None,QPrinter.DuplexMode.DuplexNone) and copies>1 and len(pages)%2:
        raise ValueError('For an odd number of pages, choose one-sided printing or one copy to avoid mixing copies on the same sheet.')
    return pages*copies

class PrintPreviewDialog(QDialog):
    """Unified printer selection, paper controls and actual-size page preview."""
    def __init__(self,parent,sheet,labels,print_mode=False,allow_page_setup=True):
        super().__init__(parent)
        self.setWindowTitle('Quick Label — Print' if print_mode else 'Quick Label — Print preview')
        self.resize(1060 if print_mode else 880,740)
        self.sheet=sheet; self.original_sheet=sheet; self.labels=labels
        self.pages=pages_for(labels,sheet); self.print_mode=print_mode
        self.allow_page_setup=allow_page_setup
        self.selected_printer=None; self.selected_pages=None; self.capabilities={}
        self._paper_state=(0,int(sheet.width>sheet.height))
        layout=QVBoxLayout(self)
        self.summary=QLabel(); self.summary.setWordWrap(True); layout.addWidget(self.summary)
        body=QHBoxLayout(); layout.addLayout(body,1)
        if print_mode:
            settings_scroll=QScrollArea(); settings_scroll.setWidgetResizable(True)
            settings_scroll.setMinimumWidth(255); settings_scroll.setMaximumWidth(360)
            from PySide6.QtWidgets import QWidget
            settings=QWidget(); settings_scroll.setWidget(settings)
            side=QVBoxLayout(settings); body.addWidget(settings_scroll)
            form=QFormLayout(); form.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows); side.addLayout(form)
            self.printer=QComboBox(); self.printer.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            self.printer.setMinimumContentsLength(12); form.addRow('Printer',self.printer)
            self.refresh_btn=QPushButton('Refresh printers'); self.refresh_btn.clicked.connect(self.refresh_printers); form.addRow(self.refresh_btn)
            self.paper=QComboBox(); self.paper.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            self.paper.setMinimumContentsLength(12); form.addRow('Paper',self.paper)
            self.orientation=QComboBox(); self.orientation.addItems(['Portrait','Landscape']); form.addRow('Orientation',self.orientation)
            self.setup_btn=QPushButton('Page setup…'); self.setup_btn.clicked.connect(self.change_sheet); form.addRow(self.setup_btn)
            for widget in (self.paper,self.orientation,self.setup_btn): widget.setEnabled(allow_page_setup)
            paper_note=QLabel('Changing paper or orientation reflows labels at their original size. Use Page setup for exact stock, margins and calibration.')
            paper_note.setWordWrap(True); side.addWidget(paper_note)
            self.copies=QSpinBox(); self.copies.setRange(1,100); form.addRow('Page-set copies',self.copies)
            self.color=QComboBox(); form.addRow('Color mode',self.color)
            advanced=QGroupBox('Advanced printer settings'); af=QFormLayout(advanced)
            af.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
            self.resolution=QComboBox(); af.addRow('Resolution',self.resolution)
            self.duplex=QComboBox(); af.addRow('Sides',self.duplex)
            side.addWidget(advanced)
            detail=QLabel('Available settings come from the selected driver. Other device-specific preferences can be configured in system printer settings.')
            detail.setWordWrap(True); side.addWidget(detail)
            self.feedback=QLabel(); self.feedback.setWordWrap(True); self.feedback.setTextFormat(Qt.TextFormat.PlainText); side.addWidget(self.feedback)
            side.addStretch()
        preview_layout=QVBoxLayout(); body.addLayout(preview_layout,1)
        head=QHBoxLayout(); preview_layout.addLayout(head)
        head.addWidget(QLabel('Page')); self.page=QSpinBox(); head.addWidget(self.page); head.addStretch()
        scroll=QScrollArea(); scroll.setWidgetResizable(True); preview_layout.addWidget(scroll,1)
        self.image=QLabel(); self.image.setAlignment(Qt.AlignmentFlag.AlignCenter); scroll.setWidget(self.image)
        if print_mode:
            note=QLabel('Actual-size printing; the screen preview is scaled. Confirm matching stock in the selected printer. Driver margins may clip content.')
            note.setWordWrap(True); layout.addWidget(note)
        controls=QHBoxLayout(); controls.addStretch(); layout.addLayout(controls)
        self.cancel_btn=QPushButton('Cancel' if print_mode else 'Close')
        self.cancel_btn.clicked.connect(self.reject); controls.addWidget(self.cancel_btn)
        if print_mode:
            self.print_btn=QPushButton('Print'); self.print_btn.setObjectName('primary')
            self.print_btn.clicked.connect(self.confirm_print); controls.addWidget(self.print_btn)
            self.printer.currentIndexChanged.connect(self.printer_changed)
            self.paper.currentIndexChanged.connect(self.paper_changed)
            self.orientation.currentIndexChanged.connect(self.apply_paper_selection)
            self.color.currentIndexChanged.connect(self.render_current)
            self.copies.valueChanged.connect(self.update_summary)
            self.refresh_printers()
        self.page.valueChanged.connect(self.render_page)
        self.refresh_preview()

    def refresh_printers(self,*_):
        previous=self.printer.currentData()
        names=QPrinterInfo.availablePrinterNames()
        default=QPrinterInfo.defaultPrinterName()
        self.printer.blockSignals(True)
        self.printer.clear()
        for name in names: self.printer.addItem(name,name)
        wanted=previous if previous in names else default
        self.printer.setCurrentIndex(max(0,self.printer.findData(wanted)) if names else -1)
        self.printer.blockSignals(False)
        self.printer_changed()

    def printer_changed(self,*_):
        self.capabilities={}
        self.feedback.clear()
        name=self.printer.currentData()
        if name:
            try: self.capabilities=printer_capabilities(name)
            except (ValueError,RuntimeError) as exc: self.feedback.setText(str(exc))
        else:
            self.feedback.setText('No printers available. Add or enable a printer in system settings, then refresh. Preview and PDF export remain available.')
        self.print_btn.setEnabled(bool(name and self.capabilities))
        self.color.blockSignals(True); self.color.clear()
        colors=self.capabilities.get('colors',[])
        for title,mode in [('Color',QPrinter.ColorMode.Color),('Grayscale',QPrinter.ColorMode.GrayScale)]:
            if mode in colors: self.color.addItem(title,mode)
        if not self.color.count(): self.color.addItem('Driver default',None)
        index=self.color.findData(self.capabilities.get('default_color'))
        self.color.setCurrentIndex(max(0,index)); self.color.blockSignals(False)
        self.resolution.clear(); self.resolution.addItem('Driver default',None)
        for dpi in sorted(set(self.capabilities.get('resolutions',[]))):
            if dpi>0: self.resolution.addItem(f'{dpi} DPI',dpi)
        self.duplex.clear(); self.duplex.addItem('One-sided',QPrinter.DuplexMode.DuplexNone)
        for title,mode in [('Two-sided · long edge',QPrinter.DuplexMode.DuplexLongSide),
                           ('Two-sided · short edge',QPrinter.DuplexMode.DuplexShortSide)]:
            if mode in self.capabilities.get('duplex',[]): self.duplex.addItem(title,mode)
        self.populate_paper()
        self.render_current()

    def populate_paper(self):
        # Printer changes preserve the current exact sheet and label positions.
        self.original_sheet=self.sheet
        self.paper.blockSignals(True); self.orientation.blockSignals(True)
        self.paper.clear()
        self.paper.addItem(f'Current layout ({self.sheet.width:g} × {self.sheet.height:g} mm)',('current',self.sheet.width,self.sheet.height))
        doc=self.labels[0]
        self.paper.addItem('Single label',('single',doc.width,doc.height))
        self.paper.addItem('US Letter',('standard',215.9,279.4))
        self.paper.addItem('A4',('standard',210.,297.))
        known={(round(215.9,1),round(279.4,1)),(210.,297.)}
        for size in self.capabilities.get('sizes',[]):
            if not size.isValid(): continue
            w,h=paper_dimensions(size)
            key=tuple(sorted((round(w,1),round(h,1))))
            if key in known or min(w,h)<1 or max(w,h)>1000: continue
            known.add(key)
            self.paper.addItem(f'{size.name()} ({w:g} × {h:g} mm)',('standard',w,h))
        self.paper.setCurrentIndex(0)
        self.orientation.setCurrentIndex(int(self.sheet.width>self.sheet.height))
        self._paper_state=(0,self.orientation.currentIndex())
        self.paper.blockSignals(False); self.orientation.blockSignals(False)

    def paper_changed(self,*_):
        choice=self.paper.currentData()
        if not choice: return
        kind,w,h=choice
        self.orientation.blockSignals(True)
        self.orientation.setCurrentIndex(int(w>h))
        self.orientation.blockSignals(False)
        self.apply_paper_selection()

    def apply_paper_selection(self,*_):
        choice=self.paper.currentData()
        if not choice: return
        kind,w,h=choice
        width,height=(max(w,h),min(w,h)) if self.orientation.currentIndex() else (min(w,h),max(w,h))
        if kind=='current' and (width,height)==(self.original_sheet.width,self.original_sheet.height):
            sheet=self.original_sheet
        else:
            sheet=generic_sheet(self.labels[0],width,height,single=kind=='single')
        try: pages=pages_for(self.labels,sheet)
        except (ValueError,OSError,RuntimeError,MemoryError) as exc:
            self.feedback.setText(f'Paper layout unchanged: {exc}')
            self.paper.blockSignals(True); self.orientation.blockSignals(True)
            self.paper.setCurrentIndex(self._paper_state[0]); self.orientation.setCurrentIndex(self._paper_state[1])
            self.paper.blockSignals(False); self.orientation.blockSignals(False)
            return
        self.sheet=sheet; self.pages=pages; self._paper_state=(self.paper.currentIndex(),self.orientation.currentIndex())
        self.feedback.clear(); self.refresh_preview()

    def update_summary(self,*_):
        copies=self.copies.value() if self.print_mode else 1
        self.summary.setText(f'{self.sheet.width:g} × {self.sheet.height:g} mm · {len(self.labels)} labels · {len(self.pages)} page(s) per set · {len(self.pages)*copies} output page(s)')

    def refresh_preview(self):
        self.update_summary()
        self.page.blockSignals(True)
        self.page.setRange(1,len(self.pages)); self.page.setValue(1)
        self.page.setSuffix(f' / {len(self.pages)}')
        self.page.blockSignals(False)
        self.render_page(1)

    def render_current(self,*_):
        self.render_page(max(1,self.page.value()))

    def render_page(self,n):
        dpi=min(144,max(36,int(620*25.4/max(self.sheet.width,self.sheet.height))))
        image=raster_page(self.sheet,self.pages[n-1],dpi)
        if self.print_mode and self.color.currentData()==QPrinter.ColorMode.GrayScale:
            image=image.convertToFormat(QImage.Format.Format_Grayscale8)
        self.image.setPixmap(QPixmap.fromImage(image))

    def change_sheet(self):
        dlg=SheetDialog(replace(self.labels[0],sheet=self.sheet),self)
        if dlg.exec()!=QDialog.DialogCode.Accepted: return
        try:
            sheet=dlg.sheet(); pages=pages_for(self.labels,sheet)
        except (ValueError,OSError,RuntimeError,MemoryError) as exc:
            self.feedback.setText(str(exc)); return
        self.sheet=sheet; self.pages=pages; self.populate_paper()
        self.feedback.clear(); self.refresh_preview()

    def confirm_print(self):
        # Nothing is spooled from this dialog. All controls are validated
        # against the selected current driver before accepting the print job.
        self.feedback.clear()
        try:
            name=self.printer.currentData()
            caps=printer_capabilities(name) if name else {}
            color=self.color.currentData(); dpi=self.resolution.currentData(); duplex=self.duplex.currentData()
            if color is not None and color not in caps.get('colors',[]): raise ValueError('Selected color mode is no longer available. Refresh printers.')
            if dpi is not None and dpi not in caps.get('resolutions',[]): raise ValueError('Selected resolution is no longer available. Refresh printers.')
            if duplex!=QPrinter.DuplexMode.DuplexNone and duplex not in caps.get('duplex',[]): raise ValueError('Selected two-sided mode is no longer available. Refresh printers.')
            job=print_job_pages(self.pages,self.copies.value(),duplex)
            printer=open_printer(name)
            if dpi is not None: printer.setResolution(dpi)
            if color is not None:
                printer.setColorMode(color)
                if printer.colorMode()!=color: raise ValueError('Printer rejected the selected color mode. No pages sent.')
            printer.setDuplex(duplex)
            if printer.duplex()!=duplex: raise ValueError('Printer rejected the selected one/two-sided mode. No pages sent.')
            prepare_selected_printer(printer,self.sheet,caps.get('sizes',[]))
            # Validate after layout setup too; some drivers reset settings.
            if color is not None and printer.colorMode()!=color: raise ValueError('Printer changed the selected color mode. No pages sent.')
            if printer.duplex()!=duplex: raise ValueError('Printer changed the selected one/two-sided mode. No pages sent.')
            if dpi is not None and printer.resolution()!=dpi: raise ValueError('Printer did not accept the requested resolution. Use driver default.')
            self.selected_printer=printer; self.selected_pages=job
        except (ValueError,OSError,RuntimeError,MemoryError) as exc:
            self.feedback.setText(str(exc)); return
        self.accept()

def preview(parent,sheet,labels):
    PrintPreviewDialog(parent,sheet,labels).exec()

def preview_and_print(parent,sheet,labels,allow_page_setup=True):
    resolved=labels() if callable(labels) else labels
    dlg=PrintPreviewDialog(parent,sheet,resolved,print_mode=True,allow_page_setup=allow_page_setup)
    if dlg.exec()!=QDialog.DialogCode.Accepted or dlg.selected_printer is None: return None
    return spool_pages(parent,dlg.selected_printer,dlg.sheet,dlg.selected_pages)

def spool_pages(parent,printer,sheet,pages):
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
