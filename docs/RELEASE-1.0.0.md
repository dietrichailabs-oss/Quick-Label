# Quick Label 1.0.0

Free desktop label design, generation and printing by Dietrich AI Labs. No subscriptions, mandatory accounts or publisher-operated cloud service.

## Downloads
- Windows x64: `QuickLabel-1.0.0-Windows-x64.zip` (signed setup EXE and README only).
- Linux x64: `quick-label_1.0.0_amd64.deb` (Ubuntu 24.04-based package).

## Features
- Visual label editor: text, images, shapes, layers, guides, rulers, undo and redo.
- Code 128, Code 39, UPC-A, EAN-13, EAN-8 and QR codes.
- CSV mapping, bulk labels, numbering, quantities and reusable templates.
- Unified print window with live preview, printer and stock selection, copies, color and available driver options.
- Actual-size PDF and PNG exports, sheet calibration and local recovery.

## Verification and compatibility
Source: `d94f843be54d0562db948e7285442feba2559c80`. Windows and Ubuntu hosted engineering suites: 62/62 each, package and upgrade checks passed. Independent QA verified the exact signed Windows bytes, original unsigned payload and both custody archives. Owner reported successful physical printing on the tested Windows setup. Debian 13 supplementary application smoke passed.

Windows 10 and 11 x64 are intended targets; full separate native installation and clean-machine trust coverage remains unverified. Ubuntu 24.04 x64 is the tested hosted Linux package baseline; Lubuntu 26.04 and other distros are not independently certified. Printer, stock and scanner compatibility varies; verify a sample before batch printing. Self-signed Windows signature is untimestamped and may produce Windows trust/SmartScreen warnings.

## SHA-256
- Signed Windows ZIP: `1DEC560B71E53D24C0F053AE03D368F4D39CBF65346F407C3363E732B0D8A2BD`
- Signed Windows setup EXE: `A055874839D6EF56CF27DBFC13D581E822881AD5E5BB2AC092FA4D368D550740`
- Linux DEB: `33B44B28296A68FA65D77C007905D298D66B13B84F46D4F2B41F8019C334C038`

Original code: MIT. EULA and third-party notices are installed with the application. Qt source archive preparation is separate from the product downloads.

**Draft preparation status:** owner authorized release of both platforms. This draft must not be published before the exact signed Windows ZIP is attached, both public-package hashes are verified, and outstanding distribution review is dispositioned. Full independent QA acceptance has not been issued.
