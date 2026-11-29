import sys
from quick_label.window import main

if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        from quick_label.smoke import main as smoke
        raise SystemExit(smoke())
    raise SystemExit(main())
