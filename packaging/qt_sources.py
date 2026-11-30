"""Collect exact upstream source inputs and license texts at build time.

The public repository contains metadata and tooling, not retained source
archives or unreleased binary packages. No runtime network access is added.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tarfile
import tempfile
import urllib.request

ROOT=Path(__file__).resolve().parent.parent
SOURCES=(
    {'name':'Qt-base','version':'6.12.0','bytes':51220268,
     'url':'https://download.qt.io/archive/qt/6.12/6.12.0/submodules/qtbase-everywhere-src-6.12.0.tar.xz',
     'sha256':'a951bd163c7b80fc6b8c88d7668fb56abf91c152373e13c10666763238131307'},
    {'name':'Qt-Svg','version':'6.12.0','bytes':2341876,
     'url':'https://download.qt.io/archive/qt/6.12/6.12.0/submodules/qtsvg-everywhere-src-6.12.0.tar.xz',
     'sha256':'e4ab39534ec97987b1b9b60ef7f4d3253d5912a69f8c713a01753174a4029331'},
    {'name':'Qt-Wayland','version':'6.12.0','bytes':908828,
     'url':'https://download.qt.io/archive/qt/6.12/6.12.0/submodules/qtwayland-everywhere-src-6.12.0.tar.xz',
     'sha256':'ae14d9bcf1bb3c300a3ab2e6a53f50284e5c6c966a4ac4cc5aedcb1bc74e4d02'},
    {'name':'Qt-for-Python','version':'6.12.0','bytes':18211772,
     'url':'https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.0-src/pyside-setup-everywhere-src-6.12.0.tar.xz',
     'sha256':'099c1a597cf33c1b000e11cf68a0b82d216fb802bf81726efc720394f10c7751'},
)
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def acquire(source,folder):
    name=source['url'].rsplit('/',1)[-1]
    path=folder/name
    if path.exists():
        if path.is_symlink() or not path.is_file() or path.stat().st_size!=source['bytes'] or digest(path)!=source['sha256']:
            raise ValueError('Existing upstream source does not match pinned metadata: '+name)
        return path
    fd,tmp=tempfile.mkstemp(prefix='.qt-source-',dir=folder)
    os.close(fd)
    try:
        count=0; h=hashlib.sha256()
        request=urllib.request.Request(source['url'],headers={'User-Agent':'QuickLabel-Engineering/1'})
        with urllib.request.urlopen(request,timeout=45) as response, open(tmp,'wb') as out:
            if not response.geturl().startswith('https://'): raise ValueError('Insecure source redirect')
            while True:
                chunk=response.read(1024*1024)
                if not chunk: break
                count+=len(chunk)
                if count>source['bytes']: raise ValueError('Source exceeds expected size')
                h.update(chunk); out.write(chunk)
        if count!=source['bytes'] or h.hexdigest()!=source['sha256']: raise ValueError('Source size or SHA-256 mismatch: '+name)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return path

def license_texts(archive,folder):
    """Read only top-level license entries. Never extract an archive as a tree."""
    folder.mkdir(parents=True,exist_ok=True)
    found=[]
    with tarfile.open(archive,'r:xz') as tar:
        for item in tar:
            parts=PurePosixPath(item.name).parts
            if len(parts)<2 or any(p in ('..','.') for p in parts) or not item.isfile(): continue
            basename=parts[-1]
            top_license=(len(parts)==2 and re.match(r'(?i)^(license|copying|notice|copyright)',basename))
            license_dir=(len(parts)==3 and parts[1].lower()=='licenses')
            if not (top_license or license_dir): continue
            if not re.fullmatch(r'[A-Za-z0-9_.+-]{1,180}',basename): continue
            if not 0<item.size<=2*1024*1024: continue
            data=tar.extractfile(item).read()
            target=folder/(('LICENSES-' if license_dir else 'root-')+basename)
            if target.exists(): raise ValueError('Duplicate upstream license name')
            target.write_bytes(data)
            found.append({'file':target.name,'bytes':len(data),'sha256':digest(target)})
    if not found: raise ValueError('No upstream license text found: '+archive.name)
    return sorted(found,key=lambda row:row['file'])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir',type=Path,required=True)
    parser.add_argument('--notices',type=Path,default=ROOT/'build'/'third-party-notices'/'qt-upstream')
    args=parser.parse_args()
    source_dir=args.source_dir.resolve(); source_dir.mkdir(parents=True,exist_ok=True)
    notices=args.notices.resolve()
    if notices.exists(): raise FileExistsError('Refusing to overwrite Qt upstream notices')
    notices.mkdir(parents=True)
    from importlib import metadata
    from PySide6.QtCore import qVersion
    if (qVersion(),metadata.version('PySide6-Essentials'),metadata.version('shiboken6'))!=('6.12.0','6.12.0','6.12.0'):
        raise ValueError('Qt/PySide/Shiboken versions differ from source manifest')
    rows=[]
    for source in SOURCES:
        archive=acquire(source,source_dir)
        texts=license_texts(archive,notices/source['name'])
        rows.append({**source,'archive':archive.name,'license_files':texts})
    (notices/'SOURCE-MANIFEST.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    print('Verified upstream Qt-base, Qt-Svg, Qt-Wayland and Qt-for-Python source archives and copied license texts.')
    print('Bundled native components and full corresponding-source and redistribution obligations still require review.')

if __name__=='__main__': main()
