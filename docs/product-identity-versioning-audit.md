# KonamCAD Product Identity and Versioning — Technical Audit

**Status:** Evidence-based recommendation; no identity or version fields changed  
**Repository baseline:** `main` at `99e903ef825a1161edc6ed4b8911a7bf9866ba5d`  
**Purpose:** Separate KonamCAD's public product identity from inherited FreeCAD technical identifiers and define a safe downstream versioning direction.

## Executive recommendation

**Do not rename the inherited FreeCAD technical identity globally.** Keep the existing upstream-derived build identity and compatibility identifiers stable while KonamCAD establishes a distinct public product identity.

The repository already contains deliberate KonamCAD-facing branding, but the build and packaging system still depends on many FreeCAD identifiers. The safest path is a documented identity map plus a dedicated downstream release manifest and channel-specific version rendering—not a blanket change to `version.json`, executable names, registry keys, desktop IDs, bundle paths, or data formats.

This document is a technical recommendation, not a license opinion or authorization to change public product identity, licensing, or release policy.

## 1. Identity map

| Identity layer | Current evidence | Recommended treatment |
|---|---|---|
| Public product name | README, brand assets, Windows installer output, Linux desktop display name, macOS menu/disk-image name use **KonamCAD**. | Use **KonamCAD** consistently in user-visible product copy, website/store listings, release titles, installer UI, and artwork. |
| Upstream relationship | README and BRANDING.md describe KonamCAD as an independently branded downstream distribution of FreeCAD. | Keep this disclosure visible. Do not imply that KonamCAD is the original FreeCAD project or is endorsed by its maintainers. |
| CMake project identity | Root CMake reads `name` from `version.json` and passes it to `project()`; current value is `FreeCAD`. | Preserve for now. Changing it can affect generated project/package metadata and any consumers relying on `PROJECT_NAME`. First inventory all downstream consumers and test. |
| Upstream version source | `version.json` currently contains `27.1.0-dev` and `name: FreeCAD`. | Treat this as the inherited upstream source version during the initial downstream phase. Do not present it as an independently chosen KonamCAD release number. |
| Pixi workspace | `pixi.toml` uses workspace name `FreeCAD` and version `27.1.0`; `sync_version.py` updates its version from `version.json`. | Keep workspace/internal identity stable until a controlled build proves a rename is safe. The user-facing app can still be KonamCAD. |
| Fedora/RPM identity | `package/fedora/freecad.spec` currently uses package name `freecad`; `sync_version.py` derives the RPM `Name` from `version.json.name.lower()`. | Do not change the source `name` field casually: it would also change the RPM package name when the sync tool runs. Decide package naming and upgrade/conflict behavior separately. |
| Runtime executable and command names | Bundling scripts explicitly copy and invoke `freecad` / `freecadcmd`; Windows installer derives `APP_NAME` from `FreeCAD.ConfigGet('ExeName')`. | Preserve during this compatibility phase. Renaming requires a full launcher, scripts, plugins, automation, file-association, and upgrade audit. |
| Linux desktop integration | The AppImage script copies the upstream desktop file and changes visible `Name` / `GenericName` to KonamCAD, while retaining `org.freecad.FreeCAD` as desktop-file ID and `freecad` as runtime executable. | Keep the compatibility ID for now; test desktop registration, MIME associations, parallel installation, and upgrades before any ID migration. |
| macOS application identity | Info.plist uses bundle ID `org.konamcad.KonamCAD` and substitutes the menu name as KonamCAD; the bundle directory, executable, launcher target, icon filename, and artifact prefix still use FreeCAD. | Keep the existing bundle ID. Treat bundle path/executable/icon renames as a separate migration requiring launch, signing, notarization, update, file-association, and extension tests. |
| Windows installer identity | Installer filename is KonamCAD-branded; installer derives application executable name at build time. Registry keys, install directory, user-data folder, shortcuts, and file associations are constructed from inherited application identifiers. | Keep current registry/install/user-data identifiers until a side-by-side install and upgrade plan exists. Public installer labels should remain KonamCAD. |
| Document and plugin compatibility | Existing extensions include `.FCStd`, `.FCMacro`, `.FCMat`, and `.FCScript`; FreeCAD APIs, modules, libraries, and workbench ecosystem are inherited. | Preserve file extensions, document format identifiers, Python/API/module compatibility, and plugin expectations unless a separately tested migration is approved. |
| Copyright, licenses, and notices | Source contains FreeCAD copyright and LGPL notices and third-party attribution. BRANDING.md requires these to remain. | Preserve all upstream and third-party notices. Branding must not remove attribution or alter license declarations. |

## 2. Versioning findings

### Current source of truth

The current `version.json` values are:

- Project name: `FreeCAD`
- Upstream version: `27.1.0`
- Suffix: `dev`
- Build version: `0`

The root `CMakeLists.txt` reads the project name and version fields from this file. The `src/Tools/sync_version.py` script then synchronizes the Pixi workspace version and Fedora spec package name/version. The Windows installer obtains version components from the staged runtime via `FreeCAD.Version()`; the macOS bundler reads `version.json` directly; the Linux bundler uses its supplied `BUILD_TAG`. These paths do not yet establish one verified downstream release-version contract.

The upstream FreeCAD release documentation describes `version.json` as the version input and the sync tool as the mechanism for updating related packaging metadata. It also distinguishes `build_version` as a rebuild counter for the same upstream version. See:

