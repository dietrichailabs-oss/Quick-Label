import sys,tempfile,unittest,zipfile,json
from pathlib import Path
# The packaging scripts are not an installed Python package.
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'packaging'))
from stage_candidate import verify_windows,stage
from windows_zip import build,digest

class CustodyTests(unittest.TestCase):
    def test_stage_exact_artifacts(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            exe=root/'Setup.exe'; exe.write_bytes(b'MZsynthetic')
            guide=root/'guide.txt'; guide.write_text('Shared instructions',encoding='utf-8')
            lic=root/'LICENSE'; lic.write_text('MIT fixture',encoding='utf-8')
            archive=root/'Setup.zip'; build(exe,archive,guide,lic)
            files=verify_windows(exe,archive,guide,lic)
            out=root/'custody'
            manifest=stage(out,'windows',files,guide,lic,'a'*40)
            self.assertFalse(manifest['public_release_authorized'])
            self.assertEqual(manifest['source_commit'],'a'*40)
            for row in manifest['files']:
                self.assertEqual(digest(out/row['name']),row['sha256'])
            self.assertEqual(json.loads((out/'manifest.json').read_text()),manifest)
            with self.assertRaises(FileExistsError):
                stage(out,'windows',files,guide,lic,'a'*40)
    def test_reject_changed_archive_or_guide(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); exe=root/'Setup.exe'; exe.write_bytes(b'MZfirst')
            guide=root/'guide.txt'; guide.write_text('Guide'); lic=root/'LICENSE'; lic.write_text('MIT')
            archive=root/'Setup.zip'; build(exe,archive,guide,lic)
            exe.write_bytes(b'MZchanged')
            with self.assertRaisesRegex(ValueError,'mismatch'):
                verify_windows(exe,archive,guide,lic)
            exe.write_bytes(b'MZfirst')
            with zipfile.ZipFile(archive,'a') as z: z.writestr('extra.txt','unexpected')
            with self.assertRaisesRegex(ValueError,'exactly'):
                verify_windows(exe,archive,guide,lic)
    def test_reject_invalid_source(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); guide=root/'guide'; guide.write_text('Guide'); lic=root/'LICENSE'; lic.write_text('MIT')
            with self.assertRaises(ValueError):
                stage(root/'out','linux',[],guide,lic,'main')
            self.assertFalse((root/'out').exists())

if __name__=='__main__': unittest.main()
