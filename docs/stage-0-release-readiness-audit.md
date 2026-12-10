# KonamCAD Stage 0 — Release Readiness Audit

**Status:** Initial evidence-based audit  
**Scope:** Existing repository state on `main`; no build, signing, release, or marketplace actions performed  
**Purpose:** Identify blockers before implementing candidate-building or publishing automation.

## Executive assessment

**Release readiness: NOT READY.** The repository has meaningful KonamCAD branding work and inherited FreeCAD packaging/build infrastructure, but it is not yet safe to automate public release creation. The highest-priority blockers are inconsistent product/version identity, inherited release automation with public side effects, incomplete platform evidence, and unverified packaged-license/notice output.

This audit is a technical readiness assessment, not legal advice or a final license-compliance opinion.

## Readiness matrix

| Area | Observed evidence | Status | Required action |
|---|---|---|---|
| Product/version identity | `version.json` still sets `name: FreeCAD`; CMake reads this value into `project()` and package version identity. | Blocked | Decide downstream version/product identity while preserving required compatibility names. Audit all consumers before changing metadata. |
| Windows installer | Installer output filename is KonamCAD-branded in `package/WindowsInstaller/Settings.nsh`; installer script, staging paths, registry/upgrade logic and many labels still reference FreeCAD. | Partial | Trace install/uninstall/upgrade identity, registry keys, shortcuts, file associations and output paths. Do not rename compatibility-sensitive keys without an upgrade plan. |
| Linux bundle | AppImage output name and visible desktop name are KonamCAD; desktop-file ID remains `org.freecad.FreeCAD`, and runtime executable remains `freecad`. | Partial | Confirm desktop integration, update behavior, file associations and compatibility rationale. Preserve upstream IDs unless a migration plan exists. |
| macOS bundle | Bundle identifier is `org.konamcad.KonamCAD` and menu/disk-image display name is KonamCAD; app bundle path, executable, icon names and generated artifact prefix still use FreeCAD. | Partial / blocker | Align public-facing bundle and artifact identity, document compatibility identifiers, and test install/launch/update behavior on supported macOS versions. |
| Branding validation | `.github/workflows/konamcad-branding.yml` checks selected assets, desktop/app identity and package branding. | Partial | Expand checks only after identity decisions; current checks validate selected strings, not produced installers or runtime behavior. |
| PR CI | Primary CI includes Prepare, Ubuntu and Lint. Windows/Pixi validation is in the approved workflow and gated by an `Approved:` PR label. | Partial | Obtain real Windows and Pixi evidence on an approved test PR; skipped jobs are not passes. |
| macOS build/test evidence | macOS targets appear in inherited release build matrix; no current PR macOS build evidence was found in the reviewed checks. | Blocked | Run controlled candidate builds and package smoke tests on the intended macOS architectures/versions. |
| Release workflow safety | `.github/workflows/build_release.yml` responds to published releases, weekly schedule and manual dispatch. Its non-release path creates development releases; it grants write permissions and uploads source/binaries to GitHub Releases. | Blocked | Do not reuse as-is. Split candidate creation from publication, remove implicit tag/release creation from candidate jobs, and scope write permissions to an approved publication job. |
| Signing / notarization | Existing release workflow and macOS scripts reference Apple signing/notarization secrets; unsigned/local paths also exist. | Unverified | Inventory actual secret requirements and channel rules. No certificates, accounts or paid services have been purchased or configured as part of this audit. |
| Licensing / notices | Root LGPL license is present and packaging folders contain license material; this audit did not establish a complete generated third-party notice bundle in each final package. | Blocked pending evidence | Inventory bundled dependencies and their licenses, verify source/object-code offer obligations as applicable, and inspect actual Windows/macOS/Linux package contents. Seek qualified legal review before public distribution if needed. |
| Artifact provenance / checksums | Existing Windows installer information mentions SHA-256; no unified candidate manifest/provenance process has been verified across all platforms. | Blocked | Implement per-artifact SHA-256, immutable source tag/commit manifest and provenance after candidate pipeline design is approved. |
| Marketplace readiness | Distribution channels are selected, but account/API/credential readiness has not been established in this repository audit. | Not assessed / not ready | Verify each channel's current packaging and submission requirements before adding credentials or adapters. |

## Key technical findings

### 1. Version and product identity are not yet resolved

