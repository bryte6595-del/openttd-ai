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
  - AILib String 2

## Implemented locally: first scope patch

The first Transport Empire scope patch is recorded at `patches/0001-transport-empire-scope.patch`.

Changes:
1. Set the AI API compatibility declaration to 13 for the OpenTTD 13.x target.
2. Rename the AI to Transport Empire and increment its version.
3. Default rail construction to disabled and stop scheduling the rail connector.
4. Force the road connector to use standard roads, never tram tracks.
5. Restrict road cargo selection to passenger-class cargo, making road services bus-only while retaining the existing freight setting for aircraft and ships.
6. Remove tram from the road-type candidate list.
7. Preserve the upstream copyright line and add a separate 2026 Transport Empire contributors notice.

## Checks actually run

- The source patch was applied in a dry-run against a clean extraction of the recovered archive: passed.
- Six targeted static scope checks: passed.
- These checks confirm the intended source-level restrictions and API declaration only. They do not prove Squirrel compilation or gameplay behavior.

OpenTTD 13.4 runtime testing has not yet been performed. A Squirrel compiler and OpenTTD 13.4 executable are not available in the current build environment.

## Not yet completed

- The full modified source tree has not yet been committed to GitHub; the repository currently holds the project documentation and the first patch.
- A complete build/package has not been produced.
- The AILib dependencies still need to be sourced, version-checked, and included or documented for installation.
- Bus, aircraft, and ship routes have not been runtime-tested.
- Economic behavior, vehicle replacement, save/load behavior, and long-game stability remain to be tested.

## Next implementation sequence

1. Apply the patch to the recovered source and audit every call site affected by the API 13 target.
2. Resolve and bundle/document the three AILib dependencies.
3. Build a clean installable AI package.
4. Run OpenTTD 13.4 and verify startup, then test bus, aircraft, and ship routes on maps suited to each mode.
5. Fix observed failures, repeat tests, and publish only after a clean run.

## Licensing

Retain the upstream Trans AI GPL-2.0 license and original copyright notices in all derived source and packages.
