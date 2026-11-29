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
