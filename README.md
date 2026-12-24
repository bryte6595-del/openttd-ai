# OpenTTD AI — Transport Empire

A derived AI project based on Trans AI, targeting OpenTTD 13.4.

## Current status

A first scope patch and automated Linux installer are in place. Static source checks, package-layout checks, and a simulated dependency-installer test pass. The dependency installer has **not yet been validated against a live OpenTTD installation**. Transport Empire itself has also not yet been launched in OpenTTD 13.4, so gameplay functionality is not yet verified.

- [Development status](docs/DEVELOPMENT_STATUS.md)
- [Pre-release installation guide](docs/INSTALL_PRE_RELEASE.md)
- [Scope patch](patches/0001-transport-empire-scope.patch)

## Intended scope

Transport Empire is intended to focus on:
- Passenger bus networks.
- Aircraft routes.
- Ship routes where the map and economics make them useful.

Rail, tram, and road freight/truck operation are excluded from the target design.

## Install on Linux

Install with one command:

```bash
curl -fsSL https://raw.githubusercontent.com/bryte6595-del/openttd-ai/main/install.sh | bash
```

The installer checks and installs the packaged AI, then launches a temporary OpenTTD dedicated-server session to fetch AILib Common 2, AILib List 3, AILib.String 2, and any missing transitive libraries from the official online content service. It verifies that OpenTTD marks all three libraries as Installed before finishing. OpenTTD must already be installed and closed while the installer runs. Native Linux and Flatpak installations are supported.

The AI package is currently distributed as a GitHub pre-release, not through BaNaNaS. The installer downloads the latest published pre-release automatically.

## Pre-release package

The earlier local package `Transport-Empire-pre-release-install-v2.zip` remains available as a manual fallback. Neither package has passed runtime testing.

Required libraries:
- AILib Common 2
- AILib List 3
- AILib.String 2

## Next validation gate

The next gate is a real OpenTTD 13.4 runtime smoke test: confirm the AI loads, resolves its libraries, starts a company, and attempts a bus route. Aircraft and ship behavior, finances, save/load, vehicle replacement, and long-game stability follow after startup is clean.

## License

The recovered upstream Trans AI source includes GNU GPL version 2 and original copyright notices. Retain those notices and the GPL-2.0 license in derived distributions. BaNaNaS publication is on hold until derivative authorisation requirements are resolved.
