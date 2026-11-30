# Physical printer and scanner acceptance

Engineering and QA use the same synthetic fixture generator on the exact source checkout.

```text
python packaging/printer_fixtures.py <new-output-directory>
```

Produces editable projects, a CSV batch, Letter and 4 x 2 inch thermal code/calibration PDFs, 203/300 DPI raster samples and expected scan results. The tests decode the generated raster files independently using ZXing and validate PDF page sizes and partial-sheet count. These are digital tests, not physical certification.

For the physical acceptance run, use the retained installer and record its SHA-256, OS version, printer manufacturer/model, installed driver, paper/stock dimensions and DPI. Print using the native application and driver at actual size. Measure the calibration marks, test all six formats and partial sheet positioning, check print cancellation, and verify the imported CSV generates five labels. Use the blank actual/pass-fail columns in expected-codes.csv. Record measured tolerances and limitations; do not assert broad printer compatibility from one device.

Target coverage: Windows 10/11 x64, Ubuntu 24.04 and Lubuntu 26.04 x64. Representative inkjet/laser and thermal printer paths require actual accessible devices or a clearly documented NOT RUN decision. No hardware was tested by the fixture generator.
