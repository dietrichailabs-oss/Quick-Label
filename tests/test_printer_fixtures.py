import os,sys,tempfile,unittest
from pathlib import Path
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'packaging'))
from PySide6.QtWidgets import QApplication
from PIL import Image
from pypdf import PdfReader
import zxingcpp
from printer_fixtures import build,VECTORS,letter_sheet,WIDTH,HEIGHT
from quick_label.model import Document
from quick_label.batch import read_csv,generate
from quick_label.render import preflight

class PrinterFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def test_printable_fixture_set_and_decode_at_thermal_dpi(self):
        with tempfile.TemporaryDirectory() as td:
            folder=build(Path(td)/'fixtures')
            thermal=PdfReader(folder/'thermal-4x2-code-tests.pdf').pages
            self.assertEqual(len(thermal),6)
            self.assertAlmostEqual(float(thermal[0].mediabox.width),288,delta=.8)
            self.assertAlmostEqual(float(thermal[0].mediabox.height),144,delta=.8)
            self.assertEqual(len(PdfReader(folder/'letter-code-tests.pdf').pages),1)
            self.assertEqual(len(PdfReader(folder/'letter-partial-sheet-tests.pdf').pages),2)
            for i,(sym,expected) in enumerate(VECTORS,1):
                for dpi in (203,300):
                    with self.subTest(sym=sym,dpi=dpi):
                        with Image.open(folder/f'{i:02d}-{sym}-{dpi}dpi.png') as image:
                            result=zxingcpp.read_barcode(image.convert('L'))
                            self.assertIsNotNone(result,sym)
                            actual=result.text
                            if sym=='UPC-A' and len(actual)==13 and actual.startswith('0'): actual=actual[1:]
                            self.assertEqual(actual,expected)
            doc=Document.open(folder/'inventory-template.qlabel')
            headers,rows=read_csv(folder/'inventory.csv')
            generated=list(generate(doc,rows,quantity_field='Quantity'))
            self.assertEqual(len(generated),5)
            for label in generated: preflight(label)
            positions=list(letter_sheet(start=8).positions(WIDTH,HEIGHT,6))
            self.assertEqual([x[0] for x in positions],[0,0,1,1,1,1])

if __name__=='__main__': unittest.main()
