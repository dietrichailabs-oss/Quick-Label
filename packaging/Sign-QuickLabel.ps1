# Run locally from the verified Windows QA custody directory in Windows PowerShell.
# Signs a copy only; never exports or uploads the private key.
[CmdletBinding()]
param(
    [string]$CustodyDir = $PSScriptRoot,
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^[0-9A-Fa-f]{64}$')]
    [string]$ExpectedInstallerSha256,
    [Parameter(Mandatory=$true)]
    [ValidatePattern('^[0-9A-Fa-f]{40}$')]
    [string]$ExpectedSourceCommit,
    [ValidatePattern('^[0-9A-Fa-f]{40}$')]
    [string]$CertificateThumbprint = '51309F0B08F077EE25AF15A06BD67095E362C0AF',
    [string]$OutputDirectory = ''
)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = (Resolve-Path -LiteralPath $CustodyDir).Path
if (!$OutputDirectory) { $OutputDirectory = Join-Path (Split-Path -Parent $root) 'QuickLabel-1.0.0-Signed-Candidate' }
if (Test-Path -LiteralPath $OutputDirectory) { throw 'Output directory already exists. Choose a new directory.' }
$source = Join-Path $root 'QuickLabel-1.0.0-Windows-x64-UNSIGNED.exe'
$guide = Join-Path $root 'README.txt'
$manifest = Get-Content -LiteralPath (Join-Path $root 'manifest.json') -Raw | ConvertFrom-Json
if ($manifest.project -ne 'Quick Label' -or $manifest.platform -ne 'windows' -or $manifest.source_commit -ne $ExpectedSourceCommit) {
    throw 'Custody manifest does not identify the expected Windows candidate.'
}
foreach ($file in @($source,$guide)) {
    $record = @($manifest.files | Where-Object { $_.name -eq (Split-Path -Leaf $file) })
    if ($record.Count -ne 1 -or (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $record[0].sha256) { throw "Custody hash mismatch: $file" }
}
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $ExpectedInstallerSha256) { throw 'Unsigned EXE differs from independently supplied engineering hash.' }
$before = Get-AuthenticodeSignature -LiteralPath $source
if ($before.Status -ne 'NotSigned') { throw 'Expected an unsigned installer; refusing to replace an existing signature.' }
$cert = Get-Item -LiteralPath ("Cert:\CurrentUser\My\" + $CertificateThumbprint)
if (!$cert.HasPrivateKey -or $cert.Subject -ne 'CN=Dietrich AI Labs' -or (Get-Date) -lt $cert.NotBefore -or (Get-Date) -gt $cert.NotAfter) { throw 'Expected valid Dietrich AI Labs signing certificate with local private key.' }
$eku = @($cert.EnhancedKeyUsageList | ForEach-Object { $_.ObjectId })
if ($eku -notcontains '1.3.6.1.5.5.7.3.3') { throw 'Certificate does not have code-signing authority.' }
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
New-Item -ItemType Directory -Path $OutputDirectory | Out-Null
$out = (Resolve-Path -LiteralPath $OutputDirectory).Path
$exe = Join-Path $out 'QuickLabel-1.0.0-Windows-x64-Setup.exe'
$zip = Join-Path $out 'QuickLabel-1.0.0-Windows-x64.zip'
Copy-Item -LiteralPath $source -Destination $exe
if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ne $ExpectedInstallerSha256) { throw 'Unsigned copy mismatch.' }
$null = Set-AuthenticodeSignature -LiteralPath $exe -Certificate $cert -HashAlgorithm SHA256 -IncludeChain Signer
$sig = Get-AuthenticodeSignature -LiteralPath $exe
if ($sig.Status -ne 'Valid' -or !$sig.SignerCertificate -or $sig.SignerCertificate.Thumbprint -ne $CertificateThumbprint) {
    throw ("Signature not verified: " + $sig.Status + " " + $sig.StatusMessage + ". No release ZIP was created. Review local trust and certificate status; do not bypass verification.")
}
$archive = [System.IO.Compression.ZipFile]::Open($zip,[System.IO.Compression.ZipArchiveMode]::Create)
try {
    [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive,$exe,(Split-Path -Leaf $exe))
    [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile($archive,$guide,'README.txt')
} finally { $archive.Dispose() }
$archive = [System.IO.Compression.ZipFile]::OpenRead($zip)
try {
    $expected = @{ (Split-Path -Leaf $exe) = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash; 'README.txt' = (Get-FileHash -LiteralPath $guide -Algorithm SHA256).Hash }
    if ($archive.Entries.Count -ne 2) { throw 'Unexpected release ZIP member count.' }
    foreach ($entry in $archive.Entries) {
        if (!$expected.ContainsKey($entry.FullName)) { throw 'Unexpected release ZIP member.' }
        $stream = $entry.Open()
        try { $actual = (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash } finally { $stream.Dispose() }
        if ($actual -ne $expected[$entry.FullName]) { throw "Release ZIP member hash mismatch: $($entry.FullName)" }
        $expected.Remove($entry.FullName)
    }
    if ($expected.Count -ne 0) { throw 'Missing release ZIP member.' }
} finally { $archive.Dispose() }
$report = [ordered]@{
    source_commit = $ExpectedSourceCommit
    unsigned_sha256 = $ExpectedInstallerSha256.ToUpperInvariant()
    signed_sha256 = (Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash
    zip_sha256 = (Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash
    signer = $sig.SignerCertificate.Subject
    thumbprint = $sig.SignerCertificate.Thumbprint
    signature_status = $sig.Status.ToString()
    timestamped = ($null -ne $sig.TimeStamperCertificate)
    public_release_authorized = $false
}
$report | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $out 'signing-report.json') -Encoding UTF8
$report | Format-List
Write-Host 'Signed candidate ZIP verified: setup EXE and README only. Retest signed installer before publication.'
