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

## Dev3 custody checkpoint
Exact source d4a78d02bdae04415f70371cc1e6c892cb2fc917; https://github.com/dietrichailabs-oss/Quick-Label/actions/runs/46324150920 . Windows 45/45 and Ubuntu 45/45; all package jobs and local custody staging PASS. Historical ephemeral Windows EXE 0de90bd7a97a36a8fba54ac633803d342c46c1750a270a98f54875c9ec99ca57; Windows ZIP 9b1b1856d67969ec52408be3090f84ce621a5a127b5e50c7a294d90c72de9329; Linux .deb c64646c6e8508e3e1eeee5de68f12221e1f3f0869bbf288111b0862a4189af8f. No retained binaries. Linux Qt/PySide and Shiboken wheel license candidates missing in preliminary inventory; successor source-notice collection pending. No QA_READY.

## Printer fixture and upstream source checkpoint

Exact source 2eeaf8c2e79230a38bd589ce61bd0d8f6abbbe4a; https://github.com/dietrichailabs-oss/Quick-Label/actions/runs/46325215559 . Windows and Ubuntu each 48/48 PASS, all four jobs green. Independent digital decode of all six symbologies at 203 and 300 DPI, printable PDF geometry and partial-sheet/CSV fixtures PASS. Both installer/upgrade/custody jobs PASS. Qt-base and Qt-for-Python archive hash validation PASS. Historical ephemeral Windows EXE f7538d07dd10147ab9c0d7aafb9da839f770eb21a7d0dff1654670e54741327c; Windows ZIP b98fcdd2ecfb260a6efc4ee7a148fd6bc613afa164c2629cf59ff2e3ef383725; Linux .deb 285373b338bad4104b4d13ddda55befb7e1ca2b440ad81e072a6c0696c4b5f76. These binaries are not retained. Preliminary QA independently inspected CI evidence, not native hardware or exact retained artifacts. QtWayland source pin added as a targeted follow-up; QtSvg source metadata remains unavailable. No QA_READY or release.

## QtWayland checkpoint
Exact source 9038623ceb0fe77b1ee733b26b44b0809821fcfd; https://github.com/dietrichailabs-oss/Quick-Label/actions/runs/46329218838 . All four jobs SUCCESS, 48/48 tests per platform, Qt-base/QtWayland/Qt-for-Python source archive verification on both platforms, Windows ZIP integrity and local custody PASS. Historical ephemeral Windows EXE SHA-256 55d2eafe0992eda53fb4e31b17a4a6d86c9fd6d773319c20873fe2ff940a805b; ZIP cd1b0980043564463c3266d91f686cf43e44984795998fe18acf0d218dee8390; Linux DEB acd14c979c36dafd372f5c395e92a611996c907c5e3d9517038a5240c64e6e23. No retained artifact bytes, hardware tests or formal QA verdict.
