# KonamCAD Packaging and License Evidence Audit

**Status:** Source-level evidence audit; release readiness remains blocked pending built-artifact inspection and qualified compliance review.  
**Baseline:** `main` after PR #5 merge (`c88c34bd20d7b8f6a33959a655b14d7bf4bce7df`).  
**Scope:** Windows installer, Linux AppImage, macOS bundle, and license/notice evidence visible in the repository.  
**Limitations:** This is not a legal opinion, SPDX/SBOM determination, or proof that any built package satisfies all distribution obligations.

## 1. Executive findings

The repository has platform packaging scripts and several license materials, but it does not yet demonstrate a complete, reproducible third-party license/notice set inside each distributable artifact. The current packaging metadata is insufficient to establish that every binary dependency's applicable license, copyright notice, source offer, and other required material is included in the final Windows, Linux, and macOS packages.

No package identity, license, copyright, attribution, installer behavior, or release workflow was changed as part of this audit.

## 2. Platform packaging evidence

### Windows

Evidence inspected:

- `package/WindowsInstaller/Settings.nsh`
- `package/WindowsInstaller/FreeCAD-installer.nsi`
- `package/WindowsInstaller/include/declarations.nsh`
- `package/WindowsInstaller/setup/install.nsh`
- `package/WindowsInstaller/setup/uninstall.nsh`
- `package/WindowsInstaller/README.md`

Findings:

- The output installer filename is branded `KonamCAD_...`.
- The installer source and staging defaults retain FreeCAD names and paths.
- Public-facing installer strings include KonamCAD branding and FreeCAD attribution.
- Internal executable names, registry keys, install directory, user-data directory, shortcuts, file associations, and uninstall logic are derived from inherited application identifiers.
- The installer declarations point to `license.rtf`; the repository contains `package/WindowsInstaller/License.rtf` and a separate `LICENSE` file. The exact staged file mapping, displayed text, and contents of the final installer have not been verified.
- The installer README remains upstream-oriented and describes a manual NSIS build. It is not evidence of a successfully built or tested KonamCAD installer.

Required evidence before release:

1. Build the installer from a pinned candidate and inspect the actual NSIS payload and displayed license.
2. Verify the case-insensitive source-to-staging mapping for the license RTF on the actual Windows build environment.
3. Test fresh install, side-by-side install with upstream FreeCAD, upgrade, rollback, and uninstall.
4. Verify uninstall cannot remove another installation's shared file associations, registry entries, or user data.
5. Capture installer metadata and payload inventory for the release evidence bundle.

### Linux AppImage

Evidence inspected:

- `package/bundle/linux/create_bundle.sh`

Findings:

- The script copies the Pixi environment into an AppDir, then removes selected development and test files.
- It retains the upstream `freecad` and `freecadcmd` executable names.
- It copies the upstream desktop file and changes visible `Name` and `GenericName` values to KonamCAD while retaining the upstream desktop-file ID.
- The generated artifact name uses a KonamCAD prefix.
- It writes `pixi list -e default` to `AppDir/packages.txt`. This is a package-name/version inventory, not a license/notice manifest.
- The script downloads AppImage tooling at build time. The exact downloaded tool digest/version is not pinned in this script.
- The script contains an optional upload path controlled by `UPLOAD_RELEASE`; it is not suitable as an approval-separated publication workflow without further refactoring.

Required evidence before release:

1. Inspect the final AppImage filesystem and desktop integration, including MIME types and parallel installation.
2. Verify the final artifact includes applicable license texts, copyright notices, attribution, and required corresponding-source information.
3. Pin or verify the AppImage tooling by immutable version and digest.
4. Keep candidate construction separate from any release upload path.

### macOS

Evidence inspected:

- `package/bundle/osx/create_bundle.sh`
- `package/bundle/osx/Info.plist.template`

Findings:

- The bundle directory and executable remain `FreeCAD.app` / `FreeCAD`.
- The visible application menu name is set to KonamCAD.
- The bundle identifier is `org.konamcad.KonamCAD`.
- Document types, extensions, and type identifiers retain FreeCAD compatibility names.
- The artifact filename is constructed with a FreeCAD prefix in the inspected script.
- The script writes a Pixi package list to `FreeCAD.app/Contents/packages.txt`; this is not a license/notice manifest.
- The script runs command-line and Pivy smoke tests, but source inspection does not establish that a complete signed, notarized, launch-tested macOS artifact exists.
- Bundle signing and notarization must be verified against the actual final bundle after packaging.

Required evidence before release:

1. Inspect the final app bundle, metadata, launcher, icons, document associations, and artifact naming.
2. Verify license and notice material in the actual bundle.
3. Build and launch on each claimed architecture.
4. Verify code signing, hardened runtime, notarization, Gatekeeper acceptance, and update behavior on the exact release artifact.

