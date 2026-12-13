# PostgreSQL candidate alias profile

This revision applies the owner's approval of the [single-alias proposal](../../../docs/phase0/execution/postgres-profile-03/ALIAS-PROPOSAL.md). It supplements the [original evaluation contract](PGDG16-CONTRACT.md). The original manifest and installed-file inventory remain historical snapshots. This revision permits bounded evaluation, not dependency acceptance or production adoption.

## Exact amendment

The new [profile manifest](../../../eval/manifests/postgresql-pgdg16-alias.json) binds the same three authenticated PGDG packages and original 1,944 non-directory members. It permits exactly one extra relative symlink, `usr/lib/x86_64-linux-gnu/libpq.so -> libpq.so.5`. The required resulting inventory has 1,945 members. No library bytes change.

Alias creation must be exclusive and follow independent review of this concrete revision. An existing entry is not silently replaced. The runner must reject a substituted file, wrong target, escaping link or any other extra member before loading dependencies or executing native tools. The original snapshot verifier will correctly reject the intentionally amended tree and must not be rewritten to hide that change.

The new manifest records the restored Python executable, wheel directory and site-packages directory separately from the native root. It pins psycopg 3.3.9, psycopg-pool 3.3.3 and typing-extensions 4.16.0 to their exact hashes and the unchanged candidate lock. Those paths are execution prerequisites, not automatic installation requests.

## Runtime boundary

The runner selects this profile explicitly and pins its manifest digest in trusted code. Changed or caller-generated manifests fail closed. It validates archive identity and contents, all installed native members and the exact extra alias. It validates Python wheel bytes, installed package bytes and required metadata before dependency import. Installer-rewritten RECORD and environment bootstrap files cannot authorize extra package code.

The candidate entry path must prevent automatic site startup before provenance checks, then expose only the verified site-packages directory for dependency imports. The current environment's bootstrap `.pth` file is not a license to run unverified startup code. The selected interpreter and standard library remain part of the host trust boundary, not a newly certified sandbox.

Security review demonstrated that an adjacent `python._pth` can override imports even with `-I -B -S` when the environment interpreter is launched. Supported candidate invocations must therefore start the trusted system interpreter recorded by `environment_snapshot.interpreter_path`, currently `/usr/bin/python3.12`, with those flags. They must never bootstrap through the environment's `bin/python` link. That link remains an inspected artifact, not the candidate launch target. Parent, child and interruption-harness commands share this rule. Environment startup overrides must be rejected before the verified site directory is activated. The negative regression must prove that injected environment startup code cannot execute through the supported entry path.

Discovery must return a usable library name. After import with the Python implementation selected, `/proc/self/maps` must identify exactly the candidate's `libpq.so.5.16` absolute path and the version must be 160016. The server must independently report 160016 over the private Unix socket. Discovery success or version equality alone is insufficient.

The existing 13-case behavioral expectations, finite limits, private socket, TCP denial, JIT-off setting, owned teardown and signal regression obligations remain in force. Candidate results must identify the profile and immutable input hashes. An unexpected observation is investigated rather than relabeled. The historical profile retains its exact security pins and never serves as an automatic fallback.

## Scope limits

Namespace qualification needs its separate locked closure and owned-socket adaptation. Index, RLS, authorization, encryption, recovery, full native/advisory/license review and replacement acceptance remain separate obligations. This revision cannot complete the historical 16.15 disposition or the whole OpenSpec task 3.3.

## Approved clean-loader revision

The owner accepted the [clean-loader proposal](../../../docs/phase0/execution/postgres-profile-04/NATIVE-LOADER-PROPOSAL.md). The [concrete design](../../../docs/phase0/execution/postgres-profile-05/design.md) keeps artifact identities and the manifest digest unchanged. This is an execution-boundary amendment, not an artifact substitution.

Supported candidate Python launches use the pinned host with -I -B -S and a clean native-loader environment. The launcher and its own startup are trusted. Candidate LD_LIBRARY_PATH, LD_PRELOAD, LD_AUDIT and equivalent loader controls must never reach this startup. Full provenance verification precedes candidate library loading, package activation and candidate-aware subprocess environments. Preflight does not load candidate native code.

After verification, the same process explicitly loads the verified absolute libpq path. Unmodified driver discovery may temporarily use the verified library directory. The process restores its clean environment afterward and retains the library handle. Exact mapped-library and version checks remain required. There is no internal execution-stage flag or environment-token bypass. Parent, supervised child and interruption entry share this boundary. Native programs and fallback cleanup receive candidate-aware environments only after verification.

Acceptance requires observed SONAME reuse, a bounded negative startup fixture with a positive control, existing candidate regressions, independent review, all13 expected live classifications and both signal cleanup checks. This amendment does not certify the host library closure or protection against concurrent same-user mutation.
