# Proposed libpq discovery amendment

Status: proposed, not applied. The current candidate manifest still permits no extra installed members. The current contract requires a reviewed amendment before an alias is created.

Exact psycopg 3.3.9 source uses `ctypes.util.find_library("pq")` on Linux. The observed lookup returns null with the candidate library directory in `LD_LIBRARY_PATH`. The installed tree has `libpq.so.5 -> libpq.so.5.16` but no linker-name alias. No driver import or server startup followed the failed prerequisite.

## Recommended change

Prepare a new candidate-profile manifest revision that explicitly permits exactly one additional relative symlink:

```json
{
  "path": "usr/lib/x86_64-linux-gnu/libpq.so",
  "symlink": "libpq.so.5"
}
```

Bind that revision's digest in the future runner. Preserve the original preparation manifest and 1,944-member installation inventory as immutable evidence. The new profile must verify those members plus exactly this alias, for 1,945 non-directory members. It must reject a regular file, an alternate target, an escaping link, an existing unexpected entry or any other extra member. The additional alias does not change any library bytes.

Create the alias only after review of the concrete manifest and contract amendment. Use exclusive creation and fail if the path already exists unexpectedly. Do not change system loader configuration, install another libpq, use an arbitrary library override or patch ctypes discovery. Record the new member in its own receipt. Historical verification against the original tree must be labeled historical after this intentional change.

## Required proof

First observe library discovery with the reviewed alias in the isolated evaluation context. It must return a usable name. After verifying installed Python and native provenance, import with `PSYCOPG_IMPL=python` and inspect `/proc/self/maps`. Require exactly the selected `libpq.so.5.16` absolute path and version 160016. Discovery success alone is insufficient because the loader could select another library.

Behavioral tests must reject changed targets and substituted files before candidate execution, and accept the exact alias alongside the verified original members. The driver/pool suite, signal cleanup and separate namespace regressions remain mandatory. The amendment does not approve dependency adoption or clear the old 16.15 finding.

An alternative is a separately extracted evaluation root containing the same authenticated bytes and the reviewed alias. That preserves the original installed tree but adds a second root and requires explicit provenance and path binding for it. No alternative root was created in this run.