## 3. License and notice evidence found in source

The complete repository tree at the audit baseline contained these license/copyright-related paths:

| Path | Source-level evidence |
|---|---|
| `LICENSE` | GNU LGPL version 2.1 text |
| `package/WindowsInstaller/LICENSE` | Additional LGPL license text |
| `package/WindowsInstaller/License.rtf` | Installer-facing rich-text license material |
| `src/3rdParty/Clipper2/LICENSE` | Boost Software License 1.0 |
| `src/3rdParty/FastSignals/LICENSE` | MIT License |
| `src/3rdParty/PyCXX/CXX/COPYRIGHT` | Copyright material; license classification requires inspection |
| `src/3rdParty/libE57Format/LICENSE.md` | Boost Software License 1.0 |
| `src/3rdParty/libE57Format/extern/CRCpp/LICENSE` | Third-party license text |
| `src/3rdParty/libkdtree/COPYING` | Artistic License 2.0 |
| `src/3rdParty/lru-cache/LICENSE` | MIT License |
| `src/App/License.h` | Application license catalogue and SPDX LGPL-2.1-or-later header |
| `src/Doc/LICENSE.html` | Documentation license material |
| `src/Tools/LicenseChecker.py` | Source-file license-text presence checker |
| `tests/src/App/License.cpp` | Tests for application license catalogue |

This list is a repository path inventory, not a complete dependency-license inventory. It does not classify every source file, generated component, vendored dependency, Pixi/Conda package, PyPI dependency, platform system library, or tool copied into a distributable.

## 4. Existing checks are not a release SBOM

The repository's `src/Tools/LicenseChecker.py` scans selected source/header/Python extensions for a set of license phrases and excludes selected paths. It is useful as a source hygiene check, but it does not:

- resolve licenses for all transitive build/runtime dependencies;
- inspect binary artifacts or package contents;
- map components to exact versions, hashes, and source locations;
- identify all notices that must accompany each redistributed component;
- prove that source offers or relinkable object files are supplied where applicable;
- generate a per-platform SBOM or a legally reviewed compliance bundle.

The application license catalogue in `src/App/License.h` is a list of license identifiers and URLs used by the application; it is not a complete inventory of licenses for every component shipped in the application.

The Pixi package lists generated by the Linux and macOS bundlers record package names/versions only. They do not establish each package's license or whether its notice material is present.

## 5. Required release compliance evidence

Before any public binary distribution, create a per-artifact evidence set containing:

1. Exact source commit, upstream FreeCAD commit/version, downstream revision, build workflow/run, and target architecture.
2. Resolved direct and transitive runtime dependency inventory with exact versions and immutable package/build identifiers.
3. License expression and source evidence for each shipped component, with manual review for ambiguous, dual, custom, or missing license data.
4. Required copyright, attribution, and license texts, mapped to the package paths where they appear.
5. Corresponding-source and relinking/source-offer assessment for each applicable license and distribution method.
6. Final package file listing and a check that every required notice is actually present in the artifact.
7. SBOM in a standard machine-readable format, with checksums and provenance linked to the exact artifact.
8. A release-specific compliance review before publication.

The evidence should be generated independently for Windows, Linux, and macOS because the package contents and dependency sets differ.

## 6. Recommended implementation sequence

1. Add a candidate-only dependency inventory/SBOM generation step using the resolved platform environments, not only the top-level Pixi manifest.
2. Collect license metadata and source references for every resolved runtime package.
3. Generate a notice bundle and fail candidate validation when required metadata is missing or ambiguous.
4. Add package-inspection checks that confirm the notice bundle and required license files are included in each final artifact.
5. Add platform smoke tests and artifact metadata capture.
6. Obtain qualified licensing/compliance review before authorizing public distribution.
7. Only after these controls are demonstrated should the release workflow proceed to public publication.

## 7. Explicit non-actions

This audit does not:

- determine that the repository or any binary package is legally compliant;
- change the LGPL or any third-party license, notice, copyright, or attribution;
- remove or replace upstream FreeCAD materials;
- rename executables, application bundles, package identities, registry keys, desktop IDs, or file associations;
- create or publish installers, AppImages, macOS bundles, release tags, or marketplace submissions;
- add signing credentials, paid services, or marketplace accounts;
- authorize a public release.

## Conclusion

KonamCAD's visible product branding is already present in parts of the packaging system, but the actual package identity and compatibility behavior remain inherited and require platform testing. The source repository contains several license materials, yet there is not enough evidence to claim complete third-party compliance inside distributable artifacts. The next technical milestone is a candidate-only, per-platform SBOM and notice-generation pipeline with package-content verification.