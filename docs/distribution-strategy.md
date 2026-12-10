# KonamCAD Distribution Strategy

**Version:** 1.0  
**Status:** Adopted  
**Scope:** Desktop distribution for Windows, macOS, and Linux. Android distribution is deferred.

## 1. Purpose

This document defines the approved distribution channels and release-governance rules for KonamCAD. It is the decision baseline for a future publishing workflow. It does not itself authorize a public release, marketplace submission, paid account, signing-certificate purchase, or publication automation.

KonamCAD is a downstream distribution of FreeCAD. Distribution must preserve applicable upstream attribution, licensing, notices, and third-party obligations. KonamCAD must not imply that it owns or is the original FreeCAD project.

## 2. Approved channels

| Channel | Platforms | Decision | Purpose |
|---|---|---|---|
| GitHub Releases | Windows, macOS, Linux | Approved | Canonical source for versioned KonamCAD release artifacts |
| Softonic | Windows, macOS | Approved | Additional software discovery and distribution |
| Microsoft Store | Windows | Approved | Windows marketplace distribution |
| Flathub | Linux | Approved | Flatpak distribution |
| Snap Store | Linux | Approved | Snap distribution |
| APKPure | Android | Deferred | Reconsider only after a genuine Android edition exists |

No Android package, compatibility wrapper, or repackaged desktop application is to be created solely to obtain an APKPure listing. APKPure is not a desktop distribution channel. Softonic's Android requirements are not treated as an alternative Android marketplace route.

SourceForge and other unlisted marketplaces are outside the approved scope and require a separate decision.

## 3. Source-of-truth and artifact lineage

GitHub Releases is the canonical release record. Every marketplace package must be traceable to the same approved KonamCAD version tag and source commit.

The intended release lineage is:

1. Approved source commit and version tag.
2. Reproducible or traceable platform build jobs.
3. Automated tests, security checks, and package validation.
4. Platform-specific packages and metadata.
5. Checksums, provenance, notices, and release notes.
6. Owner-authorized publication to GitHub Releases and separately approved marketplaces.

A marketplace-specific packaging format may differ, but it must not silently introduce unrelated source changes or a different application version. Marketplace submission failure must not invalidate a valid GitHub release.

## 4. Platform and channel matrix

### Windows

- GitHub Releases: versioned Windows installer/package.
- Softonic: submit supported Windows installer formats and meet its current publisher and signing requirements.
- Microsoft Store: prepare a Store-compatible package, with MSIX as the preferred packaging direction, and meet current Partner Center certification and identity requirements.

### macOS

- GitHub Releases: versioned macOS distribution package.
- Softonic: submit a supported macOS package and meet current signing and notarization expectations.
- macOS packaging, signing, notarization, and hardware/runtime compatibility must be validated before submission.

### Linux

- GitHub Releases: provide the selected native or portable release artifacts.
- Flathub: maintain a Flatpak manifest, metadata, permissions, dependencies, and review requirements.
- Snap Store: maintain a Snap package, metadata, and appropriately restricted permissions/confinement.

Flatpak and Snap are separate maintained packaging targets, built from the same approved release source.

### Android (deferred)

APKPure remains a future option only. Reconsider it after a separately approved Android product scope, technical feasibility assessment, signing model, and support plan exist.

## 5. Release integrity and security requirements

Every release must:

- Use a unique, consistent version across all channels.
- Pass required CI, platform build, test, and package-validation checks.
- Publish SHA-256 checksums for downloadable artifacts.
- Record the source commit, version tag, build workflow, and artifact provenance.
- Use code signing where required and practical; never claim a package is signed or notarized unless verified.
- Include accurate release notes, supported-platform information, publisher identity, and required notices.
- Preserve FreeCAD and third-party copyright, license, attribution, and notice files.
- Avoid bundling secrets, development credentials, or unnecessary permissions.
- Provide a clear route for reporting KonamCAD-specific issues.

Signing certificates, paid developer accounts, marketplace fees, or other paid requirements must be identified and submitted for owner approval before purchase or commitment.

## 6. Publication governance

Automation may prepare, test, scan, package, and stage release artifacts. Public publication, marketplace submission, release promotion, or other externally visible distribution actions remain blocked until the owner explicitly approves that release.

The workflow must not:
- Publish automatically merely because CI passed.
- Create paid commitments or purchase signing certificates.
- Change licensing, attribution, privacy, or security posture without owner approval.
- Treat upstream FreeCAD binaries as KonamCAD releases.
- Submit an unverified or untraceable package to a marketplace.

Routine agent-capable implementation, independent review, CI remediation, and preparation of release candidates may proceed under the repository's agent governance, within these boundaries.

## 7. Recommended rollout

1. Establish GitHub Releases as the canonical release process and validate Windows, macOS, and Linux artifacts.
2. Prepare Windows packaging and marketplace readiness for Microsoft Store and Softonic.
3. Prepare and validate Flatpak and Snap packages for Linux.
4. Complete macOS signing/notarization and Softonic readiness.
5. Reassess APKPure only if an Android edition is approved.

The order is a readiness sequence, not a commitment to a release date or a guarantee of marketplace acceptance.

## 8. Workflow design boundary

The future publishing workflow should be designed around this strategy, with separate build/package jobs and explicit publication gates for each channel. Credentials must be stored as narrowly scoped repository or environment secrets, never in source files or logs. Marketplace-specific submission APIs and credentials must be verified before implementation; unsupported or unavailable APIs require a documented manual submission path rather than simulated automation.

This strategy authorizes planning and implementation of the release-preparation workflow. It does not authorize a public release or marketplace submission.
