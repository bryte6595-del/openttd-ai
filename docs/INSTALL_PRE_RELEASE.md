# Installing the Transport Empire pre-release

This guide is for the local pre-release ZIP, not a BaNaNaS release.

## Recommended Linux installation

With OpenTTD installed and fully closed, run:

```bash
curl -fsSL https://raw.githubusercontent.com/bryte6595-del/openttd-ai/main/install.sh | bash
```

This installs Transport Empire and automatically downloads its required AI libraries through OpenTTD. The installer uses a temporary dedicated-server session and verifies the libraries are marked Installed. It does not save changes to your game configuration.

## Manual ZIP installation

## Linux (including Linux Mint)

1. Close OpenTTD.
2. Download `Transport-Empire-pre-release-install-v2.zip`.
3. Open your file manager and extract the ZIP into your OpenTTD user data directory. The usual Linux location is:
   - `~/.local/share/openttd`
   - On older/non-XDG builds, it may be `~/.openttd`
4. Confirm that the resulting path is `<OpenTTD user data directory>/ai/Transport-Empire-300102.tar`.
5. Do not extract the inner `.tar` file. OpenTTD reads AI packages directly from TAR archives.
6. If using the manual ZIP route, start OpenTTD and open **AI Settings** → **Check Online Content**. Find and install these three libraries:
   - AILib Common 2
   - AILib List 3
   - AILib.String 2
7. Return to **AI Settings**, select an AI company slot, choose **Transport Empire**, and accept the settings.
8. Start a new game. Open the AI Debug window if you need to inspect startup messages.

If OpenTTD was already running after you copied the package, open the in-game console and run `rescan_ai`, or simply restart the game.

## Windows

1. Close OpenTTD.
2. Extract the outer ZIP into `Documents\OpenTTD`.
3. Confirm the package is at `Documents\OpenTTD\ai\Transport-Empire-300102.tar`.
4. Do not extract the inner TAR.
5. Start OpenTTD and install the same three libraries through **AI Settings** → **Check Online Content**.
6. Select Transport Empire in an AI company slot and start a new game.

## Important test limitation

This package is an early local pre-release. It has passed source-level and archive-layout checks, but it has not been run in OpenTTD 13.4. It is not published on BaNaNaS. For the intended compatibility test, use OpenTTD 13.4 rather than assuming that success on a newer game version proves compatibility.

If the AI fails to appear or start, capture the AI Debug log. Do not delete or overwrite your existing OpenTTD files to troubleshoot this pre-release.
