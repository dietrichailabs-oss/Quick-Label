# Quick Label exact-package custody (engineering)

**Status: HOLD. This is a procedure, not QA_READY.**

Keep public GitHub limited to source, synthetic fixtures and sanitized evidence by default. The Chairman requested expiring test installers. CI supports a three-day custody artifact on private repositories, or a one-commit public-repository exception only with explicit approval of public visibility. No GitHub Releases assets or tags. Public artifacts are downloadable by signed-in readers during retention; expiry does not revoke downloaded copies.

1. Build and test the exact checked-out commit on each authorized platform. The native installers and Windows ZIP must pass all engineering package checks. If an installer is signed afterward, recreate the ZIP from those exact signed bytes and repeat applicable package tests; do not reuse the unsigned hash.
2. On each build machine, select a restricted local directory outside the repository. Keep the entire staged folder with access restricted to Engineering/QA. Do not stage into an auto-synced or publicly shared directory.
3. Run `python packaging/inventory.py collect` then `python packaging/qt_sources.py --source-dir <authorized-upstream-source-directory>` before building the installers. Preserve that same upstream directory. Run the custody script using the exact produced package paths:

Windows (PowerShell):
```powershell
python packaging/stage_candidate.py --platform windows --installer packages/QuickLabel-0.1.0-dev3-Windows-x64-UNSIGNED.exe --zip packages/QuickLabel-0.1.0-dev3-Windows-x64-UNSIGNED.zip --output "D:/Private-QA/QuickLabel-Windows" --source-dir "D:/Private-QA/upstream-sources"
```

Linux:
```bash
python packaging/stage_candidate.py --platform linux --installer 'packages/quick-label_0.1.0~dev3_amd64.deb' --output "$HOME/private-qa/QuickLabel-Linux" --source-dir "$HOME/private-qa/upstream-sources"
```

Replace example paths with actual authorized locations. Create the parent directory first; the output directory must not already exist. The script verifies Windows ZIP contents and Linux installed document archive entries, copies the exact bytes, records file sizes and SHA-256, and writes manifest.json with immutable source SHA. The staged files include shared README, MIT license, runtime inventory, preliminary license metadata, frozen-file inventory, exact verified Qt source archives and source manifest. No upload occurs.

4. Compare source SHA between Windows/Linux manifests. Preserve the test logs with the candidate and provide QA the exact bytes via an authorized nonpublic channel. Recalculate every hash on receipt. Do not label an ephemeral historical CI checksum as a retained artifact.
5. Complete native OS/physical printer checks, licensing/source obligations and engineering acceptance. Only then post the routing-header handoff in issue #1. No public release until independent QA and Chairman approval.

## Temporary hosted custody

After the complete package job passes, an authorized Actions artifact retains the exact staged directory for three days: the Windows EXE/ZIP or Linux DEB, shared README/license, manifest, inventory and pinned upstream source archives. Artifact names identify the source SHA, OS and run attempt. No executable expiration, remote kill switch, credentials or telemetry are added. On a public repository the upload is disabled unless repository Actions variable `QL_TEMP_QA_APPROVED_SHA` equals the exact approved PR source commit SHA. This is not automatic release approval; confirm public visibility and applicable redistribution obligations before enabling the exception. Private repository runs do not need this variable. Download the entire staging artifact before expiry; retain the exact checked hashes and test logs locally. Do not publish from an expired or reconstructed artifact. Without authorization the runner staging remains disposable.

## Chairman-approved one-time public QA transfer

The Chairman explicitly approved 72-hour public Actions downloads. The first PR #2 synchronization on engineering/ql-eng-001 whose direct parent is `dd29b356fe87071528c405e86cef194e30dacc32` and whose only changes are the workflow and this custody document is authorized. Later commits, other branches and rerun attempts do not inherit this exception. The existing exact-SHA repository variable mechanism is available for separately approved subsequent transfers. Temporary artifacts contain only the engineered package and sanitized custody files; no private data or signing keys. No formal release approval is implied. The exact downloaded bytes must be retained and independently verified before final publication.
