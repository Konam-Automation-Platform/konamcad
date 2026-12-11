# Candidate SBOM inventory: implementation notes

## What is implemented

`src/Tools/konamcad_sbom.py` reads the repository's resolved `pixi.lock` and emits:

- a platform-specific CycloneDX 1.6 component inventory;
- package versions, source URLs, build strings, and SHA-256 hashes; Conda name/version/build values are derived from the immutable package artifact filename when Pixi lock records omit explicit fields;
- license values exactly as recorded by Pixi, without silently converting custom strings into SPDX identifiers;
- a separate review report listing components with missing license metadata.

The tool accepts exact platform keys from the lockfile (for example `linux-64`, `win-64`, `osx-64-macos-14-0`, and `osx-arm64-macos-14-0`).

## Important limitations

This is a first-stage resolved-environment inventory. It is not proof of the contents of a final KonamCAD binary package:

- the Linux and macOS bundle scripts remove selected files after environment resolution;
- Windows packaging may stage a different subset of files;
- system libraries, source-built components, submodules, generated code, and other packaging inputs may not be represented by the Pixi lock;
- a license identifier in package metadata does not prove that the required license text or attribution is included in the final artifact;
- missing license metadata must be manually resolved; it must never be interpreted as permission to redistribute.

The report therefore always marks compliance as `NOT_ASSESSED` and `notice_bundle_verified` as `false`.

## Local use

Run inside the repository Pixi environment, which already provides PyYAML:

```bash
pixi run python src/Tools/konamcad_sbom.py \
  --lockfile pixi.lock \
  --platform linux-64 \
  --output build/compliance/konamcad-linux-64.cdx.json \
  --review-report build/compliance/konamcad-linux-64-license-review.json \
  --source-commit "$(git rev-parse HEAD)"
```

Repeat for each exact platform key in `pixi.lock`. Keep outputs attached to a candidate build as evidence; do not publish them as a compliance certificate.

## Validation

Unit tests use synthetic lockfile fixtures to verify platform filtering, source/hash metadata, license reporting, fail-closed handling of unknown platforms, and distinct Conda artifact identities where package names differ only by hyphen versus underscore. They run with the existing `src/Tools/tests` unittest suite in the Pixi workflow.

## Next implementation stages

1. Execute the inventory for every release target and review all missing/custom license metadata.
2. Resolve runtime package scope against the actual staged bundle contents.
3. Generate a reviewed notice bundle from authoritative upstream license texts.
4. Add package-content checks proving the notices are present in each candidate artifact.
5. Attach SBOM, review report, file inventory, checksums, and provenance to candidate artifacts only.
6. Obtain qualified licensing review before any public binary distribution.
