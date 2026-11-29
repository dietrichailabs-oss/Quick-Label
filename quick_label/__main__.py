import sys
from quick_label.window import main

if __name__ == "__main__":
    if len(sys.argv)==3 and sys.argv[1]=='--verify-upgrade-fixture':
        from quick_label.upgrade_check import main as verify
        raise SystemExit(verify(sys.argv[2]))
    if "--smoke-test" in sys.argv:
        from quick_label.smoke import main as smoke
        raise SystemExit(smoke())
    raise SystemExit(main())
