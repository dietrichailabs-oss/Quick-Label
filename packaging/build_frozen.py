"""Build an onedir frozen application (development only)."""
import sys
import os
from pathlib import Path
import subprocess

def main():
    root=Path(__file__).resolve().parent.parent
    sys.path.insert(0,str(root))
    # Produce the Windows ICO from exactly the same bundled SVG used in-app.
    if sys.platform=='win32':
        os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
        from PySide6.QtWidgets import QApplication
        from quick_label.branding import icon_image
        from PIL import Image
        from io import BytesIO
        from PySide6.QtCore import QBuffer,QIODevice
        app=QApplication([])
        icon=icon_image(256)
        buf=QBuffer(); buf.open(QIODevice.OpenModeFlag.WriteOnly)
        if not icon.save(buf,'PNG'): raise RuntimeError('Unable to render icon')
        (root/'build').mkdir(exist_ok=True)
        with Image.open(BytesIO(bytes(buf.data()))) as img:
            img.save(root/'build'/'quick-label.ico',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
    # ReportLab selects barcode implementations dynamically. Collect their
    # modules and packaged fonts, not test fixtures or the developer environment.
    command=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir',
             '--name','QuickLabel','--paths',str(root),
             '--collect-submodules','reportlab.graphics.barcode',
             '--collect-data','reportlab','--exclude-module','PySide6.QtWebEngineCore','--exclude-module','PySide6.QtWebEngineWidgets','--exclude-module','PySide6.QtPdf','--exclude-module','PySide6.QtPdfWidgets','--add-data',str(root/'quick_label'/'assets'/'quick-label.svg')+':quick_label/assets','--exclude-module','tkinter',
             '--exclude-module','matplotlib','--exclude-module','numpy',
             '--exclude-module','PyQt5','--exclude-module','PyQt6',
             '--distpath',str(root/'dist'),'--workpath',str(root/'build'/'frozen'),
             '--specpath',str(root/'build')]
    if sys.platform=='win32': command.extend(['--windowed','--icon',str(root/'build'/'quick-label.ico')])
    command.append(str(root/'quick_label'/'__main__.py'))
    subprocess.run(command,cwd=root,check=True)

if __name__=='__main__': main()
