import io,sys,tarfile,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'packaging'))
from qt_sources import acquire,license_texts,digest

class QtSourceTests(unittest.TestCase):
    def test_extract_only_license_texts(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); archive=root/'sample.tar.xz'
            with tarfile.open(archive,'w:xz') as tar:
                for name,data in [('sample/LICENSES/LGPL-3.0-only.txt',b'license fixture'),('sample/LICENSE',b'root license'),('sample/src/code.py',b'not a notice'),('sample/../LICENSE',b'bad path')]:
                    member=tarfile.TarInfo(name); member.size=len(data)
                    tar.addfile(member,io.BytesIO(data))
            dest=root/'notices'; rows=license_texts(archive,dest)
            self.assertEqual(sorted(p.name for p in dest.iterdir()),['LICENSES-LGPL-3.0-only.txt','root-LICENSE'])
            self.assertEqual({r['sha256'] for r in rows},{digest(p) for p in dest.iterdir()})
    def test_reuse_archive_only_if_hash_matches(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); path=root/'source.tar.xz'; path.write_bytes(b'fixture')
            source={'url':'https://example.invalid/source.tar.xz','bytes':path.stat().st_size,'sha256':digest(path)}
            self.assertEqual(acquire(source,root),path)
            path.write_bytes(b'changed')
            with self.assertRaises(ValueError): acquire(source,root)

if __name__=='__main__': unittest.main()
