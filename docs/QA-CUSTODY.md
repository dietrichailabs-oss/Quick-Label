# Quick Label exact-package custody (engineering)

**Status: HOLD. This is a procedure, not QA_READY.**

Keep public GitHub limited to source, synthetic fixtures and sanitized evidence by default. The Chairman requested expiring test installers. The Chairman granted standing approval on 2026-11-30 for three-day public Actions test downloads on the designated same-repository engineering PR #2 and engineering/ql-eng-001 branch, after successful regression and per-platform package verification. No GitHub Releases assets or tags. Public artifacts are downloadable by signed-in readers during retention; expiry does not revoke downloaded copies.

1. Build and test the exact checked-out commit on each authorized platform. The native installers and Windows ZIP must pass all engineering package checks. If an installer is signed afterward, recreate the ZIP from those exact signed bytes and repeat applicable package tests; do not reuse the unsigned hash.
2. On each build machine, select a restricted local directory outside the repository. Keep the entire staged folder with access restricted to Engineering/QA. Do not stage into an auto-synced or publicly shared directory.
3. Run `python packaging/inventory.py collect` then `python packaging/qt_sources.py --source-dir <authorized-upstream-source-directory>` before building the installers. Preserve that same upstream directory. Run the custody script using the exact produced package paths:

Windows (PowerShell):
```powershell
python packaging/stage_candidate.py --platform windows --installer packages/QuickLabel-1.0.0-Windows-x64-UNSIGNED.exe --zip packages/QuickLabel-1.0.0-Windows-x64-UNSIGNED.zip --output "D:/Private-QA/QuickLabel-Windows" --source-dir "D:/Private-QA/upstream-sources"
```

Linux:
```bash
python packaging/stage_candidate.py --platform linux --installer 'packages/quick-label_1.0.0_amd64.deb' --output "$HOME/private-qa/QuickLabel-Linux" --source-dir "$HOME/private-qa/upstream-sources"
```

Replace example paths with actual authorized locations. Create the parent directory first; the output directory must not already exist. The script verifies Windows ZIP contents and Linux installed document archive entries, copies the exact bytes, records file sizes and SHA-256, and writes manifest.json with immutable source SHA. The staged files include shared README, MIT license, runtime inventory, preliminary license metadata, frozen-file inventory, exact verified Qt source archives and source manifest. No upload occurs.

4. Compare source SHA between Windows/Linux manifests. Preserve the test logs with the candidate and provide QA the exact bytes via the approved temporary Actions artifacts or an authorized nonpublic channel. Recalculate every hash on receipt. Do not label an ephemeral historical CI checksum as a retained artifact.
5. Complete native OS/physical printer checks, licensing/source obligations and engineering acceptance. Only then post the routing-header handoff in issue #1. No public release until independent QA and Chairman approval.

## Temporary hosted custody

After the complete package job passes, an authorized Actions artifact retains the exact staged directory for three days: the Windows EXE/ZIP or Linux DEB, shared README/license, manifest, inventory and pinned upstream source archives. Artifact names identify the source SHA, OS and run attempt. No executable expiration, remote kill switch, credentials or telemetry are added. The standing approval is limited to this repository's PR #2, engineering/ql-eng-001, same-repository head, and successful package jobs. No per-commit confirmation or Actions variable is needed. The workflow retains only the verified custody directory. A failed platform does not upload; a successful platform may be available before its counterpart. This is not automatic release approval; applicable redistribution obligations still apply. Download the entire staging artifact before expiry; retain the exact checked hashes and test logs locally. Do not publish from an expired or reconstructed artifact. Without authorization the runner staging remains disposable.

## Standing temporary QA upload authorization — 2026-11-30

The Chairman expressly superseded the previous dev3–dev5 single-candidate approvals: automatically retain every successfully built and tested successor from the designated engineering lane for three days, including dev6. Both desktop regression jobs must succeed before packaging; each package job must finish its installer, integrity, source, and custody checks before its upload. Artifacts remain public during the retention period and include only sanitized engineering packages and custody records. Never include owner screenshots, private labels, user/device data, credentials, signing keys, or arbitrary workspaces.

No release/tag/main merge is authorized. Do not mark QA_READY or a release pass merely because an artifact exists. Native desktop, physical printing, full third-party redistribution obligations and independent QA remain separate acceptance gates. Verify actual artifact availability and expiry before giving download links. Retain the exact downloaded bytes before expiry if needed.

## 1.0.0 release candidate

The public test custody archive contains the unsigned candidate, two-member Windows ZIP, EULA and MIT license, verified manifests, and the Windows local signing script. The owner signs locally using the existing Dietrich AI Labs certificate; no signing credentials enter GitHub. See PACKAGING.md. Preserve the signed installer and release ZIP with their new hashes; signing changes the artifact identity. Do not publish the temporary unsigned candidate as the official release.
