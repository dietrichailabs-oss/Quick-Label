# Engineering packages — not for distribution

These build recipes produce unsigned Windows x64 Inno Setup installers and Ubuntu 24.04-based amd64 Debian packages. Both are development-only. No GitHub release or tag is created. CI logs package SHA-256 and automatically retains successfully verified packages from the designated engineering PR as three-day temporary Actions artifacts under standing Chairman approval; see [QA-CUSTODY.md](QA-CUSTODY.md).

## Build

Use a clean Python 3.12 environment on each target platform. Install project dependencies and PyInstaller. Run `python packaging/build_frozen.py`. On Windows use Inno Setup 6 to compile `packaging/quick-label.iss`. On Ubuntu use `bash packaging/build_deb.sh`. The workflow records installed dependency metadata, runs the frozen executable's isolated smoke test, builds the native package and tests silent install, startup and removal. Linux build baseline requires glibc 2.39; other distributions remain unverified.

Windows is per-user, unsigned, and uses a stable application ID. Linux installs under /opt/quick-label with a launcher and desktop entry. User data is intentionally outside either installation directory. A frozen build uses replaceable shared libraries (onedir), not a sealed onefile bundle.

## Distribution hold

The Chairman approved MIT for original Quick Label code; the license is included in both installer recipes. External platform/API compliance is not applicable. As routine packaging requirements, Qt/PySide6 redistribution obligations (LGPL/GPL/commercial choice), PyInstaller, ReportLab, Pillow, qrcode, transitive libraries, fonts, required third-party notices/source/relinking provisions and bundled native runtime components require review before publication. The pip runtime inventory is preliminary, not a complete SBOM or license clearance. No production signing, tested printer list, native Windows 10/11 desktop or Lubuntu desktop claim is made. The original bundled SVG is used for the Qt window, Linux launcher and generated Windows executable/installer ICO. The new two-version upgrade and uninstall-retention test is described in [UPGRADE-TEST.md](UPGRADE-TEST.md); results remain pending.

## Acceptance hardening checkpoint

The app depends on PySide6 Essentials rather than the full Qt umbrella package; unused WebEngine and Qt PDF components are excluded from the frozen build. Version constraints in requirements-engineering.txt reproduce the versions observed in the prior CI run but are not a complete hash-locked reproducible build. `packaging/inventory.py collect` records dependency metadata and wheel license-file candidates; `packaging/inventory.py frozen` hashes each frozen file and rejects selected unused Qt modules. The packaging recipes include the preliminary metadata and copied notices. This is not a license clearance or a complete native component SBOM. See [DISTRIBUTION-REVIEW.md](DISTRIBUTION-REVIEW.md). Hosted CI now explicitly checks out the source head rather than the synthetic PR merge commit. Linux additionally attempts an installed smoke test in a disconnected network namespace. Only successful designated engineering package jobs upload their verified custody folders.

## Chairman packaging directive

Windows delivers one ZIP containing the exact Windows setup EXE, README.txt (installation, design, CSV, codes, printing, calibration, export, removal and troubleshooting) only. The EULA, MIT license and third-party notices remain inside the installer. Retain the identical loose EXE for signing, hashing and QA custody; do not make a second redundant Windows download unless requested. The same shared `packaging/README.txt` is included byte-for-byte in the Windows ZIP, Windows installation and Linux .deb at `/usr/share/doc/quick-label/README.txt`. It covers both installation methods and identical usage instructions. Linux remains a separate .deb. Build the ZIP only from the final installer bytes, after any signing, and record SHA-256 for both the installer and ZIP. The script validates member names and byte hashes and atomically writes the archive. CI builds and verifies a development-only ZIP after successful Windows install/upgrade/remove checks. No public release is configured. Authorized temporary custody follows the separate gate.

`python packaging/windows_zip.py packages/<installer>.exe packages/<windows-package>.zip`

## Bounded Windows diagnostics

Dev3 Windows package jobs began stalling in the combined frozen/installed smoke step; running-job detailed logs were unavailable. The successor adds per-process timeouts, phase names and a job/step deadline. Explicit diagnostic modes catch Python failures, write a diagnostic log when requested by the runner, and return a nonzero exit code rather than opening a windowed-executable traceback dialog. The 1,000 px minimum-width smoke assertion is retained. This is diagnostic containment, not a confirmed root-cause fix or package PASS. The original regression and install/upgrade/remove checks remain required.

## Windows compact layout correction

Run 46322385718 exposed the frozen Windows startup assertion: measured minimum width 1,149 px, target 1,000 px. The previous modal failure is now visible. The successor contains independently scrollable command/design rows, scrollable side panels, a compact template selector, and a title label that no longer forces the window to widen for a long filename. The original 1,000 px guard remains; actual resizing to 950 px is tested in the packaged smoke test and regression tests cover both title-bar modes and themes. This is a targeted layout correction, pending Windows package execution.

## Local custody

Use the verified staging procedure in [QA-CUSTODY.md](QA-CUSTODY.md). CI stages into a disposable local folder; the approved artifact step automatically retains that exact folder for 72 hours after each successful designated engineering package job. QA must download and preserve the exact bytes before expiry.

## 1.0.0 candidate signing and EULA

The 1.0.0 version identifies the proposed final package, not an authorized release. The functional source remains the verified dev7 application except for its version. The EULA follows the structure of the existing LeanDesk Suite EULA (source commit c9603cfaf8ffaec7e91a5c0e382620aec9300250), adapted to labels and printing with an explicit preservation of MIT and third-party rights. It is not a legal review or approval. Windows interactive setup displays the EULA via LicenseFile. Silent setup requires /ACCEPTEULA=yes; Linux installs the text under /usr/share/doc/quick-label without an interactive package hook.

Download and extract the approved Windows custody artifact. On the certificate holder's Windows machine, compare the custody archive digest and exact unsigned installer hash with the Engineering record. Use the included Sign-QuickLabel.ps1 with the expected unsigned SHA-256 and source commit from the verified build. It signs a copy using the specified existing CurrentUser/My code-signing certificate (SHA-256 Authenticode), refuses invalid/untrusted signatures, and creates a separate clean release ZIP containing only the signed setup EXE and README.txt. Keep the signature/hash report and signed EXE in custody. No private key export, automatic trust-store change, or release publication. The hosted jobs cannot perform actual publisher signing. Re-test the signed bytes and record the signature and checksums before release.
