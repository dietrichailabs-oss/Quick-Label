import json,tempfile,unittest
from pathlib import Path
from dataclasses import replace
from quick_label.model import Document,Element,TEMPLATES
from quick_label.presets import STOCK_PRESETS,design_template
from quick_label.layout import Sheet

class PresetTests(unittest.TestCase):
    def test_published_geometry(self):
        expected=[(30,65.8749,25.4),(10,101.6,50.8),(14,99.1,38.1),(18,63.5,46.6)]
        for (name,stock),(count,width,height) in zip(STOCK_PRESETS.items(),expected):
            with self.subTest(name=name):
                d=design_template(name); s=d.sheet
                self.assertAlmostEqual(d.width,width,places=5)
                self.assertAlmostEqual(d.height,height,places=5)
                pos=list(s.positions(d.width,d.height,count+1))
                self.assertEqual(pos[count][0],1)
                self.assertAlmostEqual(pos[count-1][1]+d.width,s.width-s.right,places=5)
                self.assertAlmostEqual(pos[count-1][2]+d.height,s.height-s.bottom,places=5)
    def test_calibration_preserves_grid_and_allows_shift(self):
        s=next(iter(STOCK_PRESETS.values())); sheet=replace(s.sheet,offset_x=1,offset_y=-1,start=29)
        p=list(sheet.positions(s.width,s.height,2))
        self.assertEqual([item[0] for item in p],[0,1])
        self.assertAlmostEqual(p[1][1],s.sheet.left+1)
        self.assertAlmostEqual(p[1][2],s.sheet.top-1)
        with self.assertRaises(ValueError): list(replace(sheet,offset_x=100).positions(s.width,s.height,1))
    def test_schema1_migration_preserves_original(self):
        original={'schema':1,'width':101.6,'height':50.8,'background':'#ffffff','elements':[]}
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'old.qlabel'; path.write_text(json.dumps(original))
            before=path.read_bytes(); d=Document.open(path)
            self.assertEqual(d.width,101.6); self.assertIsNone(d.sheet)
            self.assertEqual(before,path.read_bytes())
            self.assertEqual(json.loads(d.dumps())['schema'],2)
    def test_schema2_preserves_stock_and_offsets(self):
        d=design_template(next(iter(STOCK_PRESETS)))
        d.sheet=replace(d.sheet,offset_x=.4,start=7)
        self.assertEqual(Document.loads(d.dumps()),d)
        data=json.loads(d.dumps()); data['sheet']['cols']=101
        with self.assertRaises(ValueError): Document.loads(json.dumps(data))
    def test_editable_designs_fit(self):
        from quick_label.render import preflight
        for name in TEMPLATES:
            with self.subTest(name=name):
                d=design_template(name); preflight(d)
                if not name.startswith('Blank'): self.assertEqual(len(d.elements),2)

if __name__=='__main__': unittest.main()
