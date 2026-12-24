#!/usr/bin/env bash
set -Eeuo pipefail

REPO="bryte6595-del/openttd-ai"
ASSET="Transport-Empire-300102.tar"
CHECKSUM_ASSET="$ASSET.sha256"

for command in curl python3 tar install sha256sum grep; do
  if ! command -v "$command" >/dev/null 2>&1; then
    printf 'Missing required command: %s\n' "$command" >&2
    exit 1
  fi
done

if [[ -n "${OPENTTD_DATA_DIR:-}" ]]; then
  DATA_DIR="$OPENTTD_DATA_DIR"
elif command -v flatpak >/dev/null 2>&1 \
     && flatpak info org.openttd.OpenTTD >/dev/null 2>&1; then
  DATA_DIR="$HOME/.var/app/org.openttd.OpenTTD/data/openttd"
elif [[ -d "${XDG_DATA_HOME:-$HOME/.local/share}/openttd" ]]; then
  DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/openttd"
elif [[ -d "$HOME/.openttd" ]]; then
  DATA_DIR="$HOME/.openttd"
else
  DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/openttd"
fi

REF="${TRANSPORT_EMPIRE_REF:-main}"
if [[ "$REF" =~ ^[0-9a-fA-F]{40}$ ]]; then
  TAG="build-${REF:0:12}"
  asset_url="https://github.com/$REPO/releases/download/$TAG/$ASSET"
  checksum_url="https://github.com/$REPO/releases/download/$TAG/$CHECKSUM_ASSET"
else
  printf 'Finding the newest Transport Empire release on GitHub...\n'
  release_json="$(curl --fail --silent --show-error --location \
    -H 'Accept: application/vnd.github+json' \
    "https://api.github.com/repos/$REPO/releases?per_page=100")"

  asset_info="$(python3 -c '
import json, sys
releases = json.load(sys.stdin)
candidates = []
for release in releases:
    assets = {asset.get("name"): asset for asset in release.get("assets", [])}
    package = assets.get("Transport-Empire-300102.tar")
    checksum = assets.get("Transport-Empire-300102.tar.sha256")
    if package and checksum:
        published = release.get("published_at") or release.get("created_at") or ""
        candidates.append((published, package["browser_download_url"], checksum["browser_download_url"]))
if not candidates:
    raise SystemExit("No complete packaged release is published yet.")
_, package_url, checksum_url = max(candidates, key=lambda item: item[0])
print(package_url + "\t" + checksum_url)
' <<<"$release_json")"
  IFS=$'\t' read -r asset_url checksum_url <<<"$asset_info"
fi

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT
archive="$tmp_dir/$ASSET"
checksum_file="$tmp_dir/$CHECKSUM_ASSET"
archive_list="$tmp_dir/archive.list"

printf 'Downloading the latest package and its checksum...\n'
curl --fail --silent --show-error --location --retry 3 "$asset_url" --output "$archive"
curl --fail --silent --show-error --location --retry 3 "$checksum_url" --output "$checksum_file"

printf 'Verifying package integrity...\n'
(
  cd "$tmp_dir"
  sha256sum --check "$CHECKSUM_ASSET"
)

# Write the full listing to a file before searching. With pipefail, grep -q
# can close tar's output early and make a valid archive look corrupt.
tar -tf "$archive" > "$archive_list"
grep -Eq '^(\./)?info.nut$' "$archive_list" || {
  printf 'Downloaded package is invalid: info.nut is missing at the archive root.\n' >&2
  exit 1
}
grep -Eq '^(\./)?main.nut$' "$archive_list" || {
  printf 'Downloaded package is invalid: main.nut is missing at the archive root.\n' >&2
  exit 1
}

AI_DIR="$DATA_DIR/ai/Transport-Empire"
rm -rf "$AI_DIR"
mkdir -p "$AI_DIR"
tar -xf "$archive" -C "$AI_DIR" --no-same-owner --no-same-permissions
test -f "$AI_DIR/info.nut" && test -f "$AI_DIR/main.nut" || {
  printf 'Package extraction failed: required AI files are missing.\\n' >&2
  exit 1
}

# A piped install (curl | bash) has no local helper file, so fetch the
# matching helper from this repository. A checked-out clone uses its own copy.
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]:-}")" 2>/dev/null && pwd -P || true)"
LIBRARY_INSTALLER="$SCRIPT_DIR/scripts/install-ai-libraries.py"
if [[ ! -f "$LIBRARY_INSTALLER" ]]; then
  LIBRARY_INSTALLER="$tmp_dir/install-ai-libraries.py"
  REF="${TRANSPORT_EMPIRE_REF:-main}"
  curl --fail --silent --show-error --location --retry 3 \
    "https://raw.githubusercontent.com/$REPO/$REF/scripts/install-ai-libraries.py" \
    --output "$LIBRARY_INSTALLER"
fi

if [[ "$DATA_DIR" == "$HOME/.var/app/org.openttd.OpenTTD/data/openttd" ]]; then
  OPENTTD_FLATPAK=1 python3 "$LIBRARY_INSTALLER"
else
  python3 "$LIBRARY_INSTALLER"
fi

printf '\nTransport Empire and its required libraries are installed.\n'
printf 'AI package: %s/ai/Transport-Empire\n' "$DATA_DIR"
printf 'Restart OpenTTD, select Transport Empire in an AI slot, and start a new game.\n'
