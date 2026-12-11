# KonamCAD Platform Package Evidence and Runtime Test Plan

**Status:** Source-level packaging audit complete; installed-package behavior not yet verified  
**Baseline:** `main` after merge of PR #7, commit `0b720fc0edc2526e283830896ae91b02624b9495`  
**Scope:** Windows installer, macOS DMG/application bundle, Linux AppImage, and the evidence required before distribution-channel expansion.

## Executive summary

The repository contains inherited packaging paths for Windows, macOS, and Linux. They are not equally validated:

- **Windows:** an NSIS installer definition and upgrade/uninstall logic exist. The installer source sets a Windows 10 build 17763 minimum and includes legacy-install handling. The checked evidence does not establish a successful KonamCAD installer build or an installed Windows runtime test.
- **macOS:** a `FreeCAD.app` bundle is assembled into a DMG. The bundle uses the KonamCAD bundle identifier and visible menu name, while retaining FreeCAD executable, bundle directory, icon and artifact-prefix identifiers. The packaging script runs command-line and Pivy smoke tests. These are build-time checks, not evidence of a GUI launch or upgrade test on a clean Mac.
- **Linux:** an AppImage is assembled for Linux x86_64 and aarch64 in the inherited release matrix. The AppImage uses KonamCAD visible labels but retains the upstream desktop-file ID and runtime executable. The launcher explicitly requires x86-64-v2 on x86_64. The packaging script runs command-line and Pivy smoke tests; no desktop-session, install/update, or clean-host runtime evidence is recorded here.
- **Flathub and Snap:** no complete Flatpak or Snap packaging/validation path was identified in the repository tree reviewed for this audit. These remain future channel adapters, not currently validated deliverables.

**Conclusion: NOT READY for public distribution.** Source-level packaging exists, but release readiness requires candidate artifacts and repeatable package-level install, launch, upgrade, uninstall, and notice checks on each supported target. A source audit or successful Ubuntu CI run cannot substitute for those tests.

This document records evidence and test requirements only. It does not change packaging code, product identity, versioning, licensing, release workflows, or distribution-channel decisions.

## 1. Platform evidence matrix

| Platform / artifact | Source evidence | What is actually checked in source | Not yet demonstrated |
|---|---|---|---|
| Windows / NSIS installer | `package/WindowsInstaller/FreeCAD-installer.nsi`, `Settings.nsh`, `include/init.nsh`, `include/legacyUpgrade.nsh`, `setup/install.nsh`, `setup/uninstall.nsh` | Installer is Unicode NSIS 3.x; multi-user install; minimum Windows build 17763; checks whether FreeCAD/FreeCADCmd is running; registry-based install discovery; legacy uninstall safety checks; installs payload and writes uninstaller. | A KonamCAD-branded installer built from a pinned candidate; clean install; existing FreeCAD coexistence; in-place upgrade; rollback/failure behavior; uninstall preserving unrelated files and user data; signed installer validation. |
| macOS / DMG containing app bundle | `package/bundle/osx/create_bundle.sh`, `Info.plist.template`, `launcher/`, `package/scripts/macos_sign_and_notarize.zsh` | Bundle assembled under `FreeCAD.app`; `CFBundleIdentifier=org.konamcad.KonamCAD`; visible menu name substituted as KonamCAD; executable and icon retain FreeCAD names; artifact prefix is `FreeCAD_`; deployment target is supplied by build matrix; CLI version and Pivy import smoke tests; optional signing/notarization path. | Clean-host GUI launch on each target macOS version/architecture; Gatekeeper and notarization acceptance; QuickLook/thumbnail extensions; file associations; first launch; upgrade/replacement; uninstall; Intel and Apple Silicon behavior. |
| Linux / AppImage | `package/bundle/linux/create_bundle.sh`, `AppDir/AppRun`, `src/XDGData/org.freecad.FreeCAD.desktop` | Copies resolved Pixi environment; visible desktop labels changed to KonamCAD; retains desktop-file ID `org.freecad.FreeCAD`, executable `freecad`, icon ID; launcher checks x86-64-v2 on x86_64; CLI version and Pivy import smoke tests; AppImage creation uses AppImage tooling. | Clean-host GUI launch on supported distributions/desktops; x86_64-v2 and aarch64 hardware coverage; Wayland/X11 behavior; MIME/file associations; desktop integration; update behavior; AppImage portability; uninstall/cleanup behavior. |
| Linux / RPM | `package/fedora/freecad.spec` | An upstream Fedora RPM spec exists and retains FreeCAD package identity. | Not an approved KonamCAD release channel in the current channel plan; no KonamCAD package identity, downstream upgrade, or artifact test is established. Do not infer RPM readiness from the spec's presence. |
| Linux / Flatpak (Flathub) | No complete manifest/build/test path identified in the reviewed repository tree. | None verified. | Manifest, runtime/SDK choice, permissions, sandbox integration, app ID, desktop/MIME integration, build and Flathub validation. |
| Linux / Snap Store | No complete Snapcraft configuration/build/test path identified in the reviewed repository tree. | None verified. | Snapcraft definition, confinement choice, interfaces, app command, build, staged-channel and installation tests. |

