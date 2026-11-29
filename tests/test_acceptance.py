"""Hosted engineering acceptance; no claims about physical printers or monitors."""
import os,tempfile,unittest
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from PySide6.QtCore import Qt,QPoint
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtTest import QTest
from pypdf import PdfReader
from quick_label.model import Document,Element
from quick_label.render import configure_device,paint_device,pages_for,single_sheet
from quick_label.window import Window

class AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def test_qt_print_device_pdf(self):
        doc=Document(101.6,50.8,elements=[Element(text='PRINT SAMPLE')]); sheet=single_sheet(doc)
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'device.pdf'
            printer=QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(str(path)); configure_device(printer,sheet)
            printer.setFullPage(True)
            progress=[]
            def report(i,n): progress.append((i,n)); return True
            paint_device(printer,sheet,pages_for([doc,doc],sheet),progress=report)
            pages=PdfReader(path).pages
            self.assertEqual(len(pages),2)
            self.assertEqual(progress,[(0,2),(1,2)])
            self.assertAlmostEqual(float(pages[0].mediabox.width),288,delta=.8)
            self.assertAlmostEqual(float(pages[0].mediabox.height),144,delta=.8)
    def test_print_cancel(self):
        doc=Document(); sheet=single_sheet(doc)
        with tempfile.TemporaryDirectory() as td:
            printer=QPrinter(); printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(str(Path(td)/'canceled.pdf'))
            configure_device(printer,sheet)
            with self.assertRaises(InterruptedError):
                paint_device(printer,sheet,pages_for([doc,doc],sheet),progress=lambda i,n:False)
    def test_drag_and_undo(self):
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                w.show(); self.app.processEvents(); w.add('text')
                w.zoom.setValue(100); w.snap.setChecked(False); w.guides.setChecked(False)
                self.app.processEvents()
                e=w.doc.elements[0]; initial=(e.x,e.y)
                canvas=w.canvas; origin=canvas.label_origin(); scale=canvas.scale
                start=QPoint(round(origin.x()+(e.x+4)*scale),round(origin.y()+(e.y+4)*scale))
                end=start+QPoint(24,12)
                QTest.mousePress(canvas,Qt.MouseButton.LeftButton,pos=start)
                QTest.mouseMove(canvas,end)
                QTest.mouseRelease(canvas,Qt.MouseButton.LeftButton,pos=end)
                self.assertGreater(w.doc.elements[0].x,initial[0]+3)
                self.assertGreater(w.doc.elements[0].y,initial[1]+1)
                w.undo(); self.assertEqual((w.doc.elements[0].x,w.doc.elements[0].y),initial)
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_border_resize_edges(self):
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=False,library_root=td)
            try:
                w.show(); self.app.processEvents()
                self.assertEqual(w.window_border.edges(QPoint(1,1)),Qt.Edge.LeftEdge|Qt.Edge.TopEdge)
                self.assertEqual(w.window_border.edges(QPoint(w.width()-1,w.height()-1)),Qt.Edge.RightEdge|Qt.Edge.BottomEdge)
                self.assertFalse(w.window_border.edges(QPoint(w.width()//2,w.height()//2)))
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_invalid_project_fields(self):
        for raw in ('{"schema":1,"schema":2}', '{"schema":2,"width":1,"height":1,"background":"#ffffff","elements":[{"kind":[]}],"sheet":null}', '{"schema":2,"width":1,"height":1,"background":"#ffffff","elements":[{"barcode":[]}],"sheet":null}'):
            with self.subTest(raw=raw),self.assertRaises(ValueError): Document.loads(raw)
        with self.assertRaises(ValueError): Document.loads('['*2000+']'*2000)

if __name__=='__main__': unittest.main()
