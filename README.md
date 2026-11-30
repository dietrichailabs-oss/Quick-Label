<div align="center">

<img src="https://raw.githubusercontent.com/dietrichailabs-oss/Quick-Label/v1.0.0/docs/banner.svg" alt="Quick Label — Dietrich AI Labs" width="100%">

# Quick Label

**Design it. Print it. Stick it.**

Free desktop label design and printing for Windows and Linux.

**Free • Open source • Local-first • No subscriptions**

[**Download for Windows**](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/QuickLabel-1.0.0-Windows-x64.zip) &nbsp; | &nbsp; [**Download for Linux**](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/quick-label_1.0.0_amd64.deb)

[Release notes](https://github.com/dietrichailabs-oss/Quick-Label/releases/tag/v1.0.0) · [User guide](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/docs/USER-GUIDE.md) · [Dietrich AI Labs](https://dietrichailabs.com)

</div>

---

## Download Quick Label 1.0.0

| Platform | Download | Package |
| --- | --- | --- |
| Windows x64 | [**Download Windows ZIP**](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/QuickLabel-1.0.0-Windows-x64.zip) | 36.8 MB · Self-signed installer and README |
| Linux x64 | [**Download Linux DEB**](https://github.com/dietrichailabs-oss/Quick-Label/releases/download/v1.0.0/quick-label_1.0.0_amd64.deb) | 68.9 MB · Ubuntu 24.04-based package |

Both downloads belong to the same [1.0.0 release](https://github.com/dietrichailabs-oss/Quick-Label/releases/tag/v1.0.0). Choose only the package for your operating system.

## Everything you need to create and print labels

| Feature | What you can do |
| --- | --- |
| Visual designer | Design custom labels with text, images, shapes, precise positioning, rulers and guides. |
| Barcodes and QR codes | Create Code 128, Code 39, UPC-A, EAN-13, EAN-8 and QR codes. |
| CSV bulk labels | Map data fields, choose records and quantities, and generate sequential labels. |
| Unified print window | Preview the actual layout, choose a printer and stock, adjust orientation, copies and supported driver settings. |
| Export | Save actual-size PDF output or export individual labels to PNG. |
| Templates and recovery | Save reusable layouts, reopen projects, undo or redo edits and recover unsaved work. |
| Modern interface | Switch between light and dark themes with integrated desktop window controls. |

## Installation

### Windows

1. Download the Windows ZIP and extract it.
2. Run `QuickLabel-1.0.0-Windows-x64-Setup.exe`.
3. Review the EULA and complete setup.
4. Launch Quick Label from the Start menu.

The installer contains the EULA, MIT license and third-party notices. The setup executable is self-signed by Dietrich AI Labs; Windows may display trust or SmartScreen warnings. Verify the download checksum before installing.

### Linux

Download the DEB package, open a terminal in its download directory, and run:

```bash
sudo apt install ./quick-label_1.0.0_amd64.deb
```

Launch Quick Label from the application menu or run `quick-label`. Installation may require Internet access to obtain missing system libraries; ordinary application use does not require an online account.

## Compatibility

- **Windows:** Windows 10/11 x64 intended targets. Windows hosted CI passed 62/62 tests; the signed payload was independently verified and the owner confirmed successful physical printing on the tested setup.
- **Linux:** Ubuntu 24.04 x64 hosted package installation and 62/62 regression tests passed. Debian 13 supplementary startup tests passed. Lubuntu 26.04 and other distributions have not been independently certified.

Full native testing across every advertised OS, clean-machine Windows trust behavior and physical printer/stock/scanner combinations remains incomplete. Confirm actual-size output, calibration and scanning before printing a large batch.

## Privacy and licensing

Quick Label works locally without mandatory accounts, subscriptions, telemetry or publisher-operated cloud processing. Imported data, projects and recovery files remain local during normal operation. QR contents are not automatically opened; Wi-Fi QR codes may contain sensitive credentials.

Original Quick Label code is released under the [MIT License](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/LICENSE). The [EULA](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/EULA.txt) preserves applicable open-source rights. Third-party components retain their own licenses. See the [distribution review](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/docs/DISTRIBUTION-REVIEW.md) for outstanding component-level obligations; complete third-party distribution clearance has not been established.

## Verify your download

SHA-256 checksums for the exact published packages:

```text
QuickLabel-1.0.0-Windows-x64.zip
1dec560b71e53d24c0f053ae03d368f4d39cbf65346f407c3363e732b0d8a2bd

quick-label_1.0.0_amd64.deb
33b44b28296a68fa65d77c007905d298d66b13b84f46d4f2b41f8019c334c038
```

## Source and support

[Browse the exact 1.0.0 source](https://github.com/dietrichailabs-oss/Quick-Label/tree/v1.0.0) · [User guide](https://github.com/dietrichailabs-oss/Quick-Label/blob/v1.0.0/docs/USER-GUIDE.md) · [Report an issue](https://github.com/dietrichailabs-oss/Quick-Label/issues)

Build from the tagged source with Python 3.12:

```bash
python -m pip install .
python -m quick_label
```

Use `--native-frame` if standard operating-system window controls are needed.

---

<div align="center">

**Dietrich AI Labs** · [dietrichailabs.com](https://dietrichailabs.com)

</div>
