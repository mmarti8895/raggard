# Ubuntu and PostgreSQL source files for bundle review

RG-P0-DEPS-NATIVE-36 · December 18, 2026 · base df5ad38 · CORE-009, CORE-011, CORE-012 and HUB-024. Partial task 2.4 after 1.1, 2.1 and [Native-35](../native-35/REPORT.md).

The [source manifest](sources.json) matches every non-wheel package and version in the [Native-34 notice manifest](../native-34/notices.json). It covers the isolated profile with the 18 replacement packages. The historical Pop builds, rejected server, optional LLVM and XSLT archives and unmodified host profile are outside this selection.

| Selected records | Binary packages | Source versions | Files | Bytes |
| --- | ---: | ---: | ---: | ---: |
| Ubuntu Noble amd64 | 40 | 34 | 114 | 251,496,027 |
| PGDG Noble amd64 | 4 | 2 | 6 | 25,806,889 |
| Total | 44 | 36 | 120 | 277,302,916 |

All 120 files matched the signed index sizes and SHA-256 values. All 36 source descriptors matched the source name and version and listed exactly the other files and hashes for that source. This checks archive metadata and bytes. No individual uploader signature, reproducible build, installed package change, redistribution clearance or final source delivery is claimed.

## Acquisition and review

The lead used Python 3.12 in Ubuntu-24.04 under the unprivileged raggard account. No package was installed, imported, built or executed. Local evidence lives in `%LOCALAPPDATA%/Raggard/qualification/native-36`. Keep the cached signed metadata because moving indexes may change. The Git manifest SHA-256 with LF endings is `adc882a5bd57a6edd21ca01b881b4e20b80c52b1141d60a321004b3f9885103a`.

1. Select the [Native-33 host archive hashes](../native-33/host/archive-comparison.json) with [staged replacements](../native-33/host/replacements.json) taking precedence. Verify the three September snapshot releases from /var/lib/apt/lists and the staged December security release with `gpgv --status-fd 1 --keyring /usr/share/keyrings/ubuntu-archive-keyring.gpg InRelease`. Require VALIDSIG fingerprint `F6ECB3762474EDA9D21B7022871920D1991BC93C`. Each index key names the cached release with suffix -InRelease, binary list with -Packages or -Packages.xz and source list with .xz. Compare size and SHA-256 against each release before decoding its indexes.
2. For PGDG use the [retained keyring and binary metadata](../postgres-local-01/metadata/) and [four package identities](../native-33/host/inventory.json). Verify the December 5 binary release and December 18 source release with `gpgv --status-fd 1 --keyring ./pgdg.gpg InRelease` using the respective paths. Require `B97B0AFCAA1A47F044F244A07FCC7D46ACCC4CF8`. The older signed main source index digest differs from the current one. Verify pgdg-Sources.gz against pgdg-InRelease separately. Use the version-16 binary index for libpq5. The main index supplies the server, client and extension.
3. Match selected package, version and binary digest. Use the Source field with its explicit version if present, otherwise the binary version. A missing Source defaults to the binary package name. Check the source package's Binary or Package-List membership. Initial single-line Binary matching missed GCC entries. Package-List alone missed libxml2. Independent Ubuntu review used folded Debian fields and confirmed all 40 records, including seven duplicated between pockets.
4. Fetch each source URL plus filename with a maximum read of the listed size plus one byte. Use at most four concurrent downloads with bounded timeouts. Reject size or digest differences before saving. Compare each .dsc Checksums-Sha256 set to the matching source index excluding the descriptor itself. The three PGDG base packages map to postgresql-16 version 16.16-1.pgdg24.04+1. The extension maps to pgvector version 0.8.7-2.pgdg24.04+1.

## Offline file check

Run in PowerShell 7 from the repository root with the retained directory. This check detects missing, duplicated or altered source files. Signature verification and source-to-package joins are separate checks above.

~~~powershell
$base = Join-Path $env:LOCALAPPDATA 'Raggard/qualification/native-36'
$file = 'docs/phase0/execution/native-36/sources.json'
$record = Get-Content -Raw $file | ConvertFrom-Json -AsHashtable
$seen = @{}
foreach ($source in $record.sources.Values) {
    foreach ($part in $source.files) {
        $item = Get-Item -LiteralPath (Join-Path $base $part.name) -ErrorAction Stop
        if ($item.Length -ne $part.size -or (Get-FileHash -LiteralPath $item.FullName -Algorithm SHA256).Hash -ne $part.sha256) { throw $part.name }
        $seen.Add($part.name, $item.Length)
    }
}
if ($seen.Count -ne 120 -or ($seen.Values | Measure-Object -Sum).Sum -ne 277302916) { throw 'Unexpected source inventory' }
$seen.Count
~~~

## Remaining work

Two independent Codex reviews checked the Ubuntu releases and indexes, both PGDG signatures, the 44 binary joins, all 120 saved file sizes and hashes, and all 36 source descriptors. The PowerShell replay returned 120.

Keep 2.4 open. The source cache does not identify the linked objects in Python wheels, settle the [remaining advisory dispositions](../native-34/REPORT.md#advisory-and-acceptance-limits), or verify the installer's actual file list and corresponding-source delivery. Require those records before accepting the bundle. No distribution, security exception or product activation was authorized.
