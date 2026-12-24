# Development status and recovery checkpoint

Last updated: 2026-12-24 (UTC).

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

All three dependency packages were located in the OpenTTD online content catalogue. They are not bundled inside the AI archive. The Linux installer selects them through OpenTTD's content manager, which recursively handles missing dependencies.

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
- Ran the exact one-command installer on Ubuntu 24.04 with OpenTTD 13.4 (13.4-1build3): package checksum passed, the AI archive was extracted into the scanned AI directory, and all three BaNaNaS libraries were downloaded and verified as Installed.
- Ran a headless OpenTTD 13.4 startup smoke test: Transport Empire appeared in the AI list, started successfully, and created an AI company.

This verifies installation and initial startup only. It does not prove that the AI builds profitable passenger routes or remains stable over a long game.

## Current pre-release package

Current GitHub pre-release:
- [build-d925bf6015c9](https://github.com/bryte6595-del/openttd-ai/releases/tag/build-d925bf6015c9)
- Package: `Transport-Empire-300102.tar` (348,160 bytes), with SHA-256 checksum asset.

The package is distributed through GitHub pre-releases, not BaNaNaS. The earlier local `Transport-Empire-pre-release-install-v2.zip` remains a manual fallback.

## Runtime validation status

OpenTTD's script environment uses Squirrel 2.2.5 and interprets AI scripts directly; a separately compiled AI binary is not a release requirement. A newer Squirrel 3.x compiler would not be a reliable substitute for the target runtime.

The GitHub integration runner has tested the exact installer and launched Transport Empire under OpenTTD 13.4. Its AI company starts successfully and the required libraries load sufficiently for startup. This does not replace a full install on the user's Linux Mint system.

Not yet tested:
- Bus route construction and passenger service.
- Route profitability, fleet management, and loan decisions.
- Aircraft and ship routes on suitable maps.
- Company finances, vehicle replacement, save/load behavior, and long-game stability.

BaNaNaS publication remains blocked pending resolution of the original Trans AI author's permission/authorization requirements for this derivative.

## Next implementation sequence

1. Test passenger bus route construction, vehicle purchase, and passenger service.
2. Test route profitability, fleet management, loan decisions, and recovery from poor routes.
3. Test aircraft and ship routes on maps suited to each mode.
4. Test save/load, vehicle replacement, and long-game stability.
5. Resolve derivative publication authorization before considering a BaNaNaS submission.

## Licensing

Retain the upstream Trans AI GPL-2.0 license and original copyright notices in all derived source and packages. Do not represent the derivative as authorized for BaNaNaS publication until the required permission is established.

## GitHub distribution and automated packaging

Added:
- `.github/workflows/build-release.yml`: downloads the pinned upstream source commit, applies the committed scope patch, performs package-level checks, creates the AI TAR, calculates SHA-256, and publishes a GitHub pre-release asset.
- `install.sh`: Linux installer that finds the latest published GitHub build, validates the archive contains `info.nut` and `main.nut` at its root, and installs it into the detected OpenTTD user data directory.
- `scripts/install-ai-libraries.py`: launches a temporary OpenTTD dedicated-server session, updates the AI-library catalogue, selects the three required libraries, lets OpenTTD auto-select dependencies, downloads the content, and verifies that each library is marked Installed. The session exits without saving game configuration.

The one-command Linux installer is available:

```bash
curl -fsSL https://raw.githubusercontent.com/bryte6595-del/openttd-ai/main/install.sh | bash
```
OpenTTD must already be installed and closed. The real BaNaNaS dependency-download flow has passed on a clean Ubuntu OpenTTD runtime. A full install and gameplay test on the user's Linux Mint system and the exact OpenTTD 13.4 target remain outstanding.
