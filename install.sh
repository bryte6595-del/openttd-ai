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
elif command -v openttd >/dev/null 2>&1; then
  if [[ -d "${XDG_DATA_HOME:-$HOME/.local/share}/openttd" ]]; then
    DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/openttd"
  elif [[ -d "$HOME/.openttd" ]]; then
    DATA_DIR="$HOME/.openttd"
  else
    DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/openttd"
  fi
elif command -v flatpak >/dev/null 2>&1 && flatpak info org.openttd.OpenTTD >/dev/null 2>&1; then
  DATA_DIR="$HOME/.var/app/org.openttd.OpenTTD/data/openttd"
else
  printf 'OpenTTD was not found. Install OpenTTD first, then rerun this installer.\n' >&2
  exit 1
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

printf '\nInstalling Transport Empire's required AI libraries...\n'
curl --fail --silent --show-error --location --retry 3 \
  "https://raw.githubusercontent.com/$REPO/main/scripts/install-ai-libraries.py" \
  --output "$tmp_dir/install-ai-libraries.py"
python3 "$tmp_dir/install-ai-libraries.py"

printf '\nTransport Empire and its required libraries are installed.\n'
printf 'AI package: %s/ai/%s\n' "$DATA_DIR" "$ASSET"
printf '\nRestart OpenTTD and select Transport Empire in an AI slot.\n'
