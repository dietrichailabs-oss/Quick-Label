"""Packaged executable smoke check. Synthetic data, isolated temporary directory."""
import os
import tempfile
from pathlib import Path

def main():
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    with tempfile.TemporaryDirectory(prefix='quick-label-smoke-') as td:
        root=Path(td)
        # Isolate the test from real project/recovery and preferences.
        from PySide6.QtCore import QSettings
        from PySide6.QtWidgets import QApplication
        app=QApplication([])
        QSettings.setDefaultFormat(QSettings.Format.IniFormat)
        QSettings.setPath(QSettings.Format.IniFormat,QSettings.Scope.UserScope,str(root/'settings'))
        from .window import Window,inventory_sample
        from .model import Document
        from .render import export_pdf,export_png,single_sheet
        w=Window(native_frame=True,library_root=root/'library')
        try:
            w.show(); app.processEvents()
            assert not w.windowIcon().isNull()
            width = w.minimumSizeHint().width()
            assert width <= 1000, f'Window minimum size {width}px exceeds 1000px target'
            w.resize(950,650); app.processEvents()
            assert w.width() <= 1000, f'Window cannot resize to compact target: {w.width()}px'
            d=inventory_sample()
            d.save(root/'sample.qlabel')
            assert Document.open(root/'sample.qlabel').dumps()==d.dumps()
            export_pdf(root/'sample.pdf',single_sheet(d),[d])
            export_png(root/'sample.png',d,300)
            assert (root/'sample.pdf').read_bytes().startswith(b'%PDF-')
            assert (root/'sample.png').read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
        finally:
            w.saved=w.doc.dumps(); w.close()
    return 0
