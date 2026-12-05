# Python evaluation SBOM

This directory records an offline CycloneDX 1.5 export of the unchanged 71-package evaluation candidate. It is partial dependency evidence for RG-P0-DEPS. It is not an application lockfile, a complete product SBOM or dependency adoption approval.

The local uv 0.11.8 executable resolved the eight direct evaluation inputs with all 71 versions constrained. It used only the retained wheels, with network access and source builds disabled. The resulting lock contains the evaluation project plus 71 distributions. The export omits that project from the component list and retains it as the root metadata component. Every dependency reference resolves.

`lock-attempt.json` and `export.json` retain exact commands, exit codes and stderr. The experimental export warning is preserved. `validation.json` records zero schema errors, exact agreement with the retained distribution identities, 71 wheel hash checks and two rejected negative controls. No package was installed or upgraded.

The exported component records lack wheel hashes and licenses. `artifact-bindings.json` supplies adjacent exact wheel hashes. Native libraries, statically included code, vendored components, models, runtime assets and container images remain outside this inventory. Their qualification remains open.

## Reproduction

Copy this directory's `pyproject.toml` and `uv.lock` into a new disposable directory. Supply that path as `--project` and a writable disposable cache path as `--cache-dir`. Reuse the retained wheel directory. Do not alter the application dependency files.

```sh
/home/mars/.local/bin/uv lock \
  --project /tmp/raggard-resume-05/sbom \
  --offline --no-index \
  --find-links /tmp/raggard-resume-02/artifacts/wheels \
  --no-build --no-python-downloads --python /usr/bin/python3.12 \
  --keyring-provider disabled --cache-dir /tmp/raggard-resume-05/sbom/cache

/home/mars/.local/bin/uv export \
  --project /tmp/raggard-resume-05/sbom --format cyclonedx1.5 \
  --frozen --offline --no-emit-project --no-dev --no-python-downloads \
  --keyring-provider disabled --cache-dir /tmp/raggard-resume-05/sbom/cache \
  --output-file /tmp/raggard-resume-05/sbom/python-evaluation.cdx.json
```

The validation used the existing candidate environment's `jsonschema.Draft7Validator`, `FormatChecker` and `referencing.Registry`. The registry supplied the retained schema locally and rejected external retrieval. The schema came from [CycloneDX's canonical 1.5 schema](https://cyclonedx.org/schema/bom-1.5.schema.json). Its retained SHA-256 is `a00fcba23a44b72179ac1f288be4c3529b59f6e1b3719709a40685f177516b46`.

The structural checks compared normalized component name/version pairs with the retained wheel inventory, resolved all dependency references against component and metadata-root references, and rehashed every selected wheel against `artifact-bindings.json`. Changing a component type to an invalid enum failed schema validation. Removing a component failed identity-set validation. These checks were executed as a one-off validation command. No standalone validation CLI is claimed.

Keep the two controls distinct. A schema-valid document can omit a package. Identity and artifact checks establish the measured inventory's scope; schema validity alone cannot establish completeness.
