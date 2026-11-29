"""Local project/template/recovery storage. Never reads or writes network URLs."""
from pathlib import Path
from uuid import uuid4
import re
from .model import Document

_NAME=re.compile(r'[A-Za-z0-9][A-Za-z0-9 _.-]{0,63}\Z')
_RECOVERY=re.compile(r'recovery-[0-9a-f]{32}\.qlabel\Z')

class LocalLibrary:
    def __init__(self,root):
        self.root=Path(root)
        self.templates=self.root/'templates'
        self.recovery=self.root/'recovery'
        self.templates.mkdir(parents=True,exist_ok=True)
        self.recovery.mkdir(parents=True,exist_ok=True)
        self.session=self.recovery/f'recovery-{uuid4().hex}.qlabel'

    def template_path(self,name):
        name=name.strip()
        if not _NAME.fullmatch(name) or name.endswith('.'):
            raise ValueError('Use 1–64 letters, digits, spaces, hyphens, underscores or periods; begin with a letter or digit')
        return self.templates/f'template-{name}.qlabel'

    def template_names(self):
        return sorted(p.stem[len('template-'):] for p in self.templates.glob('template-*.qlabel')
                      if p.is_file() and not p.is_symlink() and _NAME.fullmatch(p.stem[len('template-'):]))

    def save_template(self,name,doc,replace=False):
        path=self.template_path(name)
        if path.is_symlink(): raise ValueError('Template may not be a symbolic link')
        if path.exists() and not replace: raise FileExistsError('Template already exists')
        doc.save(path)

    def load_template(self,name):
        path=self.template_path(name)
        if path.is_symlink(): raise ValueError('Template may not be a symbolic link')
        return Document.open(path)

    def delete_template(self,name):
        path=self.template_path(name)
        if path.is_symlink(): raise ValueError('Template may not be a symbolic link')
        path.unlink()

    def autosave(self,doc):
        if self.session.is_symlink(): raise ValueError('Invalid recovery destination')
        doc.save(self.session)

    def clear_session(self):
        self.session.unlink(missing_ok=True)

    def recoveries(self):
        entries=[]
        for p in self.recovery.glob('recovery-*.qlabel'):
            if p!=self.session and _RECOVERY.fullmatch(p.name) and p.is_file() and not p.is_symlink():
                try: entries.append((p.name,p.stat().st_mtime))
                except OSError: continue
        return sorted(entries,key=lambda item:item[1],reverse=True)

    def recovery_path(self,name):
        if not _RECOVERY.fullmatch(name): raise ValueError('Invalid recovery name')
        p=self.recovery/name
        if p.is_symlink(): raise ValueError('Recovery may not be a symbolic link')
        return p

    def load_recovery(self,name): return Document.open(self.recovery_path(name))
    def delete_recovery(self,name): self.recovery_path(name).unlink(missing_ok=True)
