# Development status and recovery checkpoint

Last updated: 2026-12-22 (UTC).

## Project identity

- Project: Transport Empire
- Target: OpenTTD 13.4
- Starting point: Trans AI
- Repository: https://github.com/bryte6595-del/openttd-ai
- Recovered source archive: `AI-Trans-260626.zip`

## Recovered source

The original archive was found in the user's Library and materialized for inspection.

- Archive size: 97,376 bytes.
- Archive entries: 60 total, including 51 Squirrel source files.
- Upstream license file is present and contains GNU GPL version 2.
- Metadata originally declared AI API 14.
- External runtime dependencies declared by the source:
  - AILib Common 2
  - AILib List 3
  - AILib.String 2

All three dependency packages were located in the OpenTTD online content catalogue. They are dependencies, not included inside the AI archive; OpenTTD should resolve them when installing through its content downloader.

## Implemented scope patch

The first Transport Empire scope patch is recorded at `patches/0001-transport-empire-scope.patch`.

Changes:
1. Set the AI API compatibility declaration to 13 for the OpenTTD 13.x target.
2. Rename the AI to Transport Empire and increment its version.
3. Default rail construction to disabled and stop scheduling the rail connector.
4. Force the road connector to use standard roads, never tram tracks, including after a saved state.
5. Restrict road cargo selection to passenger-class cargo, making road services bus-only while retaining the existing freight setting for aircraft and ships.
6. Remove tram from the road-type candidate list.
7. Preserve the upstream copyright line and add a separate 2026 Transport Empire contributors notice.

## Checks actually run

- Patch dry-run against a clean extraction of the recovered archive: passed.
- Six targeted static scope checks: passed.
- Delimiter scan across all 51 Squirrel files: passed.
- Searched the source for the API 14 additions listed in the OpenTTD API changelog; none of the listed API 14-only symbols were found.
- Inspected the generated installer TAR: `info.nut` and `main.nut` are at the archive root, all 52 AI files are present, and the earlier extra-directory-level packaging defect is fixed.
- Confirmed the installer ZIP contains `INSTALL.txt` and `ai/Transport-Empire-300102.tar`.
- Simulated the dedicated-server console workflow in CI: catalogue update, library selection, dependency download, and installed-state verification passed.
- Ran a real integration test on a clean Ubuntu runner with OpenTTD installed. OpenTTD fetched AILibCommon 2, AILibList 3, and AILib.String 2 from BaNaNaS and reported all three as Installed.

These are source/package-structure checks only. They do not prove gameplay behavior.

## Current pre-release package

Generated locally:
- `Transport-Empire-pre-release-install-v2.zip`

This is a structurally corrected local pre-release package. It is not published on BaNaNaS and is not runtime-validated. The package instructions identify the required libraries and disclose the test status.

## Runtime validation status

OpenTTD's script environment uses Squirrel 2.2.5 and interprets AI scripts directly; a separately compiled AI binary is not a release requirement. A newer Squirrel 3.x compiler would not be a reliable substitute for the target runtime.

The GitHub integration runner has tested the dependency installer against the Ubuntu-packaged OpenTTD runtime. This verifies the automated BaNaNaS download path, but it is not a gameplay test and does not replace a test on the target OpenTTD 13.4 version or on the user's Linux Mint installation.

Not yet tested:
- Transport Empire startup in OpenTTD 13.4.
- AI library imports from inside a running Transport Empire instance.
- Bus routes and passenger service.
- Aircraft and ship routes on suitable maps.
- Company finances, vehicle replacement, save/load behavior, and long-game stability.

BaNaNaS publication remains blocked pending resolution of the original Trans AI author's permission/authorization requirements for this derivative.

## Next implementation sequence

1. Obtain an OpenTTD 13.4 runtime suitable for automated/headless testing.
2. Launch the AI and resolve startup or API errors.
3. Test bus routes, then aircraft and ship routes on maps suited to each mode.
4. Test save/load, company finances, vehicle replacement, and long-game stability.
5. Resolve derivative publication authorization, then prepare and submit the BaNaNaS package.

## Licensing

Retain the upstream Trans AI GPL-2.0 license and original copyright notices in all derived source and packages. Do not represent the derivative as authorized for BaNaNaS publication until the required permission is established.

## GitHub distribution and automated packaging

Added:
- `.github/workflows/build-release.yml`: downloads the pinned upstream source commit, applies the committed scope patch, performs package-level checks, creates the AI TAR, calculates SHA-256, and publishes a GitHub pre-release asset.
- `install.sh`: Linux installer that finds the latest published GitHub build, validates the archive contains `info.nut` and `main.nut` at its root, and installs it into the detected OpenTTD user data directory.
- `scripts/install-ai-libraries.py`: launches a temporary OpenTTD dedicated-server session, updates the AI-library catalogue, selects the three required libraries, lets OpenTTD auto-select dependencies, downloads the content, and verifies that each library is marked Installed. The session exits without saving game configuration.

The installer command is:

```bash
curl -fsSL https://raw.githubusercontent.com/bryte6595-del/openttd-ai/main/install.sh | bash
```

The one-command Linux installer is available:
```bash
curl -fsSL https://raw.githubusercontent.com/bryte6595-del/openttd-ai/main/install.sh | bash
```
OpenTTD must already be installed and closed. The real BaNaNaS dependency-download flow has passed on a clean Ubuntu OpenTTD runtime. A full install and gameplay test on the user's Linux Mint system and the exact OpenTTD 13.4 target remain outstanding.
