# QL-ENG-001 — Distribution and third-party packaging checklist

Chairman decision, 2026-11-29: external API/platform compliance is not applicable to Quick Label's offline scope. MIT approved for original Dietrich AI Labs code. No separate external approval gate is required. Engineering remains responsible for the applicable third-party redistribution terms, notices and source provision as part of ordinary packaging acceptance. No installer publication until those requirements, independent QA and Chairman release authorization are satisfied.

## Scope and dependency evidence

The dev2 Windows/Linux package jobs (run 46304260994) recorded Qt/PySide6/Shiboken 6.12.0, ReportLab 4.5.1, Pillow 12.3.0, qrcode 8.2, charset-normalizer 3.5.3 and PyInstaller 6.22.3, plus build dependencies. The umbrella PySide6 installation also included Addons, PDF and WebEngine distributions, which are unnecessary for Quick Label. The successor installs Essentials only and excludes the unused modules; verify the actual frozen file list before drawing conclusions about shipped contents.

The inventory script collects package versions, declared license metadata and candidate notice files from installed distributions and hashes actual frozen files. Metadata is advisory; it does not establish a license grant for every native library, plugin, bootloader or embedded font.

## Qt obligations

Official Qt for Python documentation describes community LGPLv3/GPLv3 and commercial editions. Qt's published open-source obligations and FAQ explain that LGPL distribution requires appropriate notices and license texts, the corresponding library source or compliant source provision, and practical ability for users to replace/relink covered libraries and run the modified application. A bare upstream link alone is not a sufficient source-custody plan. A public repository does not automatically satisfy these obligations. Some Qt modules have different licensing conditions; audit only the exact distributed modules and native components.

Official references checked:
- https://doc.qt.io/qtforpython-6/
- https://www.qt.io/development/open-source-lgpl-obligations
- https://www.qt.io/faq/qt-open-source-licensing
- https://doc.qt.io/qt-6/licensing.html

Engineering recommendation: keep the onedir distribution with replaceable shared libraries, remove unneeded Qt components, retain the exact relevant upstream source and license texts under publisher control, document replacement/rebuild instructions and test that replacement is practical. Do not impose installer terms restricting LGPL rights. Final distribution review must assess the actual complete bundle, including the frozen loader and bundled dependencies.

## Packaging and release checklist

- [x] External API/platform compliance: not applicable to the offline application.
- [x] Chairman approved MIT for original Quick Label code; LICENSE added.
- [x] MIT text wired into both installer recipes (successor package verification pending).
- [ ] Review exact Qt modules, wheel notices, source/relinking and any embedded third-party component licenses.
- [ ] Review ReportLab, Pillow, qrcode, charset-normalizer, Shiboken, Python runtime, PyInstaller bootloader/build dependencies, Inno Setup, fonts and native libraries; preserve all required notices.
- [ ] Review dependency advisories and exact build input hashes; current version pins are not a hash lock.
- [ ] Produce final bundle-level inventory and required corresponding source materials; independently verify notices and replacement instructions.
- [ ] Establish nonpublic authorized storage for immutable installer bytes, exact source, checksums and engineering evidence. Public Actions artifacts are not a private transfer mechanism.
- [ ] Record independent QA and Chairman publication authorization.

No distribution package is cleared by this document.

## Source and notice collection follow-up

The exact dev3 custody run 46324150920 found wheel notice candidates for Windows Qt/PySide and Shiboken but none for those two Linux distributions. This is a concrete notice gap, not an external platform approval issue. Successor inventory scans declared in-package notice files as well as dist-info. Build-time `packaging/qt_sources.py` verifies Qt/PySide/Shiboken 6.12.0, downloads the official Qt-base and Qt-for-Python source tarballs (pinned size and SHA-256 from official mirror metadata), and copies only top-level upstream license texts and a source manifest to the notices directory consumed by both installers. The frozen inventory prints actual Qt library names for further module review. This does not establish the complete set of corresponding sources or certify every bundled native dependency.

Source metadata: https://download.qt.io/archive/qt/6.12/6.12.0/submodules/qtbase-everywhere-src-6.12.0.tar.xz.mirrorlist and https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.12.0-src/pyside-setup-everywhere-src-6.12.0.tar.xz.mirrorlist . Retain the exact upstream archives on authorized storage for final source provision; hosted runner copies are temporary. Add all additional modules actually present (including QtSvg) before distribution. No runtime network request is added.

Security review note: Qt lists CVE-2026-116337 (HTTP response handling; low severity) and CVE-2026-105924 (CBOR conversion; medium severity) for affected Qt versions including 6.12.0. The application does not intentionally perform HTTP requests or decode CBOR. This does not prove the entire runtime is immune. Official Qt 6.12.1 fixes are available, but matching PyPI PySide6 Essentials/Shiboken 6.12.1 wheels were not confirmed at review time. Preserve the validated baseline for now; assess affected code paths, patched build availability and regression evidence before final publication. References: https://wiki.qt.io/List_of_known_vulnerabilities_in_Qt_products and https://www.qt.io/blog/security-advisory-cve-2026-105924 .

## Preliminary QA inventory reconciliation

Run 46325215559 confirmed both installer builds and the pinned Qt-base/PySide source downloads. Windows includes Qt6Svg.dll; Linux includes libQt6Svg.so.6 and QtWayland client/shell integration libraries. In response to the preliminary QA observation in issue #1, the source collector now also pins the official QtWayland 6.12.0 archive (908828 bytes; SHA-256 ae14d9bcf1bb3c300a3ab2e6a53f50284e5c6c966a4ac4cc5aedcb1bc74e4d02), verified against https://download.qt.io/archive/qt/6.12/6.12.0/submodules/qtwayland-everywhere-src-6.12.0.tar.xz.mirrorlist . QtSvg metadata could not be retrieved during this review and remains OPEN; do not invent a checksum or declare complete corresponding-source coverage. The new archive acquisition has not yet been executed. No application functionality changed. Permanent authorized source/installer custody is still required.

## QtSvg reconciliation and source custody

Run 46329218838 verified the QtWayland addition on both Windows and Ubuntu; 48/48 tests each, both packaging and local custody jobs SUCCESS. QtSvg 6.12.0 SHA-256 `e4ab39534ec97987b1b9b60ef7f4d3253d5912a69f8c713a01753174a4029331` is independently reported in the Buildroot 6.12.0 package hash patch dated 2026-11-22 and BRL-CAD's Qt source archive listing, both referencing the official Qt distribution. MacPorts mirror listing reports 2341876 bytes. Direct official QtSvg checksum/mirrorlist retrieval was unavailable during this review; the build will fetch the official tarball and reject any size or hash mismatch. Evidence: https://lore-kernel.gnuweeb.org/buildroot/20261122202154.3606582-5-angelo.compagnucci%40gmail.com/T/ ; https://git.brlcad.org/BRL-CAD/qt ; https://slackware.mirror.garr.it/macports-distfiles/qt6/ . The Qt-base, QtSvg and QtWayland modules observed in frozen library names plus Qt-for-Python are now covered by the source collector's pins. The custody script requires and re-verifies all four upstream archives and source manifest before staging. Actual successor acquisition and staging remain pending. Complete native-component notices, corresponding-source sufficiency and replacement rights must still be reviewed; do not represent these pins alone as full compliance.
