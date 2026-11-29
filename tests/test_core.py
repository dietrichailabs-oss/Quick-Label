import json
import tempfile
import unittest
from pathlib import Path
from quick_label.model import Document, Element, import_image
from quick_label.layout import Sheet
from quick_label.batch import read_csv, generate, batch_plan
from quick_label.codes import linear_svg, qr_matrix, wifi_payload, validated_value
from PIL import Image

class CoreTests(unittest.TestCase):
    def test_project_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/'label.qlabel'
            d = Document(elements=[Element(text='Étiquette — 東京')])
            d.save(p)
            self.assertEqual(Document.open(p).dumps(), d.dumps())
    def test_unsupported_schema(self):
        data = json.loads(Document().dumps()); data['schema']=99
        with self.assertRaises(ValueError): Document.loads(json.dumps(data))
    def test_invalid_geometry(self):
        for size in (0, -1, float('nan'), float('inf'), True):
            with self.subTest(size=size), self.assertRaises(ValueError): Document(width=size).dumps()
    def test_embedded_image_source_preserved(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'source.png'; Image.new('RGB',(10,10),'blue').save(p)
            before=p.read_bytes(); d=Document(elements=[Element(kind='image',image=import_image(p))])
            d.save(Path(td)/'image.qlabel'); self.assertEqual(p.read_bytes(), before)
            self.assertEqual(Document.open(Path(td)/'image.qlabel').dumps(),d.dumps())
    def test_reject_non_image(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'bad.png'; p.write_bytes(b'not an image')
            with self.assertRaises(ValueError): import_image(p)
    def test_all_linear_generators(self):
        fixtures=[('Code128','PART-0001'),('Code39','ABC-123'),('UPC-A','036000291452'),('EAN-13','4006381333931'),('EAN-8','96385074')]
        for fmt,v in fixtures:
            with self.subTest(fmt=fmt):
                svg,w,h=linear_svg(fmt,v); self.assertIn(b'<svg',svg); self.assertGreater(w,0); self.assertGreater(h,0)
    def test_check_digit_and_charset(self):
        for fmt,v in [('UPC-A','036000291453'),('EAN-13','4006381333930'),('EAN-8','96385075'),('Code39','lowercase'),('Code128','東京')]:
            with self.subTest(fmt=fmt), self.assertRaises(ValueError): validated_value(fmt,v)
    def test_qr(self):
        matrix=qr_matrix('SYNTHETIC TEST')
        self.assertEqual(len(matrix),len(matrix[0])); self.assertFalse(any(matrix[0])); self.assertTrue(any(any(row) for row in matrix))
        self.assertIn(r'S:a\;b;',wifi_payload('a;b','example'))
        with self.assertRaises(ValueError): qr_matrix('')
    def test_partial_sheet_and_pagination(self):
        sheet=Sheet(width=100,height=100,left=5,top=5,right=5,bottom=5,gap_x=2,gap_y=2,cols=2,rows=2,start=3,offset_x=1,offset_y=2)
        self.assertEqual(list(sheet.positions(40,40,3)),[(0,48,49),(1,6,7),(1,48,7)])
    def test_page_overflow(self):
        with self.assertRaises(ValueError): list(Sheet().positions(150,50,1))
    def test_csv_batch(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'data.csv'; p.write_text('part,description\nP1,Étiquette\nP2,東京\n\n',encoding='utf-8')
            before=p.read_bytes(); headers,rows=read_csv(p)
            d=Document(elements=[Element(text='{{description}} #{{#}}'),Element(kind='barcode',text='{{part}}')]); labels=list(generate(d,rows,[1],copies=2,start=7))
            self.assertEqual(headers,['part','description']); self.assertEqual(len(labels),2); self.assertEqual(labels[0].elements[0].text,'東京 #7'); self.assertEqual(labels[1].elements[1].text,'P2'); self.assertEqual(p.read_bytes(),before)
    def test_csv_quantity_and_sequence(self):
        rows=[{'part':'P1','qty':'2'},{'part':'P2','qty':'0'},{'part':'P3','qty':'3'}]
        d=Document(elements=[Element(text='{{part}} #{{#}}')])
        labels=list(generate(d,rows,copies=99,start=10,quantity_field='qty'))
        self.assertEqual([e.elements[0].text for e in labels],['P1 #10','P1 #10','P3 #11','P3 #11','P3 #11'])
        self.assertEqual(batch_plan(rows,[2],quantity_field='qty'),[(2,3)])
    def test_csv_quantity_validation_and_limit(self):
        for qty in ('','-1','1.5','1001','abc'):
            with self.subTest(qty=qty),self.assertRaisesRegex(ValueError,'Preview record 2'):
                batch_plan([{'q':'1'},{'q':qty}],quantity_field='q')
        with self.assertRaisesRegex(ValueError,'exceeds'):
            batch_plan([{'q':'4'},{'q':'7'}],quantity_field='q',limit=10)
        with self.assertRaisesRegex(ValueError,'Preview record 2'):
            list(generate(Document(elements=[Element(kind='barcode',text='{{part}}')]),[{'part':'OK'},{'part':'東京'}]))
    def test_missing_mapping(self):
        with self.assertRaises(ValueError): list(generate(Document(elements=[Element(text='{{missing}}')]),[{}]))
    def test_bad_csv(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'data.csv'; p.write_text('x,x\na,b\n',encoding='utf-8')
            with self.assertRaises(ValueError): read_csv(p)

if __name__=='__main__': unittest.main()
