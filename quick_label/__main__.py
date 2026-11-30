"""Application entry point with non-interactive diagnostic modes."""
import os
import sys
import traceback
from pathlib import Path

def run_diagnostic(mode, callback):
    # Windowed PyInstaller executables have no console. Return a failure code
    # instead of letting an uncaught diagnostic exception show a modal dialog.
    log = os.environ.get('QL_DIAGNOSTIC_LOG')
    try:
        if log:
            Path(log).write_text(mode + ': started\n', encoding='utf-8')
        code = callback()
        if log:
            with Path(log).open('a', encoding='utf-8') as stream:
                stream.write(mode + ': exit ' + str(code) + '\n')
        return code
    except Exception:
        message = traceback.format_exc()
        if log:
            try:
                with Path(log).open('a', encoding='utf-8') as stream:
                    stream.write(message)
            except OSError:
                pass
        if sys.stderr is not None:
            sys.stderr.write(message)
        return 1

def entry():
    if len(sys.argv)==3 and sys.argv[1]=='--verify-upgrade-fixture':
        def verify_fixture():
            from quick_label.upgrade_check import main
            return main(sys.argv[2])
        return run_diagnostic('upgrade fixture', verify_fixture)
    if '--smoke-test' in sys.argv:
        def smoke():
            from quick_label.smoke import main
            return main()
        return run_diagnostic('smoke test', smoke)
    from quick_label.window import main
    return main()

if __name__ == '__main__':
    raise SystemExit(entry())
