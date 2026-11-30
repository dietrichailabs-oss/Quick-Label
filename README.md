# Quick Label

<img src="docs/banner.svg" alt="Quick Label — design, generate, print" width="100%">

**Design it. Print it. Stick it.**

Free desktop label design and printing for Windows and Linux, by Dietrich AI Labs.

Create professional labels, generate batches from CSV files, and print or export directly from a local desktop application. No subscriptions. No mandatory account. No publisher-operated cloud processing.

## Quick Label 1.0.0

[Release preparation and verified downloads](https://github.com/dietrichailabs-oss/Quick-Label/releases) · [User guide](docs/USER-GUIDE.md) · [Support and issues](https://github.com/dietrichailabs-oss/Quick-Label/issues)

The signed Windows and Linux 1.0.0 candidates have been built and checked. Publication is being prepared; download links become public only once the release is published.

| Platform | Package |
| --- | --- |
| Windows x64 | ZIP with signed setup EXE and README |
| Linux x64 | Debian package, Ubuntu 24.04 baseline |

## Features
- Drag-and-drop label designer, custom dimensions, text, images and shapes.
- Code 128, Code 39, UPC-A, EAN-13, EAN-8 and QR.
- CSV-driven batch generation, record quantities and sequential numbering.
- Custom templates, undo/redo, rulers, guides and local recovery.
- Single unified printing window: live preview, installed printers, paper sizes, orientation, copies and supported driver settings.
- Actual-size PDF and PNG export, calibration and partial label sheets.
- Dark/light themes with integrated desktop window controls.

## Get started
On Windows, extract the ZIP, run the signed setup executable, and review the EULA. On Linux, install the downloaded package using `sudo apt install ./quick-label_1.0.0_amd64.deb`. Use the included README or [user guide](docs/USER-GUIDE.md) for design, templates, CSV data and printing.

## Compatibility and privacy
Windows and Ubuntu hosted CI passed 62/62 tests each. Independent QA verified the signed Windows package and the owner confirmed a successful physical print. Individual Windows versions, additional Linux distros, clean-machine trust and physical printer/stock/scanner combinations are not fully independently certified. A self-signed Windows installer may trigger OS trust warnings. Verify actual-size output and scan a sample before batch printing.

Projects, templates and recovery data remain local during normal operation. QR contents are not automatically opened or fetched.

## Source and license
Original Quick Label code is [MIT licensed](LICENSE). The [EULA](EULA.txt) preserves applicable open-source rights. Third-party notices and source obligations remain subject to the applicable component licenses. See [packaging instructions](docs/PACKAGING.md), [stock geometry](docs/STOCK-PRESETS.md) and [distribution review](docs/DISTRIBUTION-REVIEW.md).

Development: Python 3.12, `python -m pip install .`, then `python -m quick_label`. Use `--native-frame` for standard window controls if needed.

[Dietrich AI Labs](https://dietrichailabs.com)
