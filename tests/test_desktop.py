"""Qt offscreen engineering checks; not a substitute for native desktop/print QA."""
import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
import tempfile, unittest
from pathlib import Path

from PySide6.QtWidgets import QApplication
from pypdf import PdfReader
from quick_label.model import Document, Element
from quick_label.layout import Sheet
from quick_label.render import preflight, export_pdf, export_png, pages_for, raster_page
from quick_label.window import Window, inventory_sample
from PIL import Image

class DesktopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def test_reference_sample_and_outputs(self):
        d=inventory_sample(); preflight(d)
        with tempfile.TemporaryDirectory() as td:
            pdf=Path(td)/'test.pdf'; png=Path(td)/'test.png'
            sheet=Sheet(width=101.6,height=76.2,left=0,right=0,top=0,bottom=0,cols=1,rows=1,gap_x=0,gap_y=0)
            export_pdf(pdf,sheet,[d,d])
            pages=PdfReader(pdf).pages
            self.assertEqual(len(pages),2)
            self.assertAlmostEqual(float(pages[0].mediabox.width),288,delta=.8)
            self.assertAlmostEqual(float(pages[0].mediabox.height),216,delta=.8)
            export_png(png,d,300)
            with Image.open(png) as image:
                self.assertIn(image.width,(1200,1201)); self.assertIn(image.height,(900,901))
                self.assertTrue(any(lo!=hi for lo,hi in image.convert('RGB').getextrema()))
                self.assertAlmostEqual(image.info['dpi'][0],300,delta=.2)
    def test_invalid_code_and_overflow(self):
        with self.assertRaises(ValueError):
            preflight(Document(elements=[Element(kind='qr',width=2,height=2,text='payload')]))
        with self.assertRaises(ValueError):
            preflight(Document(elements=[Element(x=100,width=20)]))
    def test_partial_sheet_pdf_pages(self):
        d=Document(40,40)
        sheet=Sheet(width=100,height=100,left=5,right=5,top=5,bottom=5,cols=2,rows=2,gap_x=2,gap_y=2,start=3)
        pages=pages_for([d]*3,sheet)
        self.assertEqual([len(p) for p in pages],[1,2])
        self.assertEqual(pages[0][0][1:],(47,47))
        self.assertEqual(raster_page(sheet,pages[0],100).width(),394)
    def test_window_add_undo_redo(self):
        w=Window(native_frame=True)
        try:
            w.add('text')
            self.assertEqual(len(w.doc.elements),1)
            w.undo(); self.assertEqual(len(w.doc.elements),0)
            w.redo(); self.assertEqual(len(w.doc.elements),1)
        finally:
            w.saved=w.doc.dumps(); w.close()
    def test_window_custom_chrome(self):
        w=Window(native_frame=False)
        try:
            self.assertIsNotNone(w.titlebar)
            self.assertFalse(w.windowIcon().isNull())
            w.show(); self.app.processEvents()
            w.toggle_theme(); self.assertIsNotNone(w.canvas)
        finally:
            w.saved=w.doc.dumps(); w.close()

if __name__=='__main__': unittest.main()
