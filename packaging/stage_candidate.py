"""Validate and preserve exact engineering package bytes locally; never upload.

Stage only on an authorized machine with a nonpublic output directory.
A custody manifest is not a QA verdict or publication authorization.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import zipfile
from datetime import datetime,timezone
from windows_zip import digest,hash_stream

ROOT=Path(__file__).resolve().parent.parent

def checked_regular(path):
    path=Path(path)
    if path.is_symlink() or not path.is_file() or not path.stat().st_size:
        raise ValueError(f'Expected nonempty regular file: {path.name}')
    return path

def verify_windows(installer,archive,readme):
    installer,archive,readme=map(checked_regular,(installer,archive,readme))
    expected={installer.name:digest(installer),'README.txt':digest(readme)}
    with zipfile.ZipFile(archive) as z:
        if sorted(z.namelist())!=sorted(expected):
            raise ValueError('Windows archive must contain exactly setup EXE and README')
        for name,sha in expected.items():
            with z.open(name) as stream:
                if hash_stream(stream)!=sha: raise ValueError(f'Archive content mismatch: {name}')
    return [installer,archive]

def verify_deb(package,readme,license_file,eula_file):
    package,readme,license_file,eula_file=map(checked_regular,(package,readme,license_file,eula_file))
    expected={'usr/share/doc/quick-label/README.txt':digest(readme),
              'usr/share/doc/quick-label/copyright':digest(license_file),
              'usr/share/doc/quick-label/EULA.txt':digest(eula_file)}
    seen=set()
    # Inspect archive without extracting files or executing package scripts.
    proc=subprocess.Popen(['dpkg-deb','--fsys-tarfile',str(package)],stdout=subprocess.PIPE)
    try:
        with tarfile.open(fileobj=proc.stdout,mode='r|*') as tar:
            for member in tar:
                name=member.name.removeprefix('./')
                if name not in expected: continue
                if name in seen or not member.isfile():
                    raise ValueError(f'Unexpected Debian document entry: {name}')
                stream=tar.extractfile(member)
                if stream is None or hash_stream(stream)!=expected[name]:
                    raise ValueError(f'Debian document mismatch: {name}')
                seen.add(name)
        if proc.wait(timeout=30)!=0: raise ValueError('dpkg-deb inspection failed')
    finally:
        if proc.poll() is None: proc.kill(); proc.wait()
        if proc.stdout: proc.stdout.close()
    if seen!=set(expected): raise ValueError('Debian package missing shared README, EULA or MIT license')
    return [package]

def stage(output,platform,artifacts,readme,license_file,source,metadata=()):
    output=Path(output).resolve()
    if output.exists(): raise FileExistsError('Refusing to overwrite existing custody folder')
    if not output.parent.is_dir(): raise ValueError('Custody parent directory must exist')
    inputs=[*map(checked_regular,artifacts),*map(checked_regular,metadata)]
    files=[(p,p.name) for p in inputs]+[(checked_regular(readme),'README.txt'),(checked_regular(license_file),'LICENSE.txt')]
    names=[name for _,name in files]
    if len(set(n.casefold() for n in names))!=len(names) or 'manifest.json' in (n.casefold() for n in names):
        raise ValueError('Duplicate/reserved custody filename')
    if len(source)!=40 or any(c not in '0123456789abcdef' for c in source):
        raise ValueError('Expected an exact Git commit SHA')
    tmp=Path(tempfile.mkdtemp(prefix='.quick-label-custody-',dir=output.parent))
    try:
        records=[]
        for original,name in files:
            sha=digest(original)
            target=tmp/name
            shutil.copyfile(original,target)
            if digest(target)!=sha: raise IOError(f'Copy hash mismatch: {name}')
            records.append({'name':name,'bytes':target.stat().st_size,'sha256':sha})
        manifest={'schema':1,'project':'Quick Label','status':'ENGINEERING HOLD',
                  'source_commit':source,'platform':platform,
                  'created_utc':datetime.now(timezone.utc).isoformat(),
                  'files':records,'public_release_authorized':False}
        (tmp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
        if output.exists(): raise FileExistsError('Custody folder appeared during staging')
        tmp.rename(output)
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return manifest

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform',required=True,choices=['windows','linux'])
    parser.add_argument('--installer',type=Path,required=True)
    parser.add_argument('--zip',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--source-dir',type=Path,required=True,help='Exact upstream source archives verified by qt_sources.py')
    args=parser.parse_args()
    source=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    dirty=subprocess.check_output(['git','status','--porcelain','--untracked-files=no'],cwd=ROOT,text=True)
    if dirty.strip(): raise ValueError('Tracked source differs from recorded commit')
    if args.output.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError('Custody directory must be outside source checkout')
    readme=ROOT/'packaging'/'README.txt'; license_file=ROOT/'LICENSE'
    if args.platform=='windows':
        if args.zip is None: raise ValueError('Windows ZIP required')
        artifacts=verify_windows(args.installer,args.zip,readme)
    else:
        if args.zip is not None: raise ValueError('Linux uses only the Debian package')
        artifacts=verify_deb(args.installer,readme,license_file,ROOT/'EULA.txt')
    metadata=[ROOT/'build'/name for name in ('runtime-inventory.txt','runtime-metadata.json','frozen-file-inventory.json')]
    from qt_sources import SOURCES
    source_manifest=ROOT/'build'/'third-party-notices'/'qt-upstream'/'SOURCE-MANIFEST.json'
    rows=json.loads(checked_regular(source_manifest).read_text(encoding='utf-8'))
    if not isinstance(rows,list) or len(rows)!=len(SOURCES):
        raise ValueError('Incomplete upstream source manifest')
    archives=[]
    for expected,row in zip(SOURCES,rows):
        if any(row.get(key)!=value for key,value in expected.items()):
            raise ValueError('Upstream manifest differs from pinned source')
        filename=expected['url'].rsplit('/',1)[-1]
        if row.get('archive')!=filename: raise ValueError('Unexpected archive filename')
        archive=checked_regular(args.source_dir/filename)
        if archive.stat().st_size!=expected['bytes'] or digest(archive)!=expected['sha256']:
            raise ValueError('Upstream archive bytes differ from pin: '+filename)
        archives.append(archive)
    metadata.extend([source_manifest,*archives,ROOT/'EULA.txt'])
    if args.platform=='windows': metadata.append(ROOT/'packaging'/'Sign-QuickLabel.ps1')
    manifest=stage(args.output,args.platform,artifacts,readme,license_file,source,metadata)
    print(json.dumps(manifest,indent=2))
    print('Local engineering custody verified; no upload performed.')

if __name__=='__main__': main()
