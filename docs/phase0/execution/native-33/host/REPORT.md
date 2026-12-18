# WSL host and PostgreSQL file correspondence

RG-P0-DEPS 2.4, December 18, 2026. Static host evidence for CORE-009, CORE-011, CORE-012 and HUB-024. The target is the [WSL-29](../../postgres-wsl-29/REPORT.md) evaluation copy on Ubuntu 24.04.5 amd64. No installation, database startup, candidate execution, loader tracing or WSL input modification occurred.

## Results

The [inventory](inventory.json) binds the four retained PGDG archives to their original [server and client](../../postgres-local-01/REPORT.md) and [pgvector](../../postgres-index-13/REPORT.md) acquisition evidence through the package hashes. All 119 regular ELF files and four package copyright files matched the combined prefix in the WSL recovery archive. The 118 base binaries and three notices also matched the private base directory. The server package contains 96 binaries and modules, the client 21, libpq one and pgvector one.

Across those objects and the three additional wheel requirements libpthread.so.0, libdl.so.2 and librt.so.1, recursive static lookup yielded 52 distinct sonames. One resolves to private libpq, 49 to amd64 host files and two have no matching cache entry. No runtime load claim follows from these candidates.

- Only llvmjit.so requires libLLVM.so.19.1. The WSL cache lists LLVM 20.1. Keep JIT off. [LLVM-23](../../llvm-23/REPORT.md) established a separate signed Ubuntu 19 archive. It did not identify the historical Ubuntu PostgreSQL 16.15 dependency on LLVM 17.
- Only pgxml.so requires libxslt.so.1. Do not enable this optional extension on these inputs.
- The WSL libsystemd0 binary and notice match Ubuntu version 255.4-1ubuntu8.17. The [authenticated archive](https://snapshot.ubuntu.com/ubuntu/20260908T000000Z/pool/main/s/systemd/libsystemd0_255.4-1ubuntu8.17_amd64.deb) has SHA-256 4776d2ac7e21efe2ae31f3f7955a7ccd97277225eecf36910a26faf4544979ae. This observation cannot resolve the separate historical Pop derivative in the [original inventory](../../openspec-apply-01/asset-matrix/REPORT.md).

All 39 host binary packages and one separate copyright provider matched exact package, architecture and version records in local signed Ubuntu main indexes. These represent 34 source packages. [Archive comparison](archive-comparison.json) matched all 49 host binaries and all 38 distinct resolved copyright paths against the 40 hash-verified Ubuntu archives. The two missing_or_different entries for libgcc-s1 and libstdc++6 reflect a shared copyright file in gcc-14-base. Its hash matches both references. No ELF mismatch was observed.

## Reproduction procedure

Use the locked raggard user in Ubuntu-24.04 under /home/raggard/pg29. The recovery archive SHA-256 was 84ad4d1ecf4ce4714a3f0a78a84c5a527586d556601cf8a70d297515ab8ab8da. Read its four .deb members named in the staged postgresql-pgdg16-alias.json and postgresql-index-candidate.json manifests after dropping the /tmp/ prefix. Compare archive SHA-256 before parsing. Compare all regular ELF and copyright members to the same paths under raggard-pg-index-13/runtime-prefix and for base files under .local/postgresql-16.16/root. Use anonymous in-memory file descriptors for archived members.

The collector used isolated Python 3, subprocess timeouts of 30 seconds and these read-only operations. Substitute each recorded path, package and release.

~~~sh
sha256sum wsl29-inputs.tar.gz
dpkg-deb --fsys-tarfile "$archive"
readelf -dW "$object"
/sbin/ldconfig -p
dpkg-query -S "$resolved"
dpkg-query -W -f='${Version} ${source:Package} ${source:Version}' "$package:amd64"
sha256sum "$resolved" "/usr/share/doc/$package/copyright"
gpgv --keyring /usr/share/keyrings/ubuntu-archive-keyring.gpg "$release"
sha256sum "${release%InRelease}main_binary-amd64_Packages"
~~~

Require little-endian ELF64 x86-64 headers. Follow every DT_NEEDED entry using private libpq.so.5 first and the libc6,x86-64 cache entries otherwise. Resolve symlinks before hashing and checking package ownership. Also inspect the three wheel files directly under /usr/lib/x86_64-linux-gnu. Reconcile shared notices by resolved path.

All three InRelease files verified against Ubuntu fingerprint F6ECB3762474EDA9D21B7022871920D1991BC93C. The noble, noble-security and noble-updates signatures were dated April 25, 2024, September 6, 2026 and September 7, 2026 respectively. Match the exact size and SHA-256 of each Packages file to its signed entry. For each matching amd64 package, require agreement between all selected index digests. Retrieve its recorded URL from the September 8 Ubuntu snapshot with a 16-second timeout and 32 MB bound. Require the signed SHA-256 before streaming bytes through dpkg-deb --fsys-tarfile - and comparing regular payload members. Independent consistency checks required every archive hash to appear in the corresponding index records, each host binary in the owning package matches and each resolved copyright in its provider matches.

These index snapshots establish identity only. Current advisory applicability, licensing obligations, dynamic loading, late-bound plugins, interpreter closure and distribution approval remain separate checks.

LF-normalized SHA-256 values are 02ae2524d8fd0c639bf2f36e4f3a665a821f76d3d8b72dfe76f7bd6ff8733df3 for inventory.json and cd63f53655fd0aaca662024d2bea0895374603eca2b5b9ebb736e2c0ffd3b52f for archive-comparison.json.

## Optional archive-only candidates

The [optional comparison](optional.json) separately records signed-index identities, source URLs, ELF hashes, DT_SONAME, DT_NEEDED and notice hashes. Both noble-security and noble-updates main indexes agree on each selected archive digest. Repeat the snapshot and dpkg-deb procedures above with those hashes. Require readelf -dW to report the missing soname from each archive member. dpkg-query -W libllvm19 libxslt1.1 found neither package on WSL. Neither archive was installed or activated.

| Archive | Version | Confirmed soname | Copyright SHA-256 |
| --- | --- | --- | --- |
| libllvm19 | 1:19.1.1-1ubuntu1~24.04.2 | libLLVM.so.19.1 | 4c22cf66ddd6dfae2ac4e034342f93a9c96581d5e88c7bb700a125a71cf66cd7 |
| libxslt1.1 | 1.1.39-0exp1ubuntu0.24.04.3 | libxslt.so.1 | 4b82c8dd6e55001a5921bea1d6db20be5c51e5976d892e870324026c23f37b6f |

The optional LLVM candidate also declares libedit.so.2, outside the active graph. The loader cache lists this name, but its file was not qualified for optional JIT. Optional file identity alone cannot establish compatibility or acceptance. LF-normalized SHA-256 for optional.json is 95ec43c6fe5673b8a75b9201db968c7440cbfd465039396b5fd4ba428b7ec653.
