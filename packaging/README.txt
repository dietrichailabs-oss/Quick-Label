QUICK LABEL — WINDOWS AND LINUX INSTALLATION AND USER GUIDE
Dietrich AI Labs

1. INSTALL
Windows:
Extract All from the ZIP into a normal folder. Run the included setup EXE.
Review and accept the EULA in the setup wizard, then open Quick Label
from the Start menu. The installer contains the EULA, MIT license and
third-party notices. The ZIP contains only the setup EXE and this guide.
Linux (Ubuntu/Lubuntu amd64):
Open a terminal in the folder containing the downloaded .deb package.
Run the following, replacing the example filename with the exact name
of the downloaded package:

  sudo apt install ./quick-label_1.0.0_amd64.deb

Open Quick Label from your application menu, or run quick-label.
Installation may require Internet access to obtain missing OS libraries.
The application itself needs no account, Python setup or Internet access.
On Linux, this same guide is installed at:
  /usr/share/doc/quick-label/README.txt

Use only the official, approved download. Verify its published SHA-256
if needed. Do not install unknown or unexpectedly modified copies.

2. CREATE A LABEL
Choose New, a built-in template, or enter custom dimensions. Select mm or
inches. Add text, a barcode, QR code, image, rectangle, circle or line.
Drag items and resize using the handle. Select an item to edit its
position, dimensions, rotation, fonts and colors in the properties panel.
Apply the settings before switching items. Enable Filled to display the
chosen background for shapes, text, QR and barcodes. Codes require a
light background and dark marks. Black on white is safest for scanners.
The Apply button reports the result. Use typing or arrow buttons for
numeric properties; scrolling does not change them. Insert field token and
Configure QR content change only the content. Use Undo/Redo as needed.
Choose Save to create a .qlabel project. More > Save As makes a copy.

3. ADD BARCODE OR QR CONTENT
Code 128 accepts printable ASCII; Code 39 accepts supported uppercase
characters. UPC-A, EAN-13 and EAN-8 require the complete existing number,
including a valid check digit. Quick Label does not allocate retail IDs.
Changing format offers a test-only example when the existing text is
incompatible. Decline to keep your data. Use the guidance or Calculate
check digit to complete an existing identifier body.
Select a QR element and use Configure QR content for a URL, contact or
Wi-Fi configuration. Wi-Fi QR content may contain a plaintext password:
store, print and share it only as appropriate.

4. MAKE LABELS FROM A CSV
Use a UTF-8 CSV file with unique column headings, for example:

Part,Description,Location,Quantity
SAMPLE-001,Sample item,A-01,2
SAMPLE-002,Sample item two,A-02,5

Select Import CSV, choose the records, then confirm. Select a text,
barcode or QR element. Insert a field token such as {{Part}}, or use
{{#}} for sequential numbering. Choose copies per record and sequence
start. To use quantities from your file, select its quantity column in
Quantity from CSV instead of fixed copies. A value of zero skips that
record; each quantity must be a whole number from 0 to 1,000. The
sequence advances per nonzero record, and its copies share that number.
Preview the batch before printing. Blank rows are skipped;
invalid records or codes stop output. Reimport the CSV when reopening
a saved project; imported CSV data is not saved in the project.

5. PRINT AND CALIBRATE
Use Page setup to choose an individual label, US Letter, A4 or custom
sheet. Check rows, columns, gaps and margins against the actual stock.
For a partially used sheet, enter the first available slot (1-based).
Use More > Calibration sheet preview, export or print. Print a test on
plain paper at actual size and compare it with the stock. Adjust the
horizontal and vertical calibration offsets as needed.
Print opens one Quick Label window with the page preview and printer,
paper, orientation, page-set copies, color, resolution and supported
two-sided settings. Change paper to reflow labels at their original size;
use Page setup for exact stock geometry. Review the preview and click
Print to send pages directly to the selected driver after validation.
No second native printer dialog is needed. Other driver-specific
preferences remain in operating system printer settings. If the driver refuses the label size, use
matching stock in Page setup or configure the driver custom paper size.
If no printers are available, add or enable one in OS printer settings. Disable fit-to-page or scaling in the printer driver.
Printer margins may clip content. Test scanning before batch printing.
Not every printer or stock is compatible. Canceling cannot recall pages
already accepted by the operating system's print spooler.

6. EXPORT AND REUSE
Export > PDF creates a print-ready document at the configured page size.
Export > PNG creates a single label at a selected DPI.
More > Save as custom template keeps a reusable design. More > Manage
custom templates allows importing, exporting and managing local designs.
Use More > Recent projects or Recover unsaved work as appropriate.
Recovery is not a substitute for saving. Unapplied edits may be lost.
Back up existing projects before an upgrade.

7. REMOVE OR TROUBLESHOOT
Windows: Use Settings > Apps > Installed apps (Apps & features on
Windows 10) to uninstall Quick Label. For window-control issues, run
QuickLabel.exe --native-frame from the installed application folder.
Linux: Run sudo apt remove quick-label to uninstall. For window-control
issues, run quick-label --native-frame in a terminal.
User projects are stored separately on both platforms.
For misaligned output, verify paper dimensions, actual-size printing,
calibration offsets and the installed printer driver.

8. PRIVACY AND LICENSE
Quick Label works locally without mandatory accounts, telemetry or
cloud processing. Original Dietrich AI Labs code is MIT licensed.
See the installed EULA.txt, MIT license and third-party notices.
On Linux the EULA is in /usr/share/doc/quick-label/EULA.txt.
The EULA does not restrict your applicable open-source license rights.
Windows release installers use the Publisher's self-signed certificate.
Windows may warn that the publisher is not trusted on a new computer;
self-signing is not a public CA or SmartScreen reputation guarantee.
Verify the official published hashes before installing.
Project and issue tracker:
https://github.com/dietrichailabs-oss/Quick-Label

Engineering packages are not authorized for public release until the
independent QA and Chairman approval requirements have been satisfied.
