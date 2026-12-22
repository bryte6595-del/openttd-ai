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
4. Force the road connector to use standard roads, never tram tracks, including after a saved state.
5. Restrict road cargo selection to passenger-class cargo, making road services bus-only while retaining the existing freight setting for aircraft and ships.
6. Remove tram from the road-type candidate list.
7. Preserve the upstream copyright line and add a separate 2026 Transport Empire contributors notice.

## Checks actually run

- Patch dry-run against a clean extraction of the recovered archive: passed.
- Six targeted static scope checks: passed.
- Delimiter scan across all 51 Squirrel files: passed.
- Searched the source for the API 14 additions listed in the OpenTTD API changelog; none of the listed API 14-only symbols were found.
- Official API changelog confirms API 13 is the major API version for OpenTTD 13.x; API 14 adds separate newer functions and changes AI setting defaults. The source still uses the API 13 setting fields.

These are source-level checks only. They do not prove Squirrel compilation or gameplay behavior.

## Work-in-progress source snapshot

A source snapshot named `Transport-Empire-source-wip.zip` was generated from the recovered source plus the scope patch. It is not an installable AI package. The repository currently stores the patch and project records, not the complete source tree.

## Not yet completed

- A Squirrel compiler and OpenTTD 13.4 executable are not available in the current build environment.
- A complete installable AI package has not been produced.
- The three AILib dependencies still need to be sourced, version-checked, and bundled or documented.
- Bus, aircraft, and ship routes have not been runtime-tested.
- Economic behavior, vehicle replacement, save/load behavior, and long-game stability remain to be tested.

## Next implementation sequence

1. Resolve and bundle/document the three AILib dependencies.
2. Audit API 13 compatibility and runtime assumptions across all 51 source files.
3. Build a clean installable AI package.
4. Run OpenTTD 13.4 and verify startup, then test bus, aircraft, and ship routes on maps suited to each mode.
5. Fix observed failures, repeat tests, and publish only after a clean run.

## Licensing

Retain the upstream Trans AI GPL-2.0 license and original copyright notices in all derived source and packages.