- [FreeCAD release build and version instructions](https://www.freecad.org/dev/tech/packages/)
- [FreeCAD CMakeLists.txt](https://github.com/FreeCAD/FreeCAD/blob/main/CMakeLists.txt)
- [FreeCAD versioning / single-source-of-truth issue #25392](https://github.com/FreeCAD/FreeCAD/issues/25392)

### Risks of changing `version.json.name`

Changing `name` from `FreeCAD` to `KonamCAD` is not just a display-name edit:

1. CMake passes the value to `project()`.
2. The version sync tool lowercases the value to set the Fedora RPM `Name`.
3. Other build, packaging, and generated metadata may consume CMake project identity.
4. A package rename can affect install/upgrade paths, dependency names, scripts, and downstream package-manager behavior.

The upstream project has explicitly identified project-name/version propagation across packaging systems as a challenge for forks and downstream distributions. This reinforces the need for an explicit downstream metadata layer rather than changing one field and assuming all consumers are safe.

### Recommended downstream version model

Use two clearly distinguished concepts:

- **Upstream base version:** the exact FreeCAD source version represented by the pinned upstream commit (currently the repository metadata says `27.1.0-dev`).
- **KonamCAD distribution revision:** a downstream release/build revision owned by KonamCAD, recorded separately and rendered into each distribution channel's accepted package-version syntax.

A future dedicated manifest should contain, at minimum:

- `product_name`: `KonamCAD`
- `upstream_project`: `FreeCAD`
- `upstream_version`: sourced from the upstream version metadata, not manually retyped
- `upstream_commit`: immutable source commit
- `downstream_revision`: KonamCAD's own monotonically increasing distribution revision
- `release_channel`: development, candidate, or stable
- `artifact_version`: derived per platform/package format where required

The manifest should avoid duplicating values that can be generated from `version.json`. The implementation should make upstream version drift detectable and ensure every artifact can be traced to the exact upstream commit and downstream revision.

**Do not finalize a public version string yet.** First pin the upstream source baseline intended for the first KonamCAD candidate, then test the version mapping against Windows installer metadata, macOS bundle metadata, Linux AppImage/Flatpak/Snap metadata, RPM/DEB package rules, and GitHub release tags. Package managers have different version ordering rules; a single display string should not be blindly copied into every format.

## 3. Recommended identity policy

1. **Public display identity:** KonamCAD.
2. **Upstream attribution:** “KonamCAD is an independently branded downstream distribution based on FreeCAD.” Preserve the existing non-affiliation statement.
3. **Internal compatibility identity:** retain FreeCAD technical names where they are consumed by binaries, build scripts, APIs, plugins, document formats, desktop integration, registry entries, or user-data paths.
4. **New downstream metadata:** introduce an explicit KonamCAD release manifest in a separate, reviewed implementation change.
5. **Version relationship:** identify every release by both the upstream source version/commit and the KonamCAD downstream revision.
6. **Platform rendering:** derive each package's version from the manifest through tested platform-specific rules.
7. **Migration discipline:** any executable, registry, bundle ID, desktop ID, package name, or user-data path migration requires an explicit compatibility and upgrade plan.
8. **Attribution discipline:** retain FreeCAD and third-party copyright, license, and notice material.

## 4. Safe implementation sequence

### Identity work

- Build a machine-readable inventory of public labels and compatibility identifiers.
- Add tests that enforce expected KonamCAD display labels without banning legitimate FreeCAD technical identifiers.
- Keep compatibility-sensitive identifiers unchanged until package-level tests exist.

### Version work

- Define and review the downstream release-manifest schema.
- Add a read-only validation tool first; it must compare manifest upstream version/commit with the checked-out source.
- Add platform-specific version renderers with unit tests.
- Integrate the manifest into candidate metadata only after the renderer tests pass.
- Keep GitHub release creation and marketplace publication outside candidate-building workflows and behind the existing owner-approval controls.

### Validation required before any identity migration

- Build and launch on Windows, macOS, and Linux.
- Test parallel installation alongside upstream FreeCAD.
- Test upgrade and uninstall without deleting another product's files or user data.
- Test document open/save, file associations, macros, Python modules, workbenches, and plugin discovery.
- Inspect generated installer/bundle/package metadata, not just source strings.
- Verify code-signing/notarization behavior after any macOS bundle-path or executable change.

## 5. Decisions deliberately not made

This audit does not authorize or decide:

- Renaming `version.json.name` or changing the CMake project name.
- Renaming runtime executables, internal libraries, Python modules, file extensions, registry keys, desktop-file IDs, bundle IDs, or user-data folders.
- Changing the upstream base version or selecting the first public KonamCAD version string.
- Renaming Fedora/RPM package identities or changing package-manager upgrade behavior.
- Changing licenses, copyright notices, attribution, or upstream contribution policy.
- Creating tags, release candidates, GitHub Releases, installers, marketplace submissions, signing credentials, or paid accounts.

## Conclusion

KonamCAD should be visibly and consistently branded as **KonamCAD**, while remaining technically compatible with the FreeCAD foundation wherever the inherited ecosystem depends on those identifiers. The first safe implementation step is a separate, validated downstream release manifest—not a global FreeCAD-to-KonamCAD rename.
