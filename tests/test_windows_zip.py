import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

source=Path(__file__).resolve().parent.parent/'packaging'/'windows_zip.py'
spec=importlib.util.spec_from_file_location('ql_windows_zip',source)
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class WindowsZipTests(unittest.TestCase):
    def test_single_zip_contains_exact_installer_and_docs(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            exe=root/'QuickLabel-Setup.exe'; exe.write_bytes(b'MZsynthetic installer')
            readme=root/'guide.txt'; readme.write_text('Install and print.',encoding='utf-8')
            license_file=root/'LICENSE'; license_file.write_text('MIT test',encoding='utf-8')
            output=root/'QuickLabel-Windows.zip'
            hashes=module.build(exe,output,readme,license_file)
            self.assertEqual(hashes['installer'],module.digest(exe))
            self.assertEqual(hashes['zip'],module.digest(output))
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(sorted(archive.namelist()),['LICENSE.txt','QuickLabel-Setup.exe','README.txt'])
                self.assertEqual(archive.read(exe.name),exe.read_bytes())
                self.assertEqual(archive.read('README.txt'),readme.read_bytes())
            self.assertEqual(sorted(x.name for x in root.glob('*.zip')),[output.name])
    def test_rejects_missing_or_invalid_installer_and_docs(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            exe=root/'Setup.exe'; exe.write_bytes(b'not an exe')
            readme=root/'guide.txt'; readme.write_text('guide',encoding='utf-8')
            license_file=root/'LICENSE'
            output=root/'QuickLabel-Windows.zip'
            with self.assertRaises(ValueError): module.build(exe,output,readme,license_file)
            exe.write_bytes(b'MZsynthetic installer')
            with self.assertRaises(ValueError): module.build(exe,output,readme,license_file)
            self.assertFalse(output.exists())

if __name__=='__main__': unittest.main()
