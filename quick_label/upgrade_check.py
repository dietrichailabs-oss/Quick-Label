"""Development-only verification of synthetic upgrade fixtures."""
import hashlib,json,os
from pathlib import Path

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def main(manifest_path):
    # This is an explicitly invoked development test, not a background scanner.
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QSettings,QStandardPaths
    from .model import Document
    from .storage import LocalLibrary
    app=QApplication.instance() or QApplication([])
    app.setApplicationName('Quick Label'); app.setOrganizationName('Dietrich AI Labs')
    manifest=json.loads(Path(manifest_path).read_text(encoding='utf-8'))
    if manifest.get('fixture')!='QL-UPGRADE-SYNTHETIC-1': raise ValueError('Not an upgrade fixture')
    data_root=Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
    lib=LocalLibrary(data_root)
    project=Path(manifest['project'])
    template=lib.template_path(manifest['template'])
    recovery=lib.recovery_path(manifest['recovery'])
    for name,path in (('project',project),('template',template),('recovery',recovery)):
        if digest(path)!=manifest['hashes'][name]: raise RuntimeError(name+' changed during upgrade')
        doc=Document.open(path)
        if doc.elements[0].text!=manifest['marker']: raise RuntimeError(name+' content mismatch')
    settings=QSettings('Dietrich AI Labs','Quick Label')
    if settings.value('theme')!='light' or settings.value('units')!='in':
        raise RuntimeError('User preferences were not preserved')
    if str(project) not in settings.value('recent',[],type=list):
        raise RuntimeError('Recent project not preserved')
    return 0
