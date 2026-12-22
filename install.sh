#!/usr/bin/env bash
set -Eeuo pipefail

REPO="bryte6595-del/openttd-ai"
ASSET="Transport-Empire-300102.tar"

for command in curl python3 tar install; do
  if ! command -v "$command" >/dev/null 2>&1; then
    printf 'Missing required command: %s\n' "$command" >&2
    exit 1
  fi
done

if [[ -n "${OPENTTD_DATA_DIR:-}" ]]; then
  DATA_DIR="$OPENTTD_DATA_DIR"
elif [[ -d "$HOME/.var/app/org.openttd.OpenTTD/data/openttd" ]]; then
  DATA_DIR="$HOME/.var/app/org.openttd.OpenTTD/data/openttd"
elif [[ -d "${XDG_DATA_HOME:-$HOME/.local/share}/openttd" ]]; then
  DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/openttd"
elif [[ -d "$HOME/.openttd" ]]; then
  DATA_DIR="$HOME/.openttd"
else
  DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/openttd"
fi

printf 'Finding the latest Transport Empire build on GitHub...\n'
release_json="$(curl --fail --silent --show-error --location \
  -H 'Accept: application/vnd.github+json' \
  "https://api.github.com/repos/$REPO/releases?per_page=20")"

asset_url="$(python3 -c '
import json, sys
releases = json.load(sys.stdin)
for release in releases:
    for asset in release.get("assets", []):
        if asset.get("name") == "Transport-Empire-300102.tar":
            print(asset["browser_download_url"])
            raise SystemExit(0)
raise SystemExit("No packaged build is published yet. Check the GitHub Actions build first.")
' <<<"$release_json")"

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT
archive="$tmp_dir/$ASSET"

printf 'Downloading package...\n'
curl --fail --silent --show-error --location --retry 3 "$asset_url" --output "$archive"

tar -tf "$archive" | grep -Eq '^\./?info.nut$' || {
  printf 'Downloaded package is invalid: info.nut is missing at the archive root.\n' >&2
  exit 1
}
tar -tf "$archive" | grep -Eq '^\./?main.nut$' || {
  printf 'Downloaded package is invalid: main.nut is missing at the archive root.\n' >&2
  exit 1
}

mkdir -p "$DATA_DIR/ai"
install -m 0644 "$archive" "$DATA_DIR/ai/$ASSET"

# Prefer the Flatpak instance when its profile directory is the detected target.
if [[ "$DATA_DIR" == "$HOME/.var/app/org.openttd.OpenTTD/data/openttd" ]] \
   && command -v flatpak >/dev/null 2>&1 \
   && flatpak info org.openttd.OpenTTD >/dev/null 2>&1; then
  OPENTTD_COMMAND=(flatpak run org.openttd.OpenTTD)
elif command -v openttd >/dev/null 2>&1; then
  OPENTTD_COMMAND=(openttd)
elif command -v flatpak >/dev/null 2>&1 \
     && flatpak info org.openttd.OpenTTD >/dev/null 2>&1; then
  OPENTTD_COMMAND=(flatpak run org.openttd.OpenTTD)
else
  printf '\nTransport Empire was copied, but OpenTTD itself was not found.\n' >&2
  printf 'Install OpenTTD, then rerun this installer to fetch its three AI libraries automatically.\n' >&2
  exit 1
fi

printf '\nInstalling the required AI libraries through OpenTTD...\n'
python3 - "$DATA_DIR" "${OPENTTD_COMMAND[@]}" <<'PY'
import os
import re
import selectors
import subprocess
import sys
import tempfile
import time

data_dir = sys.argv[1]
command = sys.argv[2:]
targets = {
    "AILib Common 2": ("434c4346", "e59a176a"),
    "AILib List 3": ("434c414c", "1a004fe2"),
    "AILib.String 2": ("434c5346", "61b8396e"),
}

fd, config_path = tempfile.mkstemp(prefix=".transport-empire-", suffix=".cfg", dir=data_dir)
os.close(fd)
process = None
selector = selectors.DefaultSelector()
buffer = ""
output = ""

def send(line):
    process.stdin.write(line + "\n")
    process.stdin.flush()

def read_until(marker, timeout, start=0):
    global buffer, output
    deadline = time.monotonic() + timeout
    while marker not in output[start:]:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise RuntimeError("Timed out waiting for OpenTTD: " + marker)
        events = selector.select(min(remaining, 1.0))
        if not events:
            if process.poll() is not None:
                raise RuntimeError("OpenTTD exited unexpectedly. " + output[-1800:])
            continue
        chunk = os.read(process.stdout.fileno(), 4096).decode("utf-8", "replace")
        if not chunk:
            raise RuntimeError("OpenTTD closed its output. " + output[-1800:])
        buffer += chunk
        output += chunk
    return output[start:]

def get_states():
    start = len(output)
    marker = "__TRANSPORT_EMPIRE_STATE_END__"
    send("content state")
    send("echo " + marker)
    result = read_until(marker, 15, start)
    states = {}
    pattern = re.compile(
        r"(\d+), AI library, (Installed|Not selected|Selected|Dep Selected|Unknown), "
        r"(.*?), ([0-9A-Fa-f]{8}), ([0-9A-Fa-f]{32})"
    )
    for line in result.splitlines():
        match = pattern.search(line)
        if not match:
            continue
        content_id, state, name, unique_id, md5 = match.groups()
        states[unique_id.upper()] = {
            "id": content_id,
            "state": state,
            "name": name,
            "md5": md5.lower(),
        }
    return states

try:
    process = subprocess.Popen(
        command + ["-D", "-c", config_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    selector.register(process.stdout, selectors.EVENT_READ)
    time.sleep(2)
    if process.poll() is not None:
        raise RuntimeError("OpenTTD could not start its dedicated console.")

    print("Contacting the official OpenTTD content service...")
    send("content update ailib")
    update_output = read_until("Content server connection closed.", 120)
    if "connection failed" in update_output.lower():
        raise RuntimeError("OpenTTD could not connect to its content service.")

    states = get_states()
    selected = []
    for label, (unique_id, md5_prefix) in targets.items():
        item = states.get(unique_id.upper())
        if item is None or not item["md5"].startswith(md5_prefix):
            raise RuntimeError("The expected library version was not found online: " + label)
        if item["state"] != "Installed":
            send("content select " + item["id"])
            selected.append(label)

    if selected:
        print("Downloading: " + ", ".join(selected))
        start = len(output)
        send("content download")
        read_until("Content server connection closed.", 180, start)

    final_states = get_states()
    for label, (unique_id, md5_prefix) in targets.items():
        item = final_states.get(unique_id.upper())
        if item is None or item["state"] != "Installed" or not item["md5"].startswith(md5_prefix):
            raise RuntimeError("Library installation could not be verified: " + label)

    print("All three required libraries are installed and verified.")
except Exception as error:
    print("Automatic library installation failed: " + str(error), file=sys.stderr)
    if output:
        print(output[-1800:], file=sys.stderr)
    sys.exit_code = 1
finally:
    if process is not None and process.poll() is None:
        try:
            send("quit")
            process.wait(timeout=8)
        except Exception:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
    selector.close()
    try:
        os.unlink(config_path)
    except OSError:
        pass

if getattr(sys, "exit_code", 0):
    raise SystemExit(sys.exit_code)
PY

printf '\nTransport Empire and its required libraries are installed.\n'
printf 'AI package: %s/ai/%s\n' "$DATA_DIR" "$ASSET"
printf 'Restart OpenTTD, select Transport Empire in an AI slot, and start a new game.\n'
