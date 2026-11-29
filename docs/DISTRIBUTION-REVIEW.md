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
