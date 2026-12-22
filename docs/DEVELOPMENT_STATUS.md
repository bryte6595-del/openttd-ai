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

These are source/package-structure checks only. They do not prove Squirrel compilation or gameplay behavior.

## Current pre-release package

Generated locally:
- `Transport-Empire-pre-release-install-v2.zip`

This is a structurally corrected local pre-release package. It is not published on BaNaNaS and is not runtime-validated. The package instructions identify the required libraries and disclose the test status.

## Not yet completed

- A Squirrel compiler and OpenTTD 13.4 executable are not available in the current build environment. The available `sq` executable is an unrelated SPARQL command, not a Squirrel compiler.
- The AI has not been compiled or launched in OpenTTD 13.4.
- Bus, aircraft, and ship routes have not been runtime-tested.
- Economic behavior, vehicle replacement, save/load behavior, and long-game stability remain to be tested.
- BaNaNaS publication remains blocked pending resolution of the original Trans AI author's permission/authorization requirements for this derivative.

## Next implementation sequence

1. Obtain a real Squirrel compiler and an OpenTTD 13.4 test runtime.
2. Compile and fix all source errors.
3. Test AI startup, then bus, aircraft, and ship routes on maps suited to each mode.
4. Fix observed failures and test save/load, company finances, vehicle replacement, and long-game stability.
5. Resolve derivative publication authorization, then prepare and submit the BaNaNaS package.

## Licensing

Retain the upstream Trans AI GPL-2.0 license and original copyright notices in all derived source and packages. Do not represent the derivative as authorized for BaNaNaS publication until the required permission is established.
