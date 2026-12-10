# KonamCAD Publishing Workflow Design

**Version:** 1.0  
**Status:** Proposed implementation design  
**Applies to:** Windows, macOS, Linux  
**Android:** Deferred with APKPure

## 1. Goals and non-goals

The publishing system will prepare verified, traceable release candidates and distribute an explicitly approved release to the channels in [distribution-strategy.md](distribution-strategy.md).

The system must:
- Build all supported desktop targets from one approved source tag.
- Separate build, validation, staging, and publication.
- Keep publication disabled by default and require explicit owner authorization for each public release and each marketplace.
- Produce checksums, provenance, release notes, platform metadata, and required license notices.
- Fail closed when a platform build, package validation, signing, or required metadata check fails.
- Keep marketplace-specific failures isolated so one channel does not corrupt or invalidate another.

This design does not authorize a release, marketplace submission, paid account, signing-certificate purchase, or new recurring service.

## 2. Repository findings that affect the design

The repository already contains substantial inherited FreeCAD build and packaging infrastructure, including:
- `.github/workflows/build_release.yml` and reusable platform build workflows.
- Windows NSIS installer packaging under `package/WindowsInstaller`.
- Linux and macOS bundle scripts under `package/bundle`.
- A branding validation workflow.

However, the inherited `build_release.yml` must not be reused as-is for KonamCAD publication. It is designed around upstream FreeCAD release behavior: it listens for a published GitHub release, a weekly schedule, and manual dispatch; its manual path can create a development release and upload artifacts. Its source-upload job also has repository-owner conditions that do not map cleanly to the KonamCAD fork. The release process must be refactored into safe candidate-building and separately gated publishing stages before it is used for KonamCAD.

The current `version.json` still identifies the CMake project as `FreeCAD`. This is a release-readiness issue: the project/version identity, executable and internal compatibility names, installer display names, package identifiers, and release artifact names must be audited together. Preserve technical compatibility identifiers where required; do not perform broad search-and-replace renaming. The existing branding checks and package scripts are evidence to build on, not proof that every release surface is fully branded or ready.

The latest PR CI validated the Ubuntu build and lint, but Windows and Pixi jobs were skipped. Therefore no Windows or macOS release readiness can be inferred from that PR run.

## 3. Workflow architecture

Use four logically separate workflows. They may share reusable jobs and scripts, but permissions and triggers must remain distinct.

### A. Pull-request validation

**Trigger:** Pull requests and pushes to development branches, using the existing CI strategy.

**Purpose:** Catch regressions. No release tags, release records, marketplace uploads, or publication credentials.

**Permissions:** Read-only wherever possible.

### B. Release candidate build

**Suggested file:** `.github/workflows/prepare-release-candidate.yml`

**Trigger:** Manual `workflow_dispatch` with a required existing version tag as input. The workflow must verify that the tag exists, is reachable in the repository, resolves to the expected commit, and is not being silently moved. It must not create or modify tags.

**Stages:**
1. Validate tag, version metadata, repository identity, and clean source state.
2. Build supported Windows, macOS (Intel/Apple Silicon where support is confirmed), and Linux targets.
3. Produce platform-native installers/packages using the repository's maintained packaging scripts.
4. Run package-level checks: expected files, application identity, version consistency, architecture, install metadata, and launch/smoke checks where runners permit.
5. Generate SHA-256 checksums, a manifest linking each artifact to its tag and commit, release notes, provenance/attestation where supported, and license/notice bundle.
6. Upload candidate files as short-retention GitHub Actions artifacts for inspection; do not create a GitHub Release or upload to a marketplace.

**Permissions:** `contents: read`, `actions: write` only if needed to upload workflow artifacts, and narrowly scoped attestation permissions only if provenance is implemented. No marketplace secrets. No `contents: write` permission.

**Failure rule:** Any required target failure blocks the candidate from being marked complete. An explicitly unsupported target may be marked unavailable only after the support matrix is documented; it must never be reported as passed.

### C. Canonical GitHub Release publication

**Suggested file:** `.github/workflows/publish-github-release.yml`

