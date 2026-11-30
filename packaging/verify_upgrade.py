"""Verify fixture with successor source after uninstall."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from quick_label.upgrade_check import main

if __name__=='__main__':
    raise SystemExit(main(sys.argv[1]))
