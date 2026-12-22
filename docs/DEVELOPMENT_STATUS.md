# Development status and recovery checkpoint

Last reconstructed from the project conversation: 2026-12-21 (UTC).

## Project identity

- Project name: Transport Empire / OpenTTD AI
- Target game version: OpenTTD 13.4
- Starting point: Trans AI
- Repository: https://github.com/bryte6595-del/openttd-ai
- Original uploaded archive mentioned in the conversation: `AI-Trans-260626.zip`

## What has actually been done

The previous work session reported the following:

1. The uploaded Trans AI archive was inspected.
2. The archive was reported to contain 51 Squirrel source files.
3. The upstream source baseline was pinned to commit:
   `fe134dd50a9e1a0500d0db995fafb00f6352fdff`
4. The upstream project was identified as GPL-2.0.
5. Its metadata was reported as declaring AI API 14 and dependencies:
   - AILib Common 2
   - AILib List 3
   - AILib String 2
6. Static/source review identified compatibility and scope work needed for an OpenTTD 13.4 target.
7. The previous session reported shell/static checks and earlier v2/v7 package artifacts. Those artifacts and their exact contents have not been independently recovered or verified in this repository.

These are records of prior analysis, not claims that the AI has been implemented or tested.

## Planned target behavior

The intended Transport Empire scope is:

- Bus passenger transport.
- Aircraft passenger transport.
- Ship transport.
- Exclude rail, tram, and truck/freight operation from the target AI.

The implementation review must also address API 14 to OpenTTD 13.4 compatibility, dependency availability/API compatibility, startup behavior, vehicle selection, route construction, and failure handling. The precise code changes must be derived from the actual source, not guessed from this checklist.

## Explicitly not completed / not verified

As of this checkpoint:

- The 51-file source archive is not stored in this repository.
- No modified Trans AI source tree has been committed here.
- The planned bus/aircraft/ship-only behavior has not been demonstrated in code.
- No final installable AI package has been produced from the modified source in this work session.
- No successful OpenTTD 13.4 runtime/gameplay test has been recorded.
- Earlier v2/v7 packages are mentioned in the conversation, but their contents, provenance, and runtime behavior are not verified here.

## Next work sequence

1. Recover and add the exact original `AI-Trans-260626.zip` (or its extracted source) to the working environment. Do not fabricate missing source files.
2. Inspect all source files and preserve upstream copyright/license notices.
3. Implement the API 13.4 compatibility changes and the intended bus/aircraft/ship scope.
4. Run syntax/static checks and package validation; record exact commands and results.
5. Build the installable AI package.
6. Test loading and actual gameplay in OpenTTD 13.4, recording logs and observed behavior.
7. Commit each verified implementation milestone and attach release artifacts only after successful validation.

## Source and licensing notes

The upstream baseline recorded in the previous session is Trans AI commit
`fe134dd50a9e1a0500d0db995fafb00f6352fdff`. The previous session identified the upstream license as GPL-2.0. Confirm the upstream repository's license file and retain all required notices when the source is recovered and modified. This checkpoint document does not replace the upstream license text.

## Evidence standard

Use these labels in future progress updates:

- **Inspected**: source or metadata was read.
- **Implemented**: code changes exist in a committed source tree.
- **Static-checked**: named checks ran and their outputs are recorded.
- **Packaged**: an installable package was generated from the stated commit.
- **Runtime-tested**: the AI was loaded and observed in the stated OpenTTD version.

Never describe a planned, simulated, or static check as a successful gameplay test.
