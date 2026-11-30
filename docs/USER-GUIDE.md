# Quick Label — User Guide (development)

Quick Label is an offline label designer. This guide describes the current engineering interface; the application is not yet released.

## Make a label

1. Select New, choose a built-in design from Templates or set custom width and height.
2. Select Text, Barcode, QR code, Image, Rectangle, Circle or Line to add an element.
3. Drag an element or its resize handle. Select an element in the layer list to edit precise measurements, rotation, fonts, colors and content in the properties panel. Apply the settings. Rotation and position use typing or the arrow buttons; scrolling the properties panel does not change numeric values. Insert field token and Configure QR content change only content; apply other edits explicitly. Use the layer order controls, Undo and Redo.
4. Save your project as a .qlabel file. Use More > Save As to keep an earlier version. A project embeds its imported image data, label design and page layout. Imported images and CSV files are not overwritten by the import process.

## Use label sheets and printers

Choose a stock preset or open Page setup for single labels, Letter, A4 or custom dimensions. Verify the rows, columns, margins and gaps against the actual packaging. Enter the starting slot (one-based) on a partially used sheet. Use the calibration offset fields to move the whole grid without changing its pitch. Open Preview to inspect the generated pages (screen scale is not physical size).

Use More > Calibration sheet preview, export or print to check plain paper against the real stock before printing labels. Print opens a single Quick Label window with the rendered page preview, installed-printer selector, paper size, orientation, page-set copies, color mode, driver-reported resolution and supported two-sided modes. Changing paper or orientation reflows labels without changing their dimensions; use Page setup to retain exact commercial stock geometry and calibration. The Print button validates the chosen driver's paper size and settings before sending pages directly to the system print engine. No second native print dialog is needed. Other device-specific preferences remain in system printer settings. If the driver rejects the label size, configure matching stock in Page setup or the driver's custom paper settings; no pages are sent. If no printer is listed, add or enable it in the operating system. Use the matching installed printer and paper size. Avoid driver scaling or fit-to-page. Drivers may clip nonprintable margins. No universal printer compatibility is claimed.

## Add codes

Code 128 supports printable ASCII; Code 39 requires supported uppercase characters. UPC-A/EAN-13/EAN-8 require the complete existing identifier, including its correct check digit. Quick Label does not allocate registered retail identifiers. When changing a barcode format, incompatible content is retained unless you explicitly accept a test example. Use the format guidance or enter your own identifier; Calculate check digit appends a checksum to an existing identifier body. Test examples are for verification only. Code elements are checked for minimum size, opaque quiet zones and strong dark-on-light color contrast. Filled applies the selected light background to the entire code, including its quiet zone; unchecked uses white. Foreground sets the dark marks. Color contrast checks and digital decoding do not guarantee physical scanning; use black on white for best reliability, especially with laser barcode readers.

For QR, enter text or a URL, or choose Configure QR content to create contact or Wi-Fi information. QR URLs are never automatically opened. Wi-Fi QR codes contain network credentials; saved projects, recovery copies and exported labels can expose them.

## Generate multiple labels from CSV

Save your table as UTF-8 CSV with unique column headings. Import CSV, select rows and confirm. Select a text, barcode or QR element, choose a field and insert the field token into its content; the literal token {{#}} inserts a sequence number. Set copies per record and the sequence start, or select Quantity from CSV to use an optional quantity column instead of fixed copies. Zero quantities skip a record; quantities must be whole numbers from 0 to 1,000. Sequence numbers advance per nonzero record, and its copies share that number. The output count and record-level quantity errors appear in the batch panel. Preview before printing. Blank rows are skipped; malformed records or invalid codes stop output rather than silently producing bad labels. Current CSV data and selection are session-only; reimport the CSV after reopening a project.

## Export and reuse

Use the Export menu. PDF creates pages at the configured paper size; PNG supports a single generated label at a chosen DPI. More > Save as custom template stores a reusable copy locally. Manage custom templates allows import, export, use and deletion. Recent projects are local references. Recovery saves changed, applied project data periodically and can recover a separate copy. Pending property edits not yet applied are not captured. Use explicit Save for important work.

Schema 1 files open in the new schema 2 application without modifying their original file. Saving writes schema 2. Back up projects before upgrading; older builds cannot open schema 2.

## Known development limitations

Native desktop acceptance and physical printer/scanner tests are pending. Custom window chrome may require the native-frame fallback. PNG is single-label only, batch outputs use PDF or native printing. Output cancellation cannot recall pages already accepted by the print spooler. No carrier/postage services, online accounts or cloud storage are included. No printer model is certified yet.
