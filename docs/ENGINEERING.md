# QL-ENG-001 — development evidence

Status: HOLD; pre-alpha engineering foundation, not an installer or QA candidate.

The pure Python foundation uses millimetres, validated versioned JSON, embedded PNG/JPEG data, deterministic sheet positions, explicit CSV field tokens, local linear barcodes and QR matrices. Retail identifiers must already have a valid supplied check digit. No identifier registration is offered.

Local engineering checks on the corresponding foundation source: 13 unittest methods passed; synthetic QR matrix independently decoded with OpenCV. These checks do not validate printed sizes, scanner compatibility, OS integration, dependencies in the packaged environment, or the exact GitHub checkout. Platform CI and exact-source verification remain pending.

UI direction: match Chairman's design reference, integrated title bar (not a separate stock title strip), functional window controls, dark/light modes, central canvas and side panels. Preserve native window behavior, DPI support, keyboard access and Linux window manager compatibility. A standard native title-bar fallback should be provided where custom chrome is unsuitable.

Not yet complete: UI, shared renderer, PDF/PNG export, native printing, calibration, batch preview and field-mapping UI, template verification, packages, independent barcode decoding, Windows/Linux desktop execution, installation and removal, upgrade testing, dependency and license audit. No release or QA handoff is authorized.

Single coordination thread: issue #1. Every handoff is a top-level comment. Routing lines must be exact:
```
NYX-HANDOFF: QA_READY
To: QA
From: Engineering
```
```
NYX-HANDOFF: QA_RESULT
To: Engineering
From: QA
```
Only submit QA_READY after complete engineering acceptance with exact version, commit, artifact paths/hashes, actual tests, limitations, requested QA checks and both platform statuses. Do not release without independent QA and Chairman authorization.
