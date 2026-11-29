"""Wrap the exact installer bytes and user instructions in one Windows ZIP."""
import argparse
import hashlib
import os
from pathlib import Path
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent.parent

def hash_stream(stream):
    h=hashlib.sha256()
    for chunk in iter(lambda:stream.read(1024*1024),b''):
        h.update(chunk)
    return h.hexdigest()

def digest(path):
    with path.open('rb') as stream: return hash_stream(stream)

def build(installer, output, readme, license_file):
    installer, output, readme, license_file=map(Path,(installer,output,readme,license_file))
    if installer.suffix.lower()!='.exe' or output.suffix.lower()!='.zip':
        raise ValueError('Expected an EXE installer and ZIP output')
    if not installer.is_file() or installer.stat().st_size<2:
        raise ValueError('Missing installer')
    with installer.open('rb') as stream:
        if stream.read(2)!=b'MZ': raise ValueError('Installer is not a Windows executable')
    for file in (readme,license_file):
        if not file.is_file() or file.stat().st_size==0:
            raise ValueError(f'Missing or empty package document: {file.name}')
    members={installer.name:installer,'README.txt':readme,'LICENSE.txt':license_file}
    hashes={name:digest(path) for name,path in members.items()}
    if not output.parent.is_dir(): raise ValueError('ZIP output directory does not exist')
    fd,tmp=tempfile.mkstemp(prefix='.quick-label-',suffix='.zip',dir=output.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for name,path in members.items(): z.write(path,name)
        with zipfile.ZipFile(tmp,'r') as z:
            if sorted(z.namelist())!=sorted(members):
                raise RuntimeError('Unexpected ZIP members')
            if z.testzip() is not None: raise RuntimeError('ZIP integrity check failed')
            for name,expected in hashes.items():
                with z.open(name) as stream:
                    if hash_stream(stream)!=expected: raise RuntimeError(f'ZIP hash mismatch: {name}')
        os.replace(tmp,output)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return {'installer':hashes[installer.name],'zip':digest(output)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('installer',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    hashes=build(args.installer,args.output,ROOT/'packaging'/'README-WINDOWS.txt',ROOT/'LICENSE')
    print(f'Installer SHA-256: {hashes["installer"]}')
    print(f'Windows ZIP SHA-256: {hashes["zip"]}')
    print('ZIP contents and exact installer bytes verified.')

if __name__=='__main__': main()
