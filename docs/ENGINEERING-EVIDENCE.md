# Engineering evidence — package baseline

Exact source: d25b998085e65ebb99bad99b19295ba4f4f5a9e8.
Run: https://github.com/dietrichailabs-oss/Quick-Label/actions/runs/46301055789

- Windows hosted regression: 25/25 PASS.
- Ubuntu 24.04 hosted regression: 25/25 PASS.
- Independent ZXing decoding: five linear formats and QR PASS on both.
- Windows unsigned Inno Setup build, frozen smoke, silent install, installed smoke and removal: PASS.
- Ubuntu amd64 .deb build, frozen smoke, install, installed smoke and removal: PASS.
- Windows installer SHA-256: 67c15c86b4a97a1cc4301c39205eb2078386c2b6b12b688f44e5dcdc695d4a30
- Ubuntu package SHA-256: fc9a97f9324836092f79bc507a2e264959aae3512094e0be0640d99375e32dff

Packages were not uploaded and are not retained in this public repo. These hashes describe historical ephemeral builds, not available artifacts or a QA candidate. The successor adds stock presets and project migration; its own CI is required. Native desktop, physical printer and actual upgrade acceptance remain NOT RUN. No release approval.

## Stock and persistence checkpoint

Exact source 451f5ce45c947e3b7cc68c9ed8a713ded792e8e1, run https://github.com/dietrichailabs-oss/Quick-Label/actions/runs/46302716823.

- Windows hosted 30/30 PASS; Ubuntu 24.04 hosted 30/30 PASS. Both package jobs PASS.
- Windows dev1 installer SHA-256 10f09e6b6a5d429fd3124d029563c25704d1fee7d3192b0cca4479020575d55d.
- Linux dev1 package SHA-256 3ec6703b8d1afa3004a88c8a76bf712ce4507aad4e34fc70fb6fc25554130586.
- These are historical ephemeral builds, not retained release artifacts.
- Successor adds integrated original icon, version dev2 and CI two-version install/upgrade/data retention checks; no result claimed yet.

## Dev2 upgrade checkpoint

Exact source d9d1f4b9d4d27f56b4e1952cd73b6071b17657dd; https://github.com/dietrichailabs-oss/Quick-Label/actions/runs/46304260994 . Windows 30/30, Ubuntu 30/30, both package and two-version upgrade checks PASS; virtual X11 Linux smoke PASS. Windows installer SHA-256 c1b6963c138b0c430c5815f32ccf2fbb924b7ae340db2c5f9e188393e0331cef; Linux package e61e46001a5e0e5bdb210311f80cce5c632c4cdb8b2d35c0057a74dcc06b1285. Historical runner output, not retained artifacts. See issue #1 for scope limitations.