## 2. Detailed source findings

### Windows

1. The NSIS installer is assembled from `FreeCAD-installer.nsi` and includes separate initialization, install, configure and uninstall scripts.
2. The source sets the minimum Windows build to 17763 (Windows 10, version 1809).
3. The installer detects running application processes and blocks installation/uninstallation while the application is running.
4. Install discovery uses Windows registry entries. The legacy upgrade helper checks whether an existing installation directory contains only recognized payload entries before allowing an older uninstaller to remove it.
5. The installer has per-user/multi-user behavior and writes an uninstaller into the selected installation directory.
6. The installer README describes a manual NSIS build process and requires the staged FreeCAD payload to be present. The existence of this recipe does not prove that a current KonamCAD installer has been built or tested.
7. The inherited Windows CI workflow can build Windows source, but approval-gated or skipped Windows checks must not be described as package validation.

**Windows risk to resolve:** determine how a KonamCAD installation coexists with an upstream FreeCAD installation, including registry keys, install paths, shortcuts, file associations, user preferences and uninstall ownership. No blanket rename of inherited registry or user-data identifiers is proposed.

### macOS

1. `create_bundle.sh` copies the resolved Pixi environment into `FreeCAD.app/Contents/Resources`, stages the launcher and creates a DMG.
2. The bundle identifier is `org.konamcad.KonamCAD`; the display/menu name is KonamCAD.
3. The app directory, executable, icon file and artifact filename still contain FreeCAD identifiers. The artifact name is built as `FreeCAD_<BUILD_TAG>-macOS<deployment-target>-<architecture>.dmg`.
4. The inherited release matrix describes Intel macOS with a 10.13 deployment target and Apple Silicon targets with 11.0 and 15.0 deployment targets. This matrix is build configuration evidence, not proof of support on all corresponding real devices or OS releases.
5. The packaging script checks `freecadcmd --safe-mode --version` and imports Pivy/Coin. These do not test the graphical application, extensions, Gatekeeper, or a user upgrade.
6. Signing/notarization is conditional on the release environment and secrets. A local ad-hoc signature is not equivalent to Developer ID signing and notarization.

**macOS risk to resolve:** validate the actual signed DMG on clean Intel and Apple Silicon systems, including Gatekeeper, GUI launch, QuickLook extensions, file associations and replacement of an existing installation.

### Linux

1. The AppImage bundle is assembled from the resolved Pixi environment and built with AppImage tooling.
2. The source desktop entry uses the visible name KonamCAD, but its desktop-file ID and icon ID remain `org.freecad.FreeCAD`; the runtime command and startup window class remain FreeCAD identifiers.
3. The AppImage launcher checks x86_64 CPU capabilities and refuses to start if the host is below x86-64-v2. This is a material hardware compatibility requirement that must be stated in release system requirements.
4. The inherited release matrix includes Linux x86_64 and aarch64. The bundle script uses the host architecture to name and build the AppImage.
5. The packaging script runs command-line version and Pivy import smoke tests. It does not establish graphical launch, desktop integration or portability across distributions.
6. The RPM spec is an upstream packaging artifact and is not evidence that KonamCAD's selected Linux channels are ready.

**Linux risk to resolve:** test GUI launch and desktop integration on representative clean distributions, with explicit x86_64-v2 and aarch64 coverage. Test file associations and ensure the retained desktop ID does not cause confusing collisions with a separately installed FreeCAD.

## 3. Required candidate package test matrix

