# Local features checkpoint

Parent desktop checkpoint 6e7df3228b8050952041d0b1ab6d31cd58a57acd passed 18/18 regression tests on both Windows hosted and Ubuntu 24.04 hosted offscreen runners (run 46298716417). Not a native desktop or printer test.

Successor source: reusable local templates, recent projects, periodic local recovery snapshots (15 seconds; manually recover a copy), alignment guides, QR plain text/URL/vCard/Wi-Fi dialog, calibration label artwork and preview/export/print, per-page print cancellation. Wi-Fi QR contains the password and can be present in project/recovery files; dialog warns the user. Recovery stays on disk; no upload. Canceling a print job may not recall already spooled pages.

The new regression suite adds independent ZXing decoding of shared-renderer images and tests for local features. The successor is not verified until its own CI completes. No physical printer tests, desktop OS acceptance, native packages, commercial sheet verification or release authorization. No QA_READY.
