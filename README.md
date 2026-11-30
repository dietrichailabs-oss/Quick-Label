# Quick Label

<img src="docs/banner.svg" alt="Quick Label — design, generate, print" width="100%">

**Dietrich AI Labs** · Offline desktop label design · Target 1.0.0

> Engineering development only. No authorized release or printer compatibility certification. Independent QA and Chairman approval are mandatory before publication.

Quick Label is designed for local label creation, batch generation and printing without subscriptions, accounts or cloud processing.

### Features in the development branch

- Custom label dimensions, visual design, editable text/images/shapes, layers, undo/redo, rulers and guides.
- Code 128, Code 39, UPC-A, EAN-13, EAN-8 and QR codes.
- CSV mapping, record selection, numbering and copies.
- Built-in designs, custom templates and local recovery.
- Actual-dimension PDF and PNG output, sheet preview, native print dialog and calibration.
- US Letter and A4 stock presets, with published dimensions and limitations recorded in [stock geometry](docs/STOCK-PRESETS.md).

### Development setup

Use Python 3.12 and a clean virtual environment:

```text
python -m pip install .
python -m quick_label
```

Use `python -m quick_label --native-frame` if integrated window controls do not work properly on your desktop. For developer testing, use `python -m pip install . pypdf zxing-cpp`, then `python -m unittest discover -s tests -v`.

See the [user guide](docs/USER-GUIDE.md), [package instructions](docs/PACKAGING.md), and [engineering tracker](https://github.com/dietrichailabs-oss/Quick-Label/issues/1). Windows and Ubuntu hosted CI results are engineering evidence, not native Windows 10/11, Ubuntu or Lubuntu desktop certification.

### Privacy and distribution

Projects, templates, imported data and recovery copies stay local during normal application operation. QR content is not opened or fetched. Wi-Fi QR content may contain a plaintext network password; share and store such labels carefully.

Original Quick Label code is licensed under the [MIT License](LICENSE). Third-party dependencies retain their respective licenses; applicable notices and source obligations are handled during packaging. No external platform/API approval is required for the offline scope. No public installer has been released. The intended Windows download is a single ZIP with only the setup EXE and README.txt (EULA, MIT license and notices installed by setup); Linux will use a separate .deb package containing the identical [README.txt](packaging/README.txt).
