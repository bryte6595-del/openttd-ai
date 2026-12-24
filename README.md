# OpenTTD AI — Transport Empire

A derived AI project based on Trans AI, targeting OpenTTD 13.4.

## Current status

The one-command Linux installer has passed an end-to-end test on Ubuntu 24.04 with OpenTTD 13.4. The test verified the package checksum, extracted the AI into OpenTTD's scanned AI directory, downloaded all three real BaNaNaS libraries, and confirmed that Transport Empire started an AI company. Actual route operation and long-game behavior remain untested.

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

The installer verifies and extracts the AI into `ai/Transport-Empire`, then launches a temporary OpenTTD dedicated-server session to fetch AILib Common 2, AILib List 3, AILib.String 2, and any missing transitive libraries from the official online content service. It verifies that OpenTTD marks all three libraries as Installed before finishing. OpenTTD must already be installed and closed while the installer runs. Native Linux and Flatpak installations are supported.

The AI package is currently distributed as a GitHub pre-release, not through BaNaNaS. The installer downloads the latest published pre-release automatically.

## Pre-release package

The current GitHub pre-release is [build-d925bf6015c9](https://github.com/bryte6595-del/openttd-ai/releases/tag/build-d925bf6015c9). It has passed the installation and AI-startup smoke test. Bus routes, aircraft, ships, finances, and long-game stability still need testing. The earlier local ZIP remains a manual fallback.

Required libraries:
- AILib Common 2
- AILib List 3
- AILib.String 2

## Next validation gate

The next gate is a real passenger-bus route test in OpenTTD 13.4. Aircraft and ship behavior, finances, save/load, vehicle replacement, and long-game stability follow after bus service is confirmed.

## License

The recovered upstream Trans AI source includes GNU GPL version 2 and original copyright notices. Retain those notices and the GPL-2.0 license in derived distributions. BaNaNaS publication is on hold until derivative authorisation requirements are resolved.
