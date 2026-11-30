"""Quick Label desktop interface: local documents and physical label design."""
from __future__ import annotations
from copy import deepcopy
from pathlib import Path
from dataclasses import replace
import sys, csv

from PySide6.QtCore import Qt,QSettings,QTimer,QStandardPaths,QSize
from PySide6.QtGui import QAction,QKeySequence,QShortcut,QColor
from PySide6.QtWidgets import (QApplication,QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,
    QFormLayout,QLabel,QPushButton,QToolButton,QFrame,QScrollArea,QComboBox,QDoubleSpinBox,
    QSpinBox,QLineEdit,QPlainTextEdit,QCheckBox,QFontComboBox,QColorDialog,QListWidget,
    QFileDialog,QMessageBox,QInputDialog,QDialog,QSplitter,QSizePolicy,QMenu)

from . import __version__
from .model import Document,Element,TEMPLATES,import_image
from .presets import STOCK_PRESETS,design_template
from .batch import read_csv,generate,batch_plan,TOKEN
from .codes import BARCODE_HELP,BARCODE_EXAMPLES,RETAIL_LENGTHS,validated_value,complete_check_digit
from .canvas import Canvas
from .chrome import TitleBar,WindowBorder
from .branding import application_icon
from .csv_ui import CsvDialog
from .output_ui import SheetDialog,preview,preview_and_print
from .render import export_pdf,export_png,single_sheet,code_palette,code_geometry
from .storage import LocalLibrary
from .qr_ui import QRDialog
from .calibration import calibration_labels
from datetime import datetime

DARK = """
QWidget { background: #101923; color: #edf5ff; font-size: 13px; }
QFrame#panel, QWidget#titleBar { background: #192636; border-radius: 8px; }
QFrame#panel QLabel, QFrame#panel QCheckBox, QWidget#titleBar QLabel { background: transparent; }
QLabel#section { color: #83bdff; font-weight: 700; font-size: 12px; }
QLabel#appTitle { color: #f0f6ff; font-weight: 700; font-size: 15px; }
QPushButton, QToolButton { background: #25374b; border: 1px solid transparent; border-radius: 5px; padding: 7px 10px; }
QPushButton:hover, QToolButton:hover { background: #354d65; }
QPushButton:disabled, QToolButton:disabled { color: #718297; }
QPushButton#primary { background: #1967bf; color: white; font-weight: 600; }
QToolButton#closeWindow:hover { background: #c42b3a; color: white; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QListWidget, QTableView { background: #101c29; border: 1px solid #3a5067; border-radius: 4px; padding: 3px; selection-background-color: #246bbb; }
QScrollArea { border: 0; background: #303b49; }
QScrollArea#commandStrip, QWidget#commandStripBody { background: #101923; }
QWidget#commandStripBody QPushButton, QWidget#commandStripBody QToolButton { padding: 5px 8px; }
QHeaderView::section { background: #25374b; padding: 4px; }
QStatusBar { background: #192636; color: #b5c8dc; }
QSplitter::handle { background: #101923; }
"""
LIGHT = """
QWidget { background: #f4f6fa; color: #192b3b; font-size: 13px; }
QFrame#panel, QWidget#titleBar { background: #e5edf6; border-radius: 8px; }
QFrame#panel QLabel, QFrame#panel QCheckBox, QWidget#titleBar QLabel { background: transparent; }
QLabel#section { color: #205a96; font-weight: 700; font-size: 12px; }
QLabel#appTitle { color: #15324f; font-size: 15px; font-weight: 700; }
QPushButton, QToolButton { background: #d3e0ee; border: 1px solid transparent; border-radius: 5px; padding: 7px 10px; }
QPushButton:hover, QToolButton:hover { background: #bad4ec; }
QPushButton:disabled, QToolButton:disabled { color: #8796a5; }
QPushButton#primary { background: #1967bf; color: white; font-weight: 600; }
QToolButton#closeWindow:hover { background: #c42b3a; color: white; }
QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox, QListWidget, QTableView { background: white; border: 1px solid #b6c8d9; border-radius: 4px; padding: 3px; selection-background-color: #2974c6; selection-color: white; }
QScrollArea { border: 0; background: #e4e9ef; }
QScrollArea#commandStrip, QWidget#commandStripBody { background: #f4f6fa; }
QWidget#commandStripBody QPushButton, QWidget#commandStripBody QToolButton { padding: 5px 8px; }
QHeaderView::section { background: #d3e0ee; padding: 4px; }
QStatusBar { background: #e5edf6; color: #42566b; }
"""

def heading(text):
    label=QLabel(text); label.setObjectName('section'); return label

def button(text,slot,primary=False):
    b=QPushButton(text)
    if primary: b.setObjectName('primary')
    b.clicked.connect(slot)
    return b

class PropertySpinBox(QDoubleSpinBox):
    """Use typing or arrow buttons to edit; wheel events scroll the panel."""
    def wheelEvent(self,event):
        event.ignore()

def spin(lo,hi,decimals=2):
    box=PropertySpinBox(); box.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    box.setRange(lo,hi); box.setDecimals(decimals); return box

def integer(lo,hi,value=1):
    box=QSpinBox(); box.setRange(lo,hi); box.setValue(value); return box

def choose_color(parent,field):
    c=QColorDialog.getColor(QColor(field.text()),parent,'Select color')
    if c.isValid(): field.setText(c.name())

def color_row(parent):
    w=QWidget(); l=QHBoxLayout(w); l.setContentsMargins(0,0,0,0)
    value=QLineEdit('#000000'); value.setMaxLength(7)
    l.addWidget(value); b=button('…',lambda:choose_color(parent,value)); b.setFixedWidth(30); l.addWidget(b)
    return w,value

