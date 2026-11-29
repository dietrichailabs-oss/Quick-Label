# Desktop engineering checkpoint

Development only. This is not a release candidate or QA_READY.

Added source: custom integrated title bar and standard frame fallback (--native-frame), dark/light interface, direct canvas movement and resizing, rotation and property editor, layers and undo/redo, basic dimension templates and synthetic inventory example, CSV record selection and explicit field tokens, shared Qt painting path for canvas, preview, PNG, PDF and OS printing, page geometry and partial sheets with offsets.

Run from a development checkout:
    python -m pip install .
    python -m quick_label

The same application source runs on Windows and Linux in principle. Qt runtime behavior has NOT been executed in the current engineering environment (PySide6 is unavailable). Automated Windows and Ubuntu offscreen tests are configured, but actual job verdicts remain pending. Real desktop chrome, window manager behavior, physical print calibration, printer dialog/cancellation, barcode decode and scanning, package installation/removal and upgrade testing remain NOT RUN.

Remaining engineering scope includes commercial sheet preset verification, richer template editing/library, QR contact/Wi-Fi configuration UI, text clipping checks, alignment guides, calibration test pages, printer cancellation and driver mismatch handling, recent projects/recovery, native packages and distribution/license review. QR and barcode minimum size guards are initial conservative engineering defaults, not GS1 certification or universal scanability guarantees. Native-frame mode remains a fallback if custom chrome is unsuitable on a particular desktop. No installer or release tag is created.
