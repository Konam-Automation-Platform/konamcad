# KonamCAD

<a href="https://github.com/Konam-Automation-Platform/konamcad"><img src="/src/Gui/Icons/konamcad-symbol.svg" height="100" width="100" alt="KonamCAD symbol"></a>

### Open-source parametric 3D design

KonamCAD is an independently branded, cross-platform parametric 3D modeler built as a downstream distribution of [FreeCAD](https://www.freecad.org). It is intended for designing real-world objects, from mechanical parts and products to architectural and engineering models.

The project retains FreeCAD's established modeling technology and file-format compatibility while developing a distinct KonamCAD product identity.

**Project status:** The source repository and initial branding foundation are in place. KonamCAD-specific release packages are not yet published. Until official KonamCAD builds are available, do not treat upstream FreeCAD downloads as KonamCAD releases.

## Project links

- **Source:** [KonamCAD on GitHub](https://github.com/Konam-Automation-Platform/konamcad)
- **Brand identity:** [BRANDING.md](BRANDING.md)
- **Upstream project:** [FreeCAD](https://github.com/FreeCAD/FreeCAD)
- **Upstream documentation:** [FreeCAD documentation](https://wiki.freecad.org)
- **Upstream developer handbook:** [Building FreeCAD](https://www.freecad.org/dev/setup/build/)
- **Upstream community:** [FreeCAD forum](https://forum.freecad.org/)

## What it can do

As a downstream distribution of FreeCAD, KonamCAD inherits the upstream application's core capabilities:

- **Parametric modeling:** build models whose dimensions and features can be changed through their design history.
- **2D and 3D workflows:** create constrained sketches, develop 3D geometry, and produce technical drawings.
- **Engineering and design:** support product design, mechanical engineering, architecture, education, and maker workflows.
- **Extensibility:** use the Python API and workbench ecosystem inherited from FreeCAD.
- **Cross-platform foundation:** the upstream application supports Linux, Windows, and macOS; KonamCAD packaging and release readiness are being developed.

## Technology

KonamCAD builds on the FreeCAD technology stack, including:

- **Open CASCADE Technology (OCCT)** for geometric modeling.
- **Coin3D** for 3D scene representation.
- **Qt** for the graphical user interface.
- **Python** for scripting and application extensibility.

These components and their licenses remain subject to their respective upstream and third-party terms.

## Getting the source

Clone the repository:

~~~sh
git clone https://github.com/Konam-Automation-Platform/konamcad.git
cd konamcad
~~~

The build system is inherited from FreeCAD. Consult the [upstream build handbook](https://www.freecad.org/dev/setup/build/) for platform dependencies and build instructions. Build configuration, packaging, and runtime branding are still being validated for KonamCAD; a successful upstream FreeCAD build guide does not by itself establish that an official KonamCAD installer is available.

## Distribution channels

The approved distribution strategy covers:

- **GitHub Releases** as the canonical source for Windows, macOS, and Linux release artifacts.
- **Softonic** for Windows and macOS.
- **Microsoft Store** for Windows.
- **Flathub** and **Snap Store** for Linux.
- **APKPure** is reserved for a possible future Android edition; no Android release is currently in scope.

All marketplace packages must trace back to an approved KonamCAD release tag and pass release validation. Public releases and marketplace submissions require explicit owner approval; CI success alone does not authorize publication.

See [Distribution Strategy](docs/distribution-strategy.md) for the channel matrix, integrity requirements, governance, and rollout sequence.

## Downloads

There are currently no official KonamCAD release binaries published. When release packages are ready, they will be published on the [KonamCAD GitHub Releases page](https://github.com/Konam-Automation-Platform/konamcad/releases).

Do not use the upstream FreeCAD release badge or upstream download links as if they were KonamCAD builds.

## Reporting issues

Please use the [KonamCAD issue tracker](https://github.com/Konam-Automation-Platform/konamcad/issues) for bugs and feature requests relating to this distribution. Include:

- KonamCAD version or commit, operating system, and relevant build details.
- The steps needed to reproduce the issue.
- The expected result and the actual result.
- A minimal example file or screenshot when it helps explain the problem.

For issues that reproduce in upstream FreeCAD without KonamCAD-specific changes, consult the [FreeCAD issue tracker](https://github.com/FreeCAD/FreeCAD/issues) and follow its contribution process.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), and the [contributor guidelines](contrib/guidelines/README.md) before making changes. KonamCAD uses an agent-enabled contribution workflow with owner-delegated scope and automated validation. Upstream FreeCAD attribution, copyright notices, licenses, and third-party acknowledgements must remain intact.

## Relationship with FreeCAD

KonamCAD is a downstream distribution, not the original FreeCAD project. It is not endorsed by or affiliated with the FreeCAD maintainers unless separately stated by those maintainers. The project preserves applicable upstream copyright notices, license files, contributor credits, technical identifiers, APIs, and file-format compatibility. See [BRANDING.md](BRANDING.md) for the identity and attribution rules.
