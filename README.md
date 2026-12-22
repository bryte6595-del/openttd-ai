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

## Pre-release package

The local package is named `Transport-Empire-pre-release-install-v2.zip`. It contains the AI TAR archive and installation notes. It is not a BaNaNaS release and has not passed runtime testing.

Required libraries:
- AILib Common 2
- AILib List 3
- AILib.String 2

## Next validation gate

The next gate is a real OpenTTD 13.4 runtime smoke test: confirm the AI loads, resolves its libraries, starts a company, and attempts a bus route. Aircraft and ship behavior, finances, save/load, vehicle replacement, and long-game stability follow after startup is clean.

## License

The recovered upstream Trans AI source includes GNU GPL version 2 and original copyright notices. Retain those notices and the GPL-2.0 license in derived distributions. BaNaNaS publication is on hold until derivative authorisation requirements are resolved.