**Trigger:** Manual dispatch referencing a successful candidate run and its immutable tag/commit. The workflow must retrieve artifacts from that exact run and verify the manifest, checksums, source commit, and candidate status before publication.

**Approval gate:** A protected GitHub Environment such as `konamcad-release`, configured to require owner approval. The publication job must not start until that approval is granted. If environment protection is unavailable in the repository's plan/settings, use an equivalent explicit owner-only manual gate and fail closed.

**Action:** Create or update the canonical GitHub Release for the exact tag, attach verified artifacts, checksums, provenance, notices, and release notes. Never generate a new tag or silently replace an existing published artifact. Re-publication requires a new patch/build identifier and an explicit decision.

**Permissions:** Keep build jobs read-only. Grant `contents: write` only to the final GitHub publication job.

### D. Marketplace distribution

Marketplace delivery must be separate from canonical GitHub publication. Each channel receives its own approval gate, credentials, status, and retry behavior. One marketplace failure must not trigger a rebuild or mutate the canonical artifacts.

| Channel | Initial implementation | Future automation boundary |
|---|---|---|
| Softonic (Windows/macOS) | Prepare verified submission package, listing text, screenshots, metadata and manual submission checklist | Automate only if Softonic provides a supported publisher API and credentials suitable for CI; otherwise retain a documented portal-based manual submission |
| Microsoft Store (Windows) | Prepare and validate Store-compatible package and listing assets; manual Partner Center submission initially | Add a dedicated publishing adapter only after current Partner Center API, account permissions, signing, and certification flow are verified |
| Flathub (Linux) | Generate/update the Flatpak manifest and submit a reviewable pull request to the Flathub packaging repository | Do not auto-merge a Flathub submission or bypass upstream review |
| Snap Store (Linux) | Build and validate the Snap package; initially stage the package and require owner approval before upload | Add a scoped Snap Store credential and upload adapter after account setup and permission validation |
| APKPure (Android) | No workflow or artifact | Revisit only after an independently approved Android product exists |

Credentials must be isolated by channel and environment. Do not share a broad personal token across marketplace jobs. Never expose secrets to pull-request builds from untrusted branches, print credentials, or place credentials in generated artifacts.

## 4. Required release gates

A candidate may be marked ready only when all applicable gates pass:

1. **Identity gate:** version metadata, display name, publisher identity, bundle/package identifiers, installer metadata, executable names, and artifact names are internally consistent. Compatibility identifiers may remain upstream-compatible where technically required and must be documented.
2. **Source gate:** tag and commit are immutable for the run; no dirty or untracked build inputs are silently included.
3. **Build gate:** all declared supported release targets complete successfully.
4. **Package gate:** installers/packages contain the expected binaries, resources, runtime dependencies, and notices; package names and architecture are correct.
5. **Security gate:** dependency/security checks complete; no secrets or development credentials are packaged; signing status is verified rather than assumed.
6. **Integrity gate:** SHA-256 checksums and a machine-readable artifact manifest are generated and verified.
7. **License gate:** FreeCAD and third-party licenses, copyright, attribution, source-offer obligations where applicable, and notices are preserved.
8. **Approval gate:** owner explicitly approves the canonical release and separately approves each external marketplace submission.

A skipped platform build is not a passed platform build. A successful compile is not proof that the installer installs or the application launches correctly.

## 5. Release metadata and artifacts

Each candidate should include:
- Version and tag.
- Exact source commit SHA.
- Build workflow run ID and timestamp.
- Platform, architecture, package format, and artifact filename.
- SHA-256 checksum for every artifact.
- Release notes and known limitations.
- License and third-party notice bundle.
- Signing/notarization result, certificate identity and timestamp where applicable.
- Provenance/attestation reference where supported.

Use stable, predictable artifact naming such as:

`KonamCAD_<version>_<platform>_<architecture>_<format>`

Do not rename upstream executable or library identifiers solely to make filenames look branded; evaluate compatibility and upgrade behavior first.

## 6. Signing and account readiness

