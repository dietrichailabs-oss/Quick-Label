import tempfile,unittest
from pathlib import Path
from quick_label.storage import LocalLibrary
from quick_label.model import Document,Element
from quick_label.codes import contact_payload,qr_matrix,wifi_payload
from quick_label.calibration import calibration_label,calibration_labels
from quick_label.layout import Sheet

class LocalFeatureTests(unittest.TestCase):
    def test_template_roundtrip_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            lib=LocalLibrary(td); doc=Document(elements=[Element(text='Étiquette')])
            lib.save_template('Inventory 1',doc)
            self.assertEqual(lib.template_names(),['Inventory 1'])
            self.assertEqual(lib.load_template('Inventory 1').dumps(),doc.dumps())
            with self.assertRaises(FileExistsError): lib.save_template('Inventory 1',Document())
            with self.assertRaises(ValueError): lib.save_template('../outside',doc)
            lib.save_template('Inventory 1',Document(),replace=True)
            self.assertEqual(lib.load_template('Inventory 1').elements,[])
            lib.delete_template('Inventory 1'); self.assertEqual(lib.template_names(),[])
    def test_recovery_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            a,b=LocalLibrary(td),LocalLibrary(td)
            doc=Document(elements=[Element(text='unsaved')])
            a.autosave(doc)
            self.assertEqual(a.recoveries(),[])
            self.assertEqual(b.load_recovery(b.recoveries()[0][0]).dumps(),doc.dumps())
            b.clear_session(); self.assertTrue(a.session.exists())
            a.clear_session(); self.assertEqual(b.recoveries(),[])
    def test_contact_escapes_record_delimiters(self):
        value=contact_payload('A;B','C,D','123','a@example.invalid','Org\nTEL:extra')
        self.assertIn(r'N:C\,D;A\;B;;;',value)
        self.assertIn(r'ORG:Org\nTEL:extra',value)
        self.assertNotIn('\r\nTEL:extra',value)
        self.assertTrue(qr_matrix(value))
        with self.assertRaises(ValueError): contact_payload('','')
    def test_wifi_no_password_for_open_network(self):
        self.assertIn('P:;',wifi_payload('Test','not included','nopass'))
        self.assertNotIn('not included',wifi_payload('Test','not included','nopass'))
    def test_calibration_geometry(self):
        from quick_label.render import preflight
        for w,h in ((5,5),(40,40),(101.6,76.2)):
            preflight(calibration_label(w,h))
        sheet=Sheet(width=100,height=100,left=5,right=5,top=5,bottom=5,cols=2,rows=2,gap_x=2,gap_y=2,start=1)
        self.assertEqual(len(calibration_labels(Document(40,40),sheet)),3)

if __name__=='__main__': unittest.main()
