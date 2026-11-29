# Engineering packages — not for distribution

These build recipes produce unsigned Windows x64 Inno Setup installers and Ubuntu 24.04-based amd64 Debian packages. Both are development-only. No GitHub release, tag or artifact upload is performed. CI logs record package SHA-256 when built; binaries remain on the disposable runner. Package custody and authorized QA transfer will be arranged separately when full acceptance is met.

## Build

Use a clean Python 3.12 environment on each target platform. Install project dependencies and PyInstaller. Run `python packaging/build_frozen.py`. On Windows use Inno Setup 6 to compile `packaging/quick-label.iss`. On Ubuntu use `bash packaging/build_deb.sh`. The workflow records installed dependency metadata, runs the frozen executable's isolated smoke test, builds the native package and tests silent install, startup and removal. Linux build baseline requires glibc 2.39; other distributions remain unverified.

Windows is per-user, unsigned, and uses a stable application ID. Linux installs under /opt/quick-label with a launcher and desktop entry. User data is intentionally outside either installation directory. A frozen build uses replaceable shared libraries (onedir), not a sealed onefile bundle.

## Distribution hold

The license for the project itself, Qt/PySide6 redistribution obligations (LGPL/GPL/commercial choice), PyInstaller, ReportLab, Pillow, qrcode, transitive libraries, fonts, required third-party notices/source/relinking provisions and bundled native runtime components require review before publication. The pip runtime inventory is preliminary, not a complete SBOM or license clearance. No production signing, tested printer list, native Windows 10/11 desktop or Lubuntu desktop claim is made. The original bundled SVG is used for the Qt window, Linux launcher and generated Windows executable/installer ICO. The new two-version upgrade and uninstall-retention test is described in [UPGRADE-TEST.md](UPGRADE-TEST.md); results remain pending.
