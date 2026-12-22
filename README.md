# OpenTTD AI — Transport Empire

A derived AI project based on Trans AI, targeting OpenTTD 13.4.

## Current status

A first scope patch and a structurally corrected local pre-release installer have been produced. Static source checks and package-layout checks have passed. **The AI has not yet been launched or tested in OpenTTD 13.4**, so gameplay functionality is not yet verified.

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

Once the first automated GitHub release has completed, install with one command:

```bash
curl -fsSL https://raw.githubusercontent.com/bryte6595-del/openttd-ai/main/install.sh | bash
```

The installer downloads the latest packaged build and places it in the OpenTTD AI directory. The three required libraries still need a one-time install through **OpenTTD → AI Settings → Check Online Content** if they are not already present. The installer checks the downloaded TAR before installing it.

The package is currently distributed as a GitHub pre-release, not through BaNaNaS. The first Actions build must finish successfully before the command can download a release asset.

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
