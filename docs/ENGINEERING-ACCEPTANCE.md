# Engineering acceptance and QA boundary

Status: HOLD. No QA_READY.

| Gate | Latest verified engineering baseline |
|---|---|
| Regression tests and six independent barcode/QR decodes | Windows and Ubuntu hosted 48/48 (printer-fixture checkpoint) |
| Windows/Linux install, run and remove | Hosted PASS |
| Schema-1 to dev2 project, recovery, templates, settings | Hosted PASS |
| Ubuntu virtual X11 | PASS, not a physical desktop |
| Actual native desktop interaction | NOT RUN on Windows 10/11, Ubuntu or Lubuntu |
| Native printer/driver selection, physical scale, scanner | NOT RUN |
| Commercial sheet physical fit | NOT RUN; EU30011 dimensional discrepancy documented |
| External API/platform compliance | NOT APPLICABLE — Chairman confirmed |
| Original project license | MIT — Chairman approved |
| Third-party packaging notices and source obligations | Qt-base/PySide/QtWayland source checks PASS; QtSvg pin and source custody successor pending; complete bundle obligations OPEN |
| Retained exact QA artifacts | HOLD; local custody procedure in QA-CUSTODY.md |

Successor checks add mouse-driven editor interaction, Qt QPrinter PDF-device output/cancel, malformed document rejection, narrower dependency footprint, preliminary license/file inventory and Linux isolated-network startup. No successor result is claimed until its own CI passes.

## Physical acceptance procedure

On each advertised OS, use the exact retained installer hash; record OS version and architecture, monitor scaling and window manager. Verify integrated title bar minimize/maximize/restore/close, moving/resizing, fallback native frame, keyboard shortcuts, light/dark, zoom and ruler alignment. Create, edit, save and reopen a synthetic label. Import a synthetic CSV and print selected records. Record print dialog and cancellation outcomes and actual device/driver name (without private device identifiers). For representative inkjet/laser and thermal system drivers, measure 10 mm calibration reference and label dimensions at actual-size settings, compare stock positions, verify start slot and offsets, and scan each required barcode/QR. Document unsupported printers and clipped areas; do not claim universal compatibility.

Independent QA must receive the immutable exact source and both artifact bytes plus SHA-256 and all actual test records. Public repository issue #1 is the sole handoff thread. No owner credentials or private labels belong in GitHub logs. Escalate hardware access or nonpublic artifact custody to the Chairman when needed.
