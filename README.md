<p align="center">
  <img src="https://raw.githubusercontent.com/dietrichailabs-oss/Quick-Label/v1.0.0/docs/banner.svg" alt="Quick Label — Dietrich AI Labs" width="100%">
</p>

<p align="center">
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/releases/tag/v1.0.0"><img alt="Release v1.0.0" src="https://img.shields.io/badge/Release-v1.0.0-168A99?style=for-the-badge"></a>
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/QuickLabel-1.0.0-Windows-x64.zip"><img alt="Windows 10 and 11 x64" src="https://img.shields.io/badge/Windows-10%20%2F%2011%20x64-0078D4?style=for-the-badge&logo=windows11&logoColor=white"></a>
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/quick-label_1.0.0_amd64.deb"><img alt="Linux Ubuntu 24.04 x64" src="https://img.shields.io/badge/Linux-Ubuntu%2024.04%20x64-E95420?style=for-the-badge&logo=ubuntu&logoColor=white"></a>
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/LICENSE"><img alt="MIT application license" src="https://img.shields.io/badge/License-MIT-2563EB?style=for-the-badge"></a>
  <img alt="Local-first" src="https://img.shields.io/badge/Privacy-Local--First-0F766E?style=for-the-badge">
</p>

<h1 align="center">Quick Label 1.0.0</h1>

<p align="center">
  <strong>Design it. Print it. Stick it.</strong><br>
  Free desktop label design and printing for Windows and Linux.<br>
  <strong>By Dietrich AI Labs.</strong>
</p>

<p align="center">
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/QuickLabel-1.0.0-Windows-x64.zip"><strong>⬇ Windows download</strong></a>
  &nbsp;•&nbsp;
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/quick-label_1.0.0_amd64.deb"><strong>⬇ Linux download</strong></a>
  &nbsp;•&nbsp;
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/releases/tag/v1.0.0"><strong>Release notes</strong></a>
  &nbsp;•&nbsp;
  <a href="https://github.com/dietrichailabs-oss/Quick-Label/issues"><strong>Report an issue</strong></a>
  &nbsp;•&nbsp;
  <a href="https://www.dietrichailabs.com/"><strong>Dietrich AI Labs</strong></a>
</p>

<p align="center"><sub>Windows x64 • Ubuntu 24.04 x64 • Free and open source • No subscriptions or mandatory accounts</sub></p>

---

> [!NOTE]
> **Quick Label 1.0.0 is available for Windows and Linux as of November 30, 2026.** Both hosted engineering suites passed 62/62 tests. Independent QA verified the signed Windows package and the owner reported a successful physical print. This release does not establish full native platform, hardware, security or third-party distribution certification; see the compatibility and licensing notes below.

## What is Quick Label?

Quick Label is a local-first desktop workspace for designing, generating, printing and exporting labels. Create a custom layout, add barcodes or QR codes, import a CSV for batch generation, and preview the final print without a subscription or cloud requirement.

### Features

| Workspace | What you can do |
| --- | --- |
| **Label designer** | Arrange text, images and shapes with precise sizing, rotation, layers, guides and rulers. |
| **Barcodes & QR** | Generate Code 128, Code 39, UPC-A, EAN-13, EAN-8 and QR codes. |
| **CSV bulk labels** | Map fields, select records, generate sequential numbers and set quantities. |
| **Unified printing** | Preview pages, select installed printers and paper sizes, configure copies and available driver options. |
| **Export & calibration** | Export actual-size PDF output or individual PNG labels; adjust stock layouts and calibration. |
| **Templates & recovery** | Reuse saved layouts, undo and redo changes, and recover unsaved work. |
| **Modern interface** | Integrated desktop window controls with dark and light themes. |

## Download and get started

| Platform | Download | Requirements |
| --- | --- | --- |
| Windows | [Installer ZIP](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/QuickLabel-1.0.0-Windows-x64.zip) (36.8 MB) | Windows 10/11 x64 intended targets |
| Linux | [Debian installer (.deb)](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/quick-label_1.0.0_amd64.deb) (68.9 MB) | Ubuntu 24.04 x64 package baseline |

### Windows installation

1. Download and extract the [Windows installer ZIP](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/QuickLabel-1.0.0-Windows-x64.zip).
2. Keep the included README with the setup EXE.
3. Run `QuickLabel-1.0.0-Windows-x64-Setup.exe`, review the EULA and complete setup.
4. Open Quick Label from the Start menu.

The installer is self-signed by Dietrich AI Labs. Windows may display trust or SmartScreen warnings. Verify the checksum before running it; do not disable Windows protections to install the application.

### Linux installation

Download the [Debian installer](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/quick-label_1.0.0_amd64.deb), open a terminal in the download directory and run:

```bash
sudo apt install ./quick-label_1.0.0_amd64.deb
```

Open Quick Label from the application menu or run `quick-label`. Installation may need Internet access to obtain missing system dependencies; normal label design and printing do not require a cloud account.

<details>
<summary><strong>Verify the exact published packages (SHA-256)</strong></summary>

| File | Bytes |
| --- | ---: |
| `QuickLabel-1.0.0-Windows-x64.zip` | 36,752,088 |
| `QuickLabel-1.0.0-Windows-x64-Setup.exe` (inside ZIP) | 37,254,696 |
| `quick-label_1.0.0_amd64.deb` | 68,903,726 |

Windows ZIP:
```text
1dec560b71e53d24c0f053ae03d368f4d39cbf65346f407c3363e732b0d8a2bd
```

Signed setup EXE:
```text
a055874839d6ef56cf27dbfc13d581e822881ad5e5bb2ac092fa4d368d550740
```

Linux DEB:
```text
33b44b28296a68fa65d77c007905d298d66b13b84f46d4f2b41f8019c334c038
```

Windows: `Get-FileHash .\\QuickLabel-1.0.0-Windows-x64.zip -Algorithm SHA256`

Linux: `sha256sum quick-label_1.0.0_amd64.deb`

The GitHub asset digests match the verified candidates. The Windows signature is self-signed and untimestamped.

</details>

## Compatibility and privacy

Windows and Ubuntu hosted regression and package checks passed. Independent QA also completed supplementary Debian 13 startup tests. Separate native Windows 10/11, Lubuntu 26.04, clean-machine trust and physical printer/stock/scanner combinations have not received complete independent validation. Check actual-size calibration and scan a sample before batch printing.

Projects, CSV data, templates and recovery files stay local during normal operation. No mandatory accounts, telemetry or publisher-operated cloud service. QR contents are not automatically opened; Wi-Fi QR codes may include sensitive credentials.

## Documentation and license

[User guide](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/docs/USER-GUIDE.md) · [Installation guide](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/packaging/README.txt) · [Release notes](https://github.com/dietrichailabs-oss/Quick-Label/releases/tag/v1.0.0) · [Source code](https://github.com/dietrichailabs-oss/Quick-Label/tree/v1.0.0)

Original Quick Label code is [MIT licensed](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/LICENSE). The [EULA](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/EULA.txt) preserves applicable open-source rights. Third-party components retain their own licenses; the installed packages contain their notices. See the [distribution review](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/docs/DISTRIBUTION-REVIEW.md) for outstanding component-level obligations.

---

<p align="center"><strong>Dietrich AI Labs</strong> · <a href="https://www.dietrichailabs.com/">dietrichailabs.com</a></p>