Signing is a prerequisite to certain distribution channels, not an assumed free capability. Before implementation of signing:
- Determine Windows signing requirements for Softonic and Microsoft Store packaging.
- Determine macOS Developer ID signing and notarization requirements for the intended distribution method.
- Confirm whether Linux packages require or benefit from additional signing beyond store/package repository mechanisms.
- Identify account ownership, credential scope, renewal, and recovery procedures.
- Present any purchase or recurring fee to the owner before commitment.

No signing key or certificate may be stored in the repository. Use protected GitHub Environments and narrowly scoped secrets only after the owner approves the account and credential model.

## 7. Implementation sequence

### Stage 0 — Release readiness audit

- Confirm KonamCAD application identity across CMake/version metadata, UI, executable compatibility, desktop entry, macOS bundle, Windows installer, Linux packages, and artifact names.
- Inventory actual outputs from each existing build workflow.
- Audit inherited workflows for fork-specific conditions, automatic tag/release creation, permissions, and side effects.
- Confirm licensing and third-party notice generation for packaged artifacts.
- Establish the declared platform support matrix and required build/test evidence.

**Exit condition:** A reviewed release-readiness matrix with no unresolved blocker that could cause a misidentified or untraceable package to be published.

### Stage 1 — Candidate-only pipeline

- Refactor reusable build steps away from automatic release creation/upload behavior.
- Implement manual, read-only release-candidate preparation.
- Upload short-retention candidate artifacts and machine-readable manifests.
- Validate checksums and package contents.
- Do not publish to GitHub Releases or external marketplaces.

**Exit condition:** Candidate artifacts can be built and independently verified for each supported target without any public side effect.

### Stage 2 — GitHub Releases

- Add the protected owner-approval environment.
- Publish only artifacts from a verified candidate run.
- Test the process with a clearly labelled pre-release after the owner explicitly authorizes that release.

**Exit condition:** Canonical release is traceable, complete, and recoverable without rebuilding different bytes.

### Stage 3 — Marketplace adapters

Implement one channel at a time, starting with Linux package submissions and Windows package preparation. Add credentials only after each channel's current supported API and account model are confirmed. Softonic and Microsoft Store may initially require manual portal submission; the workflow should generate a complete submission kit rather than pretend to automate unsupported interfaces.

**Exit condition:** Each channel has independent validation, owner approval, audit logs, retry handling, and a documented manual fallback.

## 8. Error handling and recovery

- **Build failure:** stop candidate completion; retain diagnostic reports and logs; do not publish partial release sets as complete.
- **One platform unavailable:** mark the platform unavailable with evidence; do not silently omit it from release notes or claim full support.
- **Checksum/provenance mismatch:** hard fail and discard the candidate.
- **Signing failure or expired certificate:** stop the affected channel; do not downgrade to unsigned delivery where signing is required.
- **Marketplace rejection/outage:** keep the canonical GitHub Release unchanged; record the channel status and allow a controlled retry using the same verified artifact.
- **Duplicate or existing release/tag:** fail closed; never overwrite or move a published tag.
- **Credential failure:** stop only the affected publishing job, redact logs, and require credential rotation/review if exposure is suspected.
- **Partial marketplace success:** record per-channel outcomes; do not report the whole distribution as complete until all intended channels have reached their declared status.

All logs and diagnostic reports must avoid secrets. Failures should produce a concise Markdown summary identifying the target, stage, cause, relevant run links, and safe recovery action.

## 9. Decisions intentionally not assumed

The following are not yet fixed and must be resolved during Stage 0 or before their relevant adapter is implemented:
- Exact minimum supported OS versions and CPU architectures for each platform.
- Which Linux formats will be offered directly on GitHub in addition to Flatpak and Snap.
- Windows package format and Microsoft Store packaging details.
- Whether macOS Intel remains a supported release target.
- Signing certificate/provider and any associated cost.
- Marketplace API access, account verification, and credentials.
- Release versioning policy for the downstream KonamCAD product.

These are technical readiness questions, not reasons to expand the approved distribution channels.

## 10. Safety invariant

**No workflow may publish a public release or marketplace package solely because CI passed.** Build and validation are automated; publication remains a separately approved, auditable action by the owner.