- `version.json` currently identifies the project as `FreeCAD` and carries version `27.1.0-dev`.
- Root `CMakeLists.txt` reads `name` from `version.json` and passes it to CMake `project()`.
- The macOS bundle script derives its version from `version.json`, but creates an artifact name with a `FreeCAD_` prefix.
- Linux packaging creates a `KonamCAD_` AppImage name.
- Windows installer output is already named `KonamCAD_...`.

**Recommendation:** Treat the product display name, downstream version policy, internal executable names, bundle identifiers, desktop-file IDs, registry keys and artifact names as separate identity layers. Define an explicit mapping before changing any of them. A blanket replacement of FreeCAD strings is unsafe and could break file compatibility, upgrades, plugins, automation and user data.

### 2. Existing release workflow is unsafe as a KonamCAD candidate workflow

The inherited `.github/workflows/build_release.yml` has:
- `release: published`, weekly `schedule`, and unrestricted `workflow_dispatch` triggers.
- A non-release path that creates a development GitHub Release/tag.
- Source and platform artifact uploads to GitHub Releases.
- Write permissions for release creation/upload.
- A build matrix spanning Linux x86_64/ARM64, macOS Intel/Apple Silicon variants, and Windows x86_64.
- Apple signing/notarization secret references.

**Recommendation:** Keep it disabled from KonamCAD publishing use until refactored. Candidate jobs must only build and stage artifacts. They must not create tags/releases, overwrite assets, or access marketplace credentials. Publication should be a separate protected, owner-approved workflow.

### 3. Current CI is not release-platform proof

- The standard PR workflow runs Prepare, Ubuntu and Lint.
- Windows and Pixi are in a separate approval-gated workflow and may be skipped when the PR lacks the required approval label.
- A successful Ubuntu build does not validate Windows installers, macOS bundles, Flatpak or Snap packages.
- The branding workflow checks source-level configuration, not installation and launch of final artifacts.

**Recommendation:** Define a platform/architecture support matrix and collect package-level evidence for every target before calling a release candidate complete. A skipped job must remain marked skipped/unverified.

### 4. Packaging identity has deliberate compatibility remnants

Examples found:
- Linux uses the upstream desktop-file ID `org.freecad.FreeCAD` and `freecad` executable while changing the visible name to KonamCAD.
- macOS uses a KonamCAD bundle identifier but a `FreeCAD.app` bundle path and `FreeCAD` executable.
- Windows has a KonamCAD installer filename while retaining FreeCAD references in installer internals.

These remnants may be intentional compatibility decisions. They require explicit documentation and tests, not automatic renaming.

### 5. Licensing and package notices need artifact-level verification

The root LGPL license and some packaging-specific license files are present. The repository contains many bundled third-party components. This source-level observation does not prove that all notices and required source/offer information are included in each distributable package.

**Recommendation:** Build a dependency/license inventory, identify how each package carries notices, and inspect actual staged package contents. Do not change license declarations or remove upstream attribution as part of routine branding work.

## Stage 0 blockers and exit criteria

Stage 0 is complete only when all of the following are recorded and reviewed:

1. A product identity map distinguishes user-visible KonamCAD branding from upstream compatibility identifiers.
2. A versioning decision is documented, including how KonamCAD versions relate to upstream FreeCAD versions.
3. Windows, macOS and Linux package paths, outputs, architectures and install/upgrade behavior are mapped.
4. Each intended release target has a tested build and package-level smoke-test plan; unsupported targets are explicitly identified.
5. The inherited release workflow's side effects, permissions, triggers and signing dependencies are fully mapped.
6. Each package has an evidence-backed license/third-party notice inventory.
7. Candidate artifacts can be traced to an immutable source commit and verified by checksums.
8. Marketplace account/API requirements are verified separately, with no secrets or paid commitments assumed.

## Recommended implementation order

1. Resolve product/version identity decisions and document compatibility names.
2. Complete Windows and macOS platform evidence and inspect package outputs.
3. Verify license and third-party notice contents in staged packages.
4. Refactor release workflow into candidate-only build and separately approved publication.
5. Add a unified artifact manifest, checksums and provenance.
6. Only then implement channel-specific marketplace adapters.

## Explicit non-actions

This audit does not:
- Change product names, version metadata, compatibility identifiers or licensing.
- Create tags, GitHub Releases, marketplace submissions or public packages.
- Configure or expose signing credentials.
- Purchase certificates, accounts or services.
- Enable APKPure or create an Android build.