Every test result must identify the immutable source commit, candidate artifact filename, SHA-256, runner/device details, OS version, architecture, test date, outcome and diagnostic log location. Do not mark a target passed from source inspection alone.

| Target | Required tests before calling it validated |
|---|---|
| Windows x64 | Build the NSIS installer from the candidate payload; verify installer metadata and signature; clean install; first launch; open/create/save a document; reopen; install alongside upstream FreeCAD; upgrade a previous KonamCAD candidate; uninstall KonamCAD and verify unrelated FreeCAD files/data remain; test failure/interruption recovery. |
| macOS Intel | Build and sign/notarize the DMG; verify Gatekeeper acceptance on a clean supported Intel Mac; install/copy and launch GUI; open/create/save/reopen a document; verify QuickLook/thumbnail extensions and file associations; replace prior KonamCAD version; remove app without deleting unrelated data. |
| macOS Apple Silicon | Repeat the same tests on a clean Apple Silicon Mac for each intended deployment target. Verify native architecture and that bundled dependencies/extensions load. |
| Linux x86_64 | Build AppImage; test on a clean supported distribution with x86-64-v2 CPU; launch GUI from desktop and terminal; open/create/save/reopen a document; verify MIME/file association, desktop integration and updates; test behavior on Wayland and X11 where supported. |
| Linux aarch64 | Repeat the Linux AppImage tests on real aarch64 hardware or a validated native runner. Do not infer aarch64 runtime success from x86_64 builds. |
| Flatpak / Snap | Not applicable until separate channel adapters exist. Each needs its own sandbox, permissions, desktop integration, install/update/rollback and removal tests before publication. |

### Test result rules

- A build succeeding is not an install test.
- A command-line smoke test is not a GUI launch test.
- A packaging script existing is not proof an artifact was produced.
- A workflow job marked skipped is not a pass.
- A virtualized/emulated architecture result must be identified as such and cannot silently stand in for real hardware validation.
- No public release, tag, store submission or marketplace upload is authorized by this audit.

## 4. Release readiness gates

The following gates should be satisfied in order:

1. **Candidate reproducibility:** build candidate packages from a pinned commit without creating a GitHub Release or uploading public assets.
2. **Artifact identity:** record artifact name, platform, architecture, upstream version/commit, downstream revision and SHA-256.
3. **Package inspection:** inspect actual installer/DMG/AppImage contents and verify the expected application, resources, license and third-party notices are present.
4. **Runtime validation:** complete the platform matrix above and retain logs/screenshots/test reports as evidence.
5. **Upgrade/uninstall safety:** demonstrate side-by-side behavior with upstream FreeCAD and safe KonamCAD upgrade/removal.
6. **Independent review:** review test evidence and unresolved platform limitations before any release-candidate decision.
7. **Owner approval:** public release, signing credential use, marketplace publication or paid commitments remain explicit owner-approval gates.

## 5. Explicitly out of scope

This audit does not:
- Rename executables, registry keys, desktop IDs, bundle paths, bundle IDs, package IDs, document formats or user-data folders.
- Change `version.json`, Pixi metadata, package versioning or the downstream version model.
- Change license declarations, copyright notices or third-party attribution.
- Add or publish Flatpak/Snap packages.
- Create tags, GitHub Releases, public candidate assets or marketplace submissions.
- Configure signing credentials or purchase certificates/services.

## 6. Source files reviewed

- `package/WindowsInstaller/FreeCAD-installer.nsi`
- `package/WindowsInstaller/README.md`
- `package/WindowsInstaller/include/init.nsh`
- `package/WindowsInstaller/include/legacyUpgrade.nsh`
- `package/WindowsInstaller/setup/install.nsh`
- `package/WindowsInstaller/setup/uninstall.nsh`
- `package/bundle/linux/create_bundle.sh`
- `package/bundle/linux/AppDir/AppRun`
- `src/XDGData/org.freecad.FreeCAD.desktop`
- `package/bundle/osx/create_bundle.sh`
- `package/bundle/osx/Info.plist.template`
- `package/scripts/macos_sign_and_notarize.zsh`
- `package/fedora/freecad.spec`
- `.github/workflows/sub_buildWindows.yml`
- `.github/workflows/build_release.yml`
- `docs/stage-0-release-readiness-audit.md`
- `docs/product-identity-versioning-audit.md`

---
**Audit outcome: Source paths documented; runtime and artifact evidence still outstanding.**