def inventory_sample():
    return Document(101.6,76.2,elements=[
        Element(x=6,y=5,width=89,height=10,text='INVENTORY LABEL',font_size=16,bold=True,align='center'),
        Element(kind='line',x=7,y=17,width=87,height=.6,foreground='#8a929c'),
        Element(x=7,y=21,width=88,height=13,text='Part: DAL-10482\nLocation: A-03-02',font_size=12),
        Element(kind='barcode',x=7,y=38,width=87,height=29,text='DAL-10482',font_size=10),
    ])

class CommandStrip(QScrollArea):
    """Keep every action reachable without imposing the row's full width."""
    def __init__(self):
        super().__init__()
        self.setObjectName('commandStrip')
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Fixed)
        self.body=QWidget(); self.body.setObjectName('commandStripBody')
        self.row=QHBoxLayout(self.body); self.row.setContentsMargins(0,0,0,0)
        self.row.setSpacing(5)
        self.setWidget(self.body)
    def strip_height(self):
        return max(32,self.body.sizeHint().height())+self.horizontalScrollBar().sizeHint().height()+2
    def minimumSizeHint(self):
        return QSize(0,self.strip_height())
    def sizeHint(self):
        return QSize(self.body.sizeHint().width(),self.strip_height())
    def sync_height(self):
        self.body.ensurePolished()
        self.row.activate()
        self.setFixedHeight(self.strip_height())

