# Offline executable and dependency inventory

These are the inputs for review. No executable or dependency in this inventory has a Q run grant. [Original dependency decisions](../../dependencies.md) and [historical reproduction rules](../../../../../docs/phase0/execution/postgres-portability-45/REPRODUCE.md) still apply.

## Checked Windows inputs

| Role | Version or file | Raw SHA-256 |
|---|---|---|
| Private harness | nexus/tests/postgres_authority_lab.py | 0ef2ee58111464d760d238e3400104839b0d17e16b96eff81fb1c3de460cd39e |
| Preflight suite | nexus/tests/test_postgres_authority_lab.py | 1af8a1e89758a82c8528ed4c68508300d48abdc19bc4b0e6fb36c351a9fc93e3 |
| Existing authority | nexus/postgres_authority.py | d9aa849ae180ed55e3a9a1440fc08c2652968b60e6de11f89b6fec448427e6d3 |
| Reused authority suite and double | nexus/tests/test_postgres_authority.py | 384358bfdb7848705fbf83edc2c59a31b73439b27ca30a3c22c7c76d73f3fc2d |
| Virtual environment launcher | CPython 3.12.10 | 0b471133e110cfb53a061cad528ce8e517d7b9ac41a0a396c39ad795a487fc14 |
| Node executable | 24.14.0 | 63c259c81e5d472b5f11c8d506070130cb04a1ecf84b80377a34ed6ec9048088 |
| Git executable | 2.53.0.windows.1 | da240fe9bc24895b3e04150a4990b8a6ff329ecabcd8f19684c2cc310da5ef3f |

The private harness imports standard library facilities and the existing private authority after the missing-channel guard. No driver import or dynamic loader. The regression tests also reuse the earlier test module. Verification used coverage 7.18.0, Ruff 0.17.7, mypy 1.18.2 and offline OpenSpec 2.4.1. Executable file digests alone do not attest their transitive closure. No new package.

## Historical Linux pins requiring fresh observation

Read the existing repository manifests only. The following hashes describe the recorded packages. No WSL inspection, archive extraction, database execution or native load took place in this step.

| Package | Version | Bytes | Recorded SHA-256 |
|---|---|---:|---|
| postgresql-16 | 16.16-1.pgdg24.04+1 | 16488268 | 5f5d9933de23e7501bb484c8ae6d3bbef787b1fa3692529055b90280443deffa |
| postgresql-client-16 | 16.16-1.pgdg24.04+1 | 1934304 | 58f55da2cb47892b233c15dd1837b3153ab29f448f5634829d08ed1834c1d805 |
| libpq5 | 16.16-1.pgdg24.04+1 | 232060 | 56663d1a026fe9f60a5b9fd0cc8a15f812b1d4beedaed6cbe1fca5c568982460 |
| psycopg | 3.3.9 | 219041 | d2d7d04a1ce6dab4f5b27316bea3b52585cafa2f2d631e5b09dd69823f5c26f6 |
| psycopg-pool | 3.3.3 | 40304 | 9b9cd6a4fcec47a410f7e82d408540e7f77b478509e91b44c1a5457a13e5ff37 |
| typing-extensions | 4.16.0 | 45571 | 481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8 |

- Matched all three wheel pins to evaluation/dependencies/postgres.lock. Use the Python driver implementation only. Pool remains a bundle identity check. Recheck licenses, installed code, source correspondence, SBOM, actual loads and current advisory dispositions before Q. OpenSSL and libxml2 findings remain unresolved here.
- Checked the PGDG alias profile references to the original Python snapshot and 1,944 installed member records. The additional libpq alias makes 1,945 members. The static inventory validator accepted those 1,945 descriptions including three reviewed links alongside synthetic auxiliary pins. The recorded libpq.so.5.16 digest is 78f20132c3ce69cabb650274805295538f7896b46d646665a08b0bd3a95a59b7.
- Verified the WSL-29 and Portability-45 LF manifest pins and the overlay references to host observations, inventory, replacements and historical runs. Counts were 26 base entries, 12 overlay replacements, 49 host inventory entries and 18 replacement archives. These are metadata counts only.
- Ubuntu 24.04 x86-64 system CPython 3.12.3, python3.12-minimal 3.12.3-1ubuntu0.19. Use the Portability-45 observation 665275d9e92ca17f6d04903b20c235ff1071d121c0a920ce1e08b6f234c7091a. The earlier 6aadb2fdb67d93edade833a074619e6be6b060d25ef47b0cebb6f0aa952bd410 belongs to the historical snapshot. The [overlay report](../../../../../docs/phase0/execution/postgres-portability-45/REPORT.md) accounts for this difference. Require actual size, build, standard library, executable, import and loader checks. The dpkg-deb pin for dpkg 1.22.6ubuntu6.7 is f0f00941a4e3701121e31aa2f7d185d6149da05466238e4bbcd819397c9c2084.
- Verify the retained WSL-29 archive against 84ad4d1ecf4ce4714a3f0a78a84c5a527586d556601cf8a70d297515ab8ab8da before separately authorized restoration. Never overwrite a partial restoration. All runtime identities, actual root, owner and runner binding, supervisor executable and observer identity remain unverified. No approved adapter supplies these observations yet.
