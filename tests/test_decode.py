"""Independent ZXing decode checks on the actual shared rendered label."""
import os,unittest
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PySide6.QtWidgets import QApplication
from PIL import Image
import zxingcpp
from quick_label.model import Document,Element
from quick_label.codes import linear_bars
from quick_label.render import raster_page,pages_for,single_sheet

class DecodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def test_vector_geometry_quiet_zones(self):
        for fmt,value in [('Code128','PART-0001'),('Code39','ABC-123'),('UPC-A','036000291452'),('EAN-13','4006381333931'),('EAN-8','96385074')]:
            with self.subTest(fmt=fmt):
                bars,w,h=linear_bars(fmt,value)
                self.assertGreater(len(bars),10)
                self.assertGreaterEqual(min(x for x,y,bw,bh in bars),17.999)
                self.assertGreaterEqual(w-max(x+bw for x,y,bw,bh in bars),17.999)
                self.assertTrue(all(y>=-1e-6 and y+bh<=h+1e-6 for x,y,bw,bh in bars))
    def test_rendered_codes_decode(self):
        fixtures=[('Code128','PART-0001'),('Code39','ABC-123'),('UPC-A','036000291452'),('EAN-13','4006381333931'),('EAN-8','96385074'),('qr','Quick Label synthetic QR')]
        for fmt,value in fixtures:
            with self.subTest(fmt=fmt):
                e=Element(kind='qr' if fmt=='qr' else 'barcode',x=5,y=5,width=105,height=48,text=value,font_size=9,barcode='Code128' if fmt=='qr' else fmt)
                doc=Document(115,58,elements=[e]); sheet=single_sheet(doc)
                qt=raster_page(sheet,pages_for([doc],sheet)[0],300)
                from PySide6.QtCore import QBuffer,QIODevice
                from io import BytesIO
                buf=QBuffer(); buf.open(QIODevice.OpenModeFlag.WriteOnly)
                self.assertTrue(qt.save(buf,'PNG'))
                image=Image.open(BytesIO(bytes(buf.data()))).convert('L')
                result=zxingcpp.read_barcode(image)
                self.assertIsNotNone(result,fmt)
                actual=result.text
                if fmt=='UPC-A' and len(actual)==13 and actual.startswith('0'): actual=actual[1:]
                self.assertEqual(actual,value)

if __name__=='__main__': unittest.main()
