"""Build an onedir frozen application (development only)."""
import sys
from pathlib import Path
import subprocess

def main():
    root=Path(__file__).resolve().parent.parent
    # ReportLab selects barcode implementations dynamically. Collect their
    # modules and packaged fonts, not test fixtures or the developer environment.
    command=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir',
             '--name','QuickLabel','--paths',str(root),
             '--collect-submodules','reportlab.graphics.barcode',
             '--collect-data','reportlab','--exclude-module','tkinter',
             '--exclude-module','matplotlib','--exclude-module','numpy',
             '--exclude-module','PyQt5','--exclude-module','PyQt6',
             '--distpath',str(root/'dist'),'--workpath',str(root/'build'/'frozen'),
             '--specpath',str(root/'build')]
    if sys.platform=='win32': command.append('--windowed')
    command.append(str(root/'quick_label'/'__main__.py'))
    subprocess.run(command,cwd=root,check=True)

if __name__=='__main__': main()