class Window(QMainWindow):
    def __init__(self,native_frame=False,library_root=None):
        super().__init__()
        self.setWindowTitle('Quick Label')
        self.setWindowIcon(application_icon())
        self.resize(1250,800); self.setMinimumSize(850,540)
        if not native_frame:
            self.setWindowFlag(Qt.WindowType.FramelessWindowHint,True)
        self.native_frame=native_frame
        self.settings=QSettings('Dietrich AI Labs','Quick Label')
        self.library=None
        self.library_error=None
        try:
            root=library_root or QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
            if not root: raise OSError('Local application data path unavailable')
            self.library=LocalLibrary(root)
        except OSError as exc: self.library_error=str(exc)
        self.last_recovery=None
        self.dark=self.settings.value('theme','dark')!='light'
        self.units='in' if self.settings.value('units','mm')=='in' else 'mm'
        self.doc=Document(101.6,76.2); self.path=None; self.saved=self.doc.dumps()
        self.undo_items=[]; self.redo_items=[]; self.drag_before=None
        self.headers=[]; self.records=[]; self.indices=[]
        self.printer='Not selected'
        self.loading=False
        root=QWidget(); self.setCentralWidget(root)
        outer=QVBoxLayout(root); outer.setContentsMargins(10,8,10,8); outer.setSpacing(9)
        if not native_frame:
            self.titlebar=TitleBar(self); outer.addWidget(self.titlebar)
            self.window_border=WindowBorder(self,root)
        self.command_strip=CommandStrip(); outer.addWidget(self.command_strip)
        toolbar=self.command_strip.row
        for label,slot in [('New',self.new),('Open',self.open),('Save',self.save),
            ('Import CSV',self.import_csv),('Page setup',self.page_setup),('Preview',self.preview)]:
            toolbar.addWidget(button(label,slot))
        export=QToolButton(); export.setText('Export ▾'); export.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        export_menu=QMenu(export); export.setMenu(export_menu); toolbar.addWidget(export)
        export_menu.addAction('PDF',self.pdf); export_menu.addAction('PNG',self.png)
        toolbar.addStretch()
        toolbar.addWidget(button('Print',self.print,True))
        toolbar.addWidget(button('Theme',self.toggle_theme))
        extras=QToolButton(); extras.setText('More ▾'); extras.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        menu=QMenu(extras); extras.setMenu(menu); toolbar.addWidget(extras)
        for name,slot in [('Save As',self.save_as),('Recent projects',self.recent_projects),('Save as custom template',self.save_template),
                          ('Manage custom templates',self.template_library),('Recover unsaved work',self.recover),
                          ('Calibration sheet preview',self.calibration_preview),('Export calibration PDF',self.calibration_pdf),
                          ('Print calibration sheet',self.calibration_print)]:
            menu.addAction(name,slot)
        self.design_strip=CommandStrip(); outer.addWidget(self.design_strip)
        second=self.design_strip.row
        self.undo_btn=button('Undo',self.undo); self.redo_btn=button('Redo',self.redo)
        second.addWidget(self.undo_btn); second.addWidget(self.redo_btn)
        self.grid=QCheckBox('Grid'); self.grid.setChecked(True); second.addWidget(self.grid)
        self.snap=QCheckBox('Snap (2 mm)'); self.snap.setChecked(True); second.addWidget(self.snap)
        self.guides=QCheckBox('Guides'); self.guides.setChecked(True); second.addWidget(self.guides)
        second.addStretch()
        second.addWidget(QLabel('Zoom'))
        self.zoom=integer(25,400,100); self.zoom.setSingleStep(25); self.zoom.setSuffix('%')
        second.addWidget(self.zoom); second.addWidget(button('Fit',self.fit))
        self.unit=QComboBox(); self.unit.addItems(['mm','in']); self.unit.setCurrentText(self.units); second.addWidget(self.unit)
        split=QSplitter(Qt.Orientation.Horizontal); split.setChildrenCollapsible(False); outer.addWidget(split,1)
        left_scroll=QScrollArea(); left_scroll.setWidgetResizable(True)
        left_scroll.setMinimumWidth(165); left_scroll.setMaximumWidth(260)
        left=QFrame(); left.setObjectName('panel')
        ll=QVBoxLayout(left); ll.addWidget(heading('ADD ELEMENT'))
        for text,kind in [('Text','text'),('Barcode','barcode'),('QR code','qr'),('Image','image'),
                          ('Rectangle','rectangle'),('Circle','circle'),('Line','line')]:
            ll.addWidget(button(text,lambda checked=False,k=kind:self.add(k)))
        ll.addWidget(heading('TEMPLATES'))
        self.templates=QComboBox(); self.templates.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.templates.setMinimumContentsLength(12)
        self.templates.addItems(['Inventory example (4 × 3 in)',*TEMPLATES,*STOCK_PRESETS])
        self.templates.view().setMinimumWidth(350)
        self.templates.setToolTip(self.templates.currentText()); self.templates.currentTextChanged.connect(self.templates.setToolTip)
        ll.addWidget(self.templates); ll.addWidget(button('Use template',self.template))
        ll.addWidget(heading('LAYERS'))
        self.layers=QListWidget(); ll.addWidget(self.layers,1)
        order=QHBoxLayout(); order.addWidget(button('Up',lambda:self.layer(1))); order.addWidget(button('Down',lambda:self.layer(-1)))
        ll.addLayout(order); ll.addWidget(button('Delete selected',self.delete))
        left_scroll.setWidget(left); split.addWidget(left_scroll)
        self.canvas=Canvas(self.doc)
        self.canvas.set_units(self.units)
        self.snap.setText('Snap (1/8 in)' if self.units=='in' else 'Snap (2 mm)')
        self.scroll=QScrollArea(); self.scroll.setWidgetResizable(True); self.scroll.setMinimumSize(160,150); self.scroll.setWidget(self.canvas)
        split.addWidget(self.scroll)
        self.right_scroll=QScrollArea(); right_scroll=self.right_scroll; right_scroll.setWidgetResizable(True); right_scroll.setMinimumWidth(245); right_scroll.setMaximumWidth(355)
        right=QFrame(); right.setObjectName('panel'); rp=QVBoxLayout(right)
        rp.addWidget(heading('LABEL PROPERTIES'))
        form=QFormLayout(); rp.addLayout(form)
        self.dw=spin(.01,1000,6); self.dh=spin(.01,1000,6)
        form.addRow('Width',self.dw); form.addRow('Height',self.dh)
        w,self.doc_color=color_row(self); form.addRow('Background',w)
        rp.addWidget(button('Apply label settings',self.apply_document))
        rp.addWidget(heading('ELEMENT PROPERTIES'))
        self.element_panel=QWidget(); ef=QFormLayout(self.element_panel); ef.setContentsMargins(0,0,0,0)
        ef.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        ef.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        self.fields={}
        for key,label,lo,hi in [('x','X',-1000,1000),('y','Y',-1000,1000),('width','Width',.001,1000),
                ('height','Height',.001,1000),('rotation','Rotation',-360,360),('font_size','Font size (pt)',1,300)]:
            box=spin(lo,hi,3 if key in ('x','y','width','height') else 1); self.fields[key]=box; ef.addRow(label,box)
        self.text=QPlainTextEdit(); self.text.setMaximumHeight(85); ef.addRow('Content',self.text)
        self.qr_builder=button('Configure QR content',self.configure_qr); ef.addRow(self.qr_builder)
        self.font=QFontComboBox(); self.font.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.font.setMinimumContentsLength(10); ef.addRow('Font',self.font)
        self.bold=QCheckBox('Bold'); self.italic=QCheckBox('Italic')
        fmt=QWidget(); fl=QHBoxLayout(fmt); fl.setContentsMargins(0,0,0,0); fl.addWidget(self.bold); fl.addWidget(self.italic)
        ef.addRow('Style',fmt)
        self.align=QComboBox(); self.align.addItems(['left','center','right']); ef.addRow('Align',self.align)
        self.barcode=QComboBox(); self.barcode.addItems(['Code128','Code39','UPC-A','EAN-13','EAN-8']); ef.addRow('Barcode',self.barcode)
        self.barcode_help=QLabel(); self.barcode_help.setWordWrap(True); self.barcode_help.setTextFormat(Qt.TextFormat.PlainText); ef.addRow(self.barcode_help)
        self.barcode_example_btn=button('Use test example',self.use_barcode_example); ef.addRow(self.barcode_example_btn)
        self.check_digit_btn=button('Calculate check digit',self.add_check_digit); ef.addRow(self.check_digit_btn)
        self.barcode.currentTextChanged.connect(self.barcode_type_changed)
        self.text.textChanged.connect(self.update_barcode_help)
        w,self.foreground=color_row(self); ef.addRow('Foreground',w)
        w,self.background=color_row(self); ef.addRow('Fill color',w)
        self.filled=QCheckBox('Filled'); ef.addRow(self.filled)
        self.apply_element_btn=button('Apply element settings',self.apply_element,True)
        ef.addRow(self.apply_element_btn)
        self.apply_feedback=QLabel(); self.apply_feedback.setWordWrap(True)
        self.apply_feedback.setTextFormat(Qt.TextFormat.PlainText); ef.addRow(self.apply_feedback)
        self.background.setToolTip('Enable Filled to show the background color, including QR and barcodes. Codes require strong contrast.')
        self.filled.setToolTip('Enable the element background or shape fill.')
        rp.addWidget(self.element_panel)
        rp.addWidget(heading('BATCH & COPIES'))
        self.csv_label=QLabel('No CSV loaded'); self.csv_label.setTextFormat(Qt.TextFormat.PlainText); self.csv_label.setWordWrap(True); rp.addWidget(self.csv_label)
        row=QHBoxLayout(); row.addWidget(button('Records',self.choose_records)); row.addWidget(button('Clear CSV',self.clear_csv)); rp.addLayout(row)
        form=QFormLayout(); rp.addLayout(form)
        self.field=QComboBox(); self.field.addItem('Sequence {{#}}','#'); form.addRow('CSV field',self.field)
        self.insert_field_btn=button('Insert field token',self.insert_field)
        form.addRow(self.insert_field_btn)
        self.copies=integer(1,1000); self.sequence=integer(0,1_000_000,1)
        self.quantity=QComboBox(); self.quantity.addItem('Fixed copies',None)
        form.addRow('Quantity from CSV',self.quantity)
        form.addRow('Copies / record',self.copies); form.addRow('Sequence start',self.sequence)
        self.batch_count=QLabel(); self.batch_count.setWordWrap(True); self.batch_count.setTextFormat(Qt.TextFormat.PlainText)
        rp.addWidget(self.batch_count)
        self.quantity.currentIndexChanged.connect(self.batch_count_refresh)
        self.copies.valueChanged.connect(self.batch_count_refresh)
        self.batch_count_refresh()
        rp.addStretch()
        right_scroll.setWidget(right); split.addWidget(right_scroll)
        split.setStretchFactor(0,0); split.setStretchFactor(1,1); split.setStretchFactor(2,0); split.setSizes([195,680,295])
        self.statusBar().setSizeGripEnabled(True)
        self.canvas.selected.connect(self.select)
        self.canvas.edit_started.connect(self.drag_start); self.canvas.edit_finished.connect(self.drag_end)
        self.canvas.zoom_requested.connect(lambda step:self.zoom.setValue(self.zoom.value()+step))
        self.layers.currentRowChanged.connect(self.select)
        self.grid.toggled.connect(self.grid_changed); self.snap.toggled.connect(self.snap_changed); self.guides.toggled.connect(self.guides_changed)
        self.zoom.valueChanged.connect(self.zoom_changed); self.unit.currentTextChanged.connect(self.unit_changed)
        for key,slot in [('Ctrl+N',self.new),('Ctrl+O',self.open),('Ctrl+S',self.save),('Ctrl+Shift+S',self.save_as),
                         ('Ctrl+P',self.print),('Ctrl+Z',self.undo),('Ctrl+Y',self.redo)]:
            sc=QShortcut(QKeySequence(key),self); sc.activated.connect(slot)
        self.apply_theme(); self.refresh(-1)
        self.recovery_timer=QTimer(self); self.recovery_timer.setInterval(15000)
        self.recovery_timer.timeout.connect(self.autosave); self.recovery_timer.start()

    def error(self,exc):
        QMessageBox.warning(self,'Quick Label',str(exc))

    def snapshot(self): return deepcopy(self.doc)
    def record(self,before):
        if before==self.doc: return
        self.undo_items.append(before); self.undo_items=self.undo_items[-40:]; self.redo_items.clear()
    def dirty(self):
        try: return self.doc.dumps()!=self.saved
        except (ValueError,TypeError): return True
    def refresh(self,index=None):
        if index is None: index=self.canvas.index
        self.canvas.doc=self.doc; self.canvas.index=index if 0<=index<len(self.doc.elements) else -1
        self.canvas.refresh()
        self.loading=True
        try:
            self.layers.clear()
            for n,e in enumerate(self.doc.elements,1):
                short=e.text.replace('\n',' ')[:25] if e.kind in ('text','barcode','qr') else ''
                self.layers.addItem(f'{n}. {e.kind.title()} {short}')
            self.layers.setCurrentRow(self.canvas.index)
            self.dw.setValue(self.display_value(self.doc.width)); self.dh.setValue(self.display_value(self.doc.height))
            self.dw.setSuffix(' '+self.units); self.dh.setSuffix(' '+self.units)
            self.doc_color.setText(self.doc.background)
            self.load_element()
        finally: self.loading=False
        self.update_status()

    def display_value(self,mm): return mm/25.4 if self.units=='in' else mm
    def mm(self,display): return display*25.4 if self.units=='in' else display
    def unit_changed(self,value):
        self.units=value; self.settings.setValue('units',value); self.canvas.set_units(value)
        self.snap.setText('Snap (1/8 in)' if value=='in' else 'Snap (2 mm)'); self.refresh()
    def update_status(self):
        name=self.path.name if self.path else 'Untitled'
        modified=self.dirty()
        self.setWindowTitle(f'Quick Label — {name}'+(' *' if modified else ''))
        if not self.native_frame: self.titlebar.title.setText(f'Quick Label  ·  {name}'+(' *' if modified else ''))
        self.statusBar().showMessage(f'{self.display_value(self.doc.width):.3f} × {self.display_value(self.doc.height):.3f} {self.units}   |   Zoom {self.zoom.value()}%   |   Rulers: {self.units}   |   Printer: {self.printer}')
        self.undo_btn.setEnabled(bool(self.undo_items)); self.redo_btn.setEnabled(bool(self.redo_items))
    def select(self,index):
        if self.loading: return
        self.canvas.index=index if 0<=index<len(self.doc.elements) else -1
        self.loading=True
        try:
            self.layers.setCurrentRow(self.canvas.index); self.load_element()
        finally: self.loading=False
        self.canvas.update()
    def load_element(self):
        idx=self.canvas.index
        self.element_panel.setEnabled(0<=idx<len(self.doc.elements))
        self.apply_feedback.clear()
        if not 0<=idx<len(self.doc.elements): return
        e=self.doc.elements[idx]
        for k,box in self.fields.items():
            is_size=k in ('x','y','width','height')
            box.setValue(self.display_value(getattr(e,k)) if is_size else getattr(e,k))
            box.setSuffix(' '+self.units if is_size else ('°' if k=='rotation' else ' pt'))
        self.text.setPlainText(e.text)
        from PySide6.QtGui import QFont
        self.font.setCurrentFont(QFont(e.font))
        self.bold.setChecked(e.bold); self.italic.setChecked(e.italic); self.align.setCurrentText(e.align)
        self.barcode.setCurrentText(e.barcode); self.barcode.setEnabled(e.kind=='barcode')
        self.qr_builder.setEnabled(e.kind=='qr')
        self.update_barcode_help()
        self.foreground.setText(e.foreground); self.background.setText(e.background); self.filled.setChecked(e.filled)
    def update_barcode_help(self,*_):
        idx=self.canvas.index
        active=0<=idx<len(self.doc.elements) and self.doc.elements[idx].kind=='barcode'
        for widget in (self.barcode_help,self.barcode_example_btn,self.check_digit_btn):
            widget.setVisible(active)
        if not active: return
        fmt=self.barcode.currentText(); value=self.text.toPlainText()
        info=BARCODE_HELP[fmt]
        self.check_digit_btn.setVisible(fmt in RETAIL_LENGTHS)
        self.check_digit_btn.setEnabled(fmt in RETAIL_LENGTHS and len(value)==RETAIL_LENGTHS[fmt]-1 and value.isascii() and value.isdigit())
        if TOKEN.search(value):
            info+=' Mapped CSV values must satisfy this format.'
        else:
            try: validated_value(fmt,value)
            except ValueError as exc: info+=' Invalid content: '+str(exc)+'. Use a test example or enter valid data.'
            else: info+=' Content valid.'
        self.barcode_help.setText(info)

    def barcode_type_changed(self,*_):
        self.update_barcode_help()
        if self.loading: return
        idx=self.canvas.index
        if not (0<=idx<len(self.doc.elements) and self.doc.elements[idx].kind=='barcode'): return
        # A format change never substitutes a product identifier on its own.
        fmt=self.barcode.currentText(); value=self.text.toPlainText()
        if TOKEN.search(value): return
        try: validated_value(fmt,value)
        except ValueError:
            if QMessageBox.question(self,'Barcode format',
                BARCODE_HELP[fmt]+'\n\nCurrent content does not match this format. Load a test-only example? Choose No to keep your data and edit it yourself.',
                QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes:
                self.text.setPlainText(BARCODE_EXAMPLES[fmt])

    def use_barcode_example(self):
        idx=self.canvas.index
        if not (0<=idx<len(self.doc.elements) and self.doc.elements[idx].kind=='barcode'): return
        if QMessageBox.question(self,'Test example',
            'Replace the content in the editor with a test-only barcode example? It is not an assigned product identifier. Apply to commit it.',
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes:
            self.text.setPlainText(BARCODE_EXAMPLES[self.barcode.currentText()])

    def add_check_digit(self):
        try: value=complete_check_digit(self.barcode.currentText(),self.text.toPlainText())
        except ValueError as exc: self.error(exc); return
        self.text.setPlainText(value)

    def drag_start(self): self.drag_before=self.snapshot()
    def drag_end(self):
        if self.drag_before is not None:
            self.record(self.drag_before); self.drag_before=None
        self.refresh()
    def grid_changed(self,on): self.canvas.grid=on; self.canvas.update()
    def snap_changed(self,on): self.canvas.snap=on
    def guides_changed(self,on): self.canvas.guides=on; self.canvas.update()
    def zoom_changed(self,value): self.canvas.zoom=value; self.canvas.refresh(); self.update_status()
    def fit(self):
        area=self.scroll.viewport().size()
        value=int(100*min((area.width()-64)/(self.doc.width*96/25.4),(area.height()-64)/(self.doc.height*96/25.4)))
        self.zoom.setValue(max(25,min(400,value)))
    def apply_theme(self):
        self.setStyleSheet(DARK if self.dark else LIGHT); self.canvas.dark=self.dark; self.canvas.update()
        self.command_strip.sync_height(); self.design_strip.sync_height()
    def toggle_theme(self):
        self.dark=not self.dark; self.settings.setValue('theme','dark' if self.dark else 'light'); self.apply_theme()
    def apply_document(self):
        before=self.snapshot()
        try:
            width,height=self.mm(self.dw.value()),self.mm(self.dh.value())
            # Display rounding must not discard exact stock geometry.
            if abs(width-self.doc.width)<0.00002: width=self.doc.width
            if abs(height-self.doc.height)<0.00002: height=self.doc.height
            sheet=self.doc.sheet if (width,height)==(self.doc.width,self.doc.height) else None
            candidate=Document(width,height,self.doc_color.text(),self.doc.elements,sheet)
            candidate.validate()
        except ValueError as exc: self.error(exc); return
        self.doc=candidate; self.record(before); self.refresh()
    def apply_element(self):
        i=self.canvas.index
        if not 0<=i<len(self.doc.elements): return
        values={k:self.mm(b.value()) if k in ('x','y','width','height') else b.value() for k,b in self.fields.items()}
        values.update(text=self.text.toPlainText(),font=self.font.currentFont().family(),bold=self.bold.isChecked(),
                      italic=self.italic.isChecked(),align=self.align.currentText(),barcode=self.barcode.currentText(),
                      foreground=self.foreground.text(),background=self.background.text(),filled=self.filled.isChecked())
        if self.commit_element(i,values,refresh_panel=True):
            element=self.doc.elements[i]
            message='Element settings applied.'
            if element.kind in ('text','rectangle','circle','qr','barcode') and not element.filled:
                message+=' Filled is off; enable it to show the fill color.'
            self.apply_feedback.setText(message)
            self.statusBar().showMessage(message,6000)
            return True
        self.apply_feedback.setText('Settings not applied. Correct the invalid value and try again.')
        return False
    def commit_element(self,i,values,refresh_panel=True):
        before=self.snapshot()
        try:
            candidate=self.snapshot()
            candidate.elements[i]=replace(candidate.elements[i],**values).validate()
            element=candidate.elements[i]
            if element.kind in ('qr','barcode'):
                code_palette(element)
                # Validate literal data and size before committing. CSV tokens
                # are validated per generated record by output preflight.
                if not TOKEN.search(element.text): code_geometry(element)
            candidate.dumps()
        except (ValueError,TypeError) as exc: self.error(exc); return False
        self.doc=candidate; self.record(before)
        if refresh_panel:
            self.refresh(i)
        else:
            # Content operations leave all committed geometry/style unchanged
            # and leave pending non-content edits in the editor for explicit Apply.
            self.canvas.doc=self.doc; self.canvas.update()
            e=self.doc.elements[i]
            short=e.text.replace('\n',' ')[:25]
            item=self.layers.item(i)
            if item is not None: item.setText(f'{i+1}. {e.kind.title()} {short}')
            self.update_status()
        return True
    def apply_content(self):
        i=self.canvas.index
        if not 0<=i<len(self.doc.elements): return False
        return self.commit_element(i,{'text':self.text.toPlainText()},refresh_panel=False)
    def add(self,kind):
        if len(self.doc.elements)>=1000: self.error('Maximum 1,000 elements per project'); return
        before=self.snapshot()
        w=min(max(.1,self.doc.width-2),45); h=min(max(.1,self.doc.height-2),12)
        e=Element(kind=kind,x=min(1,self.doc.width/10),y=min(1,self.doc.height/10),width=w,height=h)
        if kind=='barcode':
            e.text='PART-001'; e.width=min(self.doc.width-e.x,85); e.height=min(self.doc.height-e.y,26)
        elif kind=='qr':
            e.text='Quick Label'; e.width=e.height=min(30,self.doc.width-e.x,self.doc.height-e.y)
        elif kind=='image':
            path,_=QFileDialog.getOpenFileName(self,'Import local image','','Images (*.png *.jpg *.jpeg)')
            if not path: return
            try: e.image=import_image(path)
            except (OSError,ValueError) as exc: self.error(exc); return
            e.height=min(self.doc.height-e.y,30)
        elif kind=='line': e.height=min(h,1)
        elif kind=='circle': e.width=e.height=min(w,h)
        try: e.validate()
        except ValueError as exc: self.error(exc); return
        candidate=Document(self.doc.width,self.doc.height,self.doc.background,[*self.doc.elements,e],self.doc.sheet)
        try: candidate.dumps()
        except (ValueError,TypeError) as exc: self.error(exc); return
        self.doc=candidate; self.record(before); self.refresh(len(self.doc.elements)-1)
    def layer(self,direction):
        i=self.canvas.index; j=i+direction
        if not (0<=i<len(self.doc.elements) and 0<=j<len(self.doc.elements)): return
        before=self.snapshot(); self.doc.elements[i],self.doc.elements[j]=self.doc.elements[j],self.doc.elements[i]
        self.record(before); self.refresh(j)
    def delete(self):
        i=self.canvas.index
        if 0<=i<len(self.doc.elements):
            before=self.snapshot(); del self.doc.elements[i]; self.record(before); self.refresh(-1)
    def undo(self):
        if not self.undo_items: return
        self.redo_items.append(self.snapshot()); self.doc=self.undo_items.pop(); self.refresh(-1)
    def redo(self):
        if not self.redo_items: return
        self.undo_items.append(self.snapshot()); self.doc=self.redo_items.pop(); self.refresh(-1)
    def maybe_save(self):
        if not self.dirty(): return True
        result=QMessageBox.question(self,'Unsaved label','Save your changes before continuing?',
            QMessageBox.StandardButton.Save|QMessageBox.StandardButton.Discard|QMessageBox.StandardButton.Cancel)
        if result==QMessageBox.StandardButton.Cancel: return False
        if result==QMessageBox.StandardButton.Save: return self.save()
        return True
    def replace_doc(self,doc,path=None,modified=False):
        self.clear_recovery()
        self.doc=doc; self.path=Path(path) if path else None
        if self.path: self.remember(self.path)
        self.saved='' if modified else doc.dumps(); self.undo_items.clear(); self.redo_items.clear()
        self.clear_csv(); self.refresh(-1); self.fit()
    def new(self):
        if self.maybe_save(): self.replace_doc(Document(101.6,76.2))
    def template(self):
        if not self.maybe_save(): return
        name=self.templates.currentText()
        if name=='Inventory example (4 × 3 in)': d=inventory_sample()
        else: d=design_template(name)
        self.replace_doc(d,modified=True)
    def open(self):
        if not self.maybe_save(): return
        path,_=QFileDialog.getOpenFileName(self,'Open Quick Label project','','Quick Label (*.qlabel)')
        if not path: return
        try: self.replace_doc(Document.open(path),path)
        except (OSError,ValueError,TypeError) as exc: self.error(exc)
    def save(self):
        if self.path is None: return self.save_as()
        try:
            self.doc.save(self.path); self.saved=self.doc.dumps(); self.clear_recovery(); self.remember(self.path); self.update_status(); return True
        except (OSError,ValueError,TypeError) as exc: self.error(exc); return False
    def path_for(self,title,ext,filter_text):
        path,_=QFileDialog.getSaveFileName(self,title,'',filter_text)
        if not path: return None
        p=Path(path)
        if p.suffix.lower()!=ext:
            p=Path(str(p)+ext)
            if p.exists() and QMessageBox.question(self,'Replace file',f'Replace {p.name}?')!=QMessageBox.StandardButton.Yes: return None
        return p
    def save_as(self):
        path=self.path_for('Save Quick Label project','.qlabel','Quick Label (*.qlabel)')
        if path is None: return False
        old=self.path; self.path=path
        if self.save(): return True
        self.path=old; return False
    def import_csv(self):
        path,_=QFileDialog.getOpenFileName(self,'Import CSV data','','CSV (*.csv)')
        if not path: return
        try: headers,rows=read_csv(path)
        except (OSError,ValueError,UnicodeError,csv.Error) as exc: self.error(exc); return
        dlg=CsvDialog(headers,rows,self)
        if dlg.exec()!=QDialog.DialogCode.Accepted: return
        self.headers=headers; self.records=rows; self.indices=dlg.indices(); self.csv_refresh(reset_quantity=True)
    def choose_records(self):
        if not self.headers: return
        dlg=CsvDialog(self.headers,self.records,self,self.indices)
        if dlg.exec()==QDialog.DialogCode.Accepted: self.indices=dlg.indices(); self.csv_refresh()
    def clear_csv(self):
        self.headers=[]; self.records=[]; self.indices=[]; self.csv_refresh()
    def csv_refresh(self,reset_quantity=False):
        self.csv_label.setText(f'{len(self.indices)} of {len(self.records)} records selected' if self.headers else 'No CSV loaded')
        self.field.clear(); self.field.addItem('Sequence {{#}}','#')
        for h in self.headers: self.field.addItem(h,h)
        previous=None if reset_quantity else self.quantity.currentData()
        self.quantity.blockSignals(True)
        try:
            self.quantity.clear(); self.quantity.addItem('Fixed copies',None)
            for h in self.headers: self.quantity.addItem(h,h)
            index=self.quantity.findData(previous)
            self.quantity.setCurrentIndex(max(0,index))
        finally: self.quantity.blockSignals(False)
        self.quantity.setEnabled(bool(self.headers))
        self.batch_count_refresh()
    def batch_count_refresh(self,*_):
        mapped=self.quantity.currentData()
        self.copies.setEnabled(mapped is None)
        try:
            if self.headers:
                plan=batch_plan(self.records,self.indices,self.copies.value(),mapped)
                count=sum(n for _,n in plan)
            else: count=self.copies.value()
            self.batch_count.setText(f'{count:,} label(s) selected for output')
        except ValueError as exc:
            self.batch_count.setText(str(exc))
    def insert_field(self):
        if not 0<=self.canvas.index<len(self.doc.elements): self.error('Select an element first'); return
        if self.doc.elements[self.canvas.index].kind not in ('text','barcode','qr'):
            self.error('Fields can only be inserted into text, barcode or QR elements'); return
        token='{{'+self.field.currentData()+'}}'
        self.text.insertPlainText(token)
        self.apply_content()
    def output_labels(self):
        if self.headers:
            return list(generate(self.doc,self.records,self.indices,self.copies.value(),self.sequence.value(),quantity_field=self.quantity.currentData()))
        if any('{{' in e.text for e in self.doc.elements if e.kind in ('text','barcode','qr')):
            if any('{{#}}' in e.text for e in self.doc.elements):
                return list(generate(self.doc,[{} for _ in range(self.copies.value())],start=self.sequence.value()))
            raise ValueError('Import and map CSV fields before output')
        return [self.doc]*self.copies.value()
    def current_sheet(self): return self.doc.sheet or single_sheet(self.doc)
    def page_setup(self):
        dlg=SheetDialog(self.doc,self)
        if dlg.exec()==QDialog.DialogCode.Accepted:
            before=self.snapshot(); self.doc.sheet=dlg.sheet(); self.record(before); self.refresh(); self.statusBar().showMessage('Page layout updated',4000)
    def preview(self):
        try: preview(self,self.current_sheet(),self.output_labels())
        except (OSError,ValueError,RuntimeError,MemoryError) as exc: self.error(exc)
    def pdf(self):
        path=self.path_for('Export PDF','.pdf','PDF (*.pdf)')
        if path is None: return
        try:
            export_pdf(path,self.current_sheet(),self.output_labels())
            self.statusBar().showMessage(f'PDF exported: {path.name}',5000)
        except (OSError,ValueError,RuntimeError,MemoryError) as exc: self.error(exc)
    def png(self):
        try:
            labels=self.output_labels()
            if len(labels)!=1: raise ValueError('PNG export currently supports one label. Use PDF for batch output.')
            dpi,ok=QInputDialog.getInt(self,'PNG resolution','DPI',300,36,1200,1)
            if not ok: return
            path=self.path_for('Export PNG','.png','PNG (*.png)')
            if path is None: return
            export_png(path,labels[0],dpi); self.statusBar().showMessage(f'PNG exported: {path.name}',5000)
        except (OSError,ValueError,RuntimeError,MemoryError) as exc: self.error(exc)
    def print(self):
        try:
            printer=preview_and_print(self,self.current_sheet(),self.output_labels)
            if printer: self.printer=printer; self.update_status()
        except (OSError,ValueError,RuntimeError,MemoryError) as exc: self.error(exc)
    def configure_qr(self):
        if not 0<=self.canvas.index<len(self.doc.elements) or self.doc.elements[self.canvas.index].kind!='qr': return
        dlg=QRDialog(self,self.text.toPlainText())
        if dlg.exec()==QDialog.DialogCode.Accepted:
            self.text.setPlainText(dlg.payload); self.apply_content()
    def library_required(self):
        if self.library is None:
            self.error('Local library unavailable: '+str(self.library_error)); return False
        return True
    def remember(self,path):
        paths=self.settings.value('recent',[],type=list)
        value=str(path.absolute())
        self.settings.setValue('recent',[value]+[p for p in paths if isinstance(p,str) and p!=value][:9])
    def recent_projects(self):
        paths=[p for p in self.settings.value('recent',[],type=list) if isinstance(p,str) and Path(p).is_file()]
        if not paths: self.error('No recent projects available'); return
        p,ok=QInputDialog.getItem(self,'Recent projects','Choose a project',paths,0,False)
        if ok and self.maybe_save():
            try: self.replace_doc(Document.open(p),p)
            except (OSError,ValueError,TypeError) as exc: self.error(exc)
    def save_template(self):
        if not self.library_required(): return
        name,ok=QInputDialog.getText(self,'Save template','Template name')
        if not ok: return
        try:
            try: self.library.save_template(name,self.doc)
            except FileExistsError:
                if QMessageBox.question(self,'Replace template','Replace the existing template?')!=QMessageBox.StandardButton.Yes: return
                self.library.save_template(name,self.doc,replace=True)
            self.statusBar().showMessage('Custom template saved locally',5000)
        except (ValueError,OSError,TypeError) as exc: self.error(exc)
    def template_library(self):
        if not self.library_required(): return
        action,ok=QInputDialog.getItem(self,'Template library','Action',['Use template','Import template project','Export template project','Delete template'],0,False)
        if not ok: return
        try:
            if action=='Import template project':
                p,_=QFileDialog.getOpenFileName(self,'Import template','','Quick Label (*.qlabel)')
                if not p: return
                doc=Document.open(p)
                name,ok=QInputDialog.getText(self,'Import template','New template name')
                if ok: self.library.save_template(name,doc)
                return
            names=self.library.template_names()
            if not names: self.error('No custom templates available'); return
            name,ok=QInputDialog.getItem(self,'Template library','Choose template',names,0,False)
            if not ok: return
            if action=='Use template':
                if self.maybe_save(): self.replace_doc(self.library.load_template(name),modified=True)
            elif action=='Export template project':
                p=self.path_for('Export template','.qlabel','Quick Label (*.qlabel)')
                if p is not None: self.library.load_template(name).save(p)
            elif QMessageBox.question(self,'Delete template','Delete this local template?')==QMessageBox.StandardButton.Yes:
                self.library.delete_template(name)
        except (ValueError,OSError,TypeError) as exc: self.error(exc)
    def clear_recovery(self):
        self.last_recovery=None
        if self.library:
            try: self.library.clear_session()
            except OSError: self.statusBar().showMessage('Could not clear local recovery copy',5000)
    def autosave(self):
        if self.library is None or not self.dirty(): return
        try:
            snapshot=self.doc.dumps()
            if snapshot!=self.last_recovery:
                self.library.autosave(self.doc); self.last_recovery=snapshot
        except (ValueError,OSError,TypeError) as exc:
            self.statusBar().showMessage('Local recovery failed: '+str(exc),5000)
    def recover(self):
        if not self.library_required(): return
        entries=self.library.recoveries()
        if not entries: self.error('No other local recovery snapshots'); return
        names=[f'{datetime.fromtimestamp(ts):%Y-%m-%d %H:%M:%S} — {name}' for name,ts in entries]
        label,ok=QInputDialog.getItem(self,'Recovery','Choose a snapshot (may belong to another running instance)',names,0,False)
        if not ok: return
        name=entries[names.index(label)][0]
        action,ok=QInputDialog.getItem(self,'Recovery','Action',['Open as unsaved copy','Delete recovery snapshot'],0,False)
        if not ok: return
        try:
            if action=='Open as unsaved copy':
                if self.maybe_save(): self.replace_doc(self.library.load_recovery(name),modified=True)
            elif QMessageBox.question(self,'Delete recovery','Permanently delete this local snapshot?')==QMessageBox.StandardButton.Yes:
                self.library.delete_recovery(name)
        except (ValueError,OSError,TypeError) as exc: self.error(exc)
    def calibration_preview(self):
        try:
            sheet=self.current_sheet(); preview(self,sheet,calibration_labels(self.doc,sheet))
        except (ValueError,OSError,RuntimeError,MemoryError) as exc: self.error(exc)
    def calibration_pdf(self):
        try:
            sheet=self.current_sheet(); labels=calibration_labels(self.doc,sheet)
            path=self.path_for('Export calibration sheet','.pdf','PDF (*.pdf)')
            if path is not None: export_pdf(path,sheet,labels)
        except (ValueError,OSError,RuntimeError,MemoryError) as exc: self.error(exc)
    def calibration_print(self):
        try:
            sheet=self.current_sheet(); printer=preview_and_print(self,sheet,lambda:calibration_labels(self.doc,sheet),allow_page_setup=False)
            if printer: self.printer=printer; self.update_status()
        except (ValueError,OSError,RuntimeError,MemoryError) as exc: self.error(exc)
    def closeEvent(self,event):
        if self.maybe_save():
            self.clear_recovery(); event.accept()
        else: event.ignore()

def main():
    app=QApplication(sys.argv)
    app.setApplicationName('Quick Label'); app.setApplicationVersion(__version__); app.setOrganizationName('Dietrich AI Labs')
    window=Window(native_frame='--native-frame' in sys.argv)
    window.show(); QTimer.singleShot(0,window.fit)
    return app.exec()
