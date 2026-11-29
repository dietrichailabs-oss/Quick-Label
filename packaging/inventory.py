"""Collect dependency metadata, shipped license text candidates and frozen hashes.

This is an engineering inventory, not an SBOM or an automatic license approval.
Do not publish arbitrary environment files or logs from a developer workstation.
"""
import hashlib,json,re,shutil,sys
from importlib import metadata
from pathlib import Path

NAMES=('PySide6-Essentials','shiboken6','reportlab','qrcode','Pillow','charset-normalizer',
       'colorama','pyinstaller','pyinstaller-hooks-contrib','altgraph','packaging','pefile','pywin32-ctypes','setuptools')
ROOT=Path(__file__).resolve().parent.parent
BUILD=ROOT/'build'
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()
def collect():
    BUILD.mkdir(exist_ok=True)
    notices=BUILD/'third-party-notices'
    if notices.exists(): shutil.rmtree(notices)
    notices.mkdir()
    rows=[]
    for name in NAMES:
        try: dist=metadata.distribution(name)
        except metadata.PackageNotFoundError: continue
        folder=notices/re.sub(r'[^A-Za-z0-9_.-]','_',name)
        folder.mkdir()
        license_files=[]
        for entry in dist.files or ():
            # Inspect declared wheel entries only (including in-package license directories).
            parts=entry.parts
            if any(part in ('..','.') for part in parts) or entry.is_absolute(): continue
            if not (any(part.lower()=='licenses' for part in parts) or
                    re.match(r'(?i)^(license|copying|notice|copyright)',entry.name)): continue
            source=Path(dist.locate_file(entry))
            if not source.is_file() or source.stat().st_size>8*1024*1024: continue
            filename=f'{len(license_files):03d}-{entry.name}'
            target=folder/filename
            shutil.copyfile(source,target)
            license_files.append({'file':name+'/'+filename,'sha256':digest(target)})
        if not license_files: folder.rmdir()
        rows.append({'name':dist.metadata.get('Name',name),'version':dist.version,
            'license_expression':dist.metadata.get('License-Expression'),
            'license_field':dist.metadata.get('License'),
            'license_classifiers':[c for c in dist.metadata.get_all('Classifier',[]) if c.startswith('License ::')],
            'license_file_candidates':license_files})
    (notices/'README.txt').write_text('Preliminary wheel metadata and notice candidates. Native libraries, Qt source and relinking rights require separate review.\n',encoding='utf-8')
    (BUILD/'runtime-metadata.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Dependency metadata collected:',len(rows),'distributions')
def frozen():
    root=ROOT/'dist'/'QuickLabel'
    files=[]
    for path in sorted(root.rglob('*')):
        if not path.is_file(): continue
        rel=path.relative_to(root).as_posix()
        low=rel.lower()
        if any(x in low for x in ('qtwebengine','qtpdf','qt6webengine','qt6pdf','qt6multimedia')):
            raise RuntimeError('Unexpected unused Qt module in frozen package: '+rel)
        files.append({'path':rel,'bytes':path.stat().st_size,'sha256':digest(path)})
    if not files: raise RuntimeError('No frozen files')
    (BUILD/'frozen-file-inventory.json').write_text(json.dumps(files,indent=2)+'\n',encoding='utf-8')
    print('Frozen file inventory:',len(files),'files; bytes:',sum(x['bytes'] for x in files))
    qt_names=sorted({Path(x['path']).name for x in files if re.match(r'(?i)^(lib)?qt6',Path(x['path']).name)})
    print('Frozen Qt library names:',json.dumps(qt_names))
if __name__=='__main__':
    if sys.argv[1:]==['collect']: collect()
    elif sys.argv[1:]==['frozen']: frozen()
    else: raise SystemExit('Specify collect or frozen')
