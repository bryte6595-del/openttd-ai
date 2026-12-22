#!/usr/bin/env python3
"""Exercise the dependency installer against a simulated OpenTTD console."""

import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "scripts" / "install-ai-libraries.py"

FAKE_OPENTTD = r'''#!/usr/bin/env python3
import sys

libraries = {
    "101": ("AILibCommon", "46434c43"),
    "102": ("AILibList", "4c414c43"),
    "103": ("AILib.String", "46534c43"),
}
selected = []
downloaded = False

for raw in sys.stdin:
    command = raw.strip()
    if command == "content update ailib":
        print("Content server connection established.", flush=True)
        print("Content server connection closed.", flush=True)
    elif command == "content state":
        state = "Installed" if downloaded else "Not selected"
        for cid, (name, uid) in libraries.items():
            print(f"{cid}, AI library, {state}, {name}, {uid}, 00000000000000000000000000000000", flush=True)
    elif command.startswith("content select ") and command != "content select":
        selected.append(command.rsplit(" ", 1)[1])
    elif command == "content select":
        for cid in selected:
            name, uid = libraries[cid]
            print(f"{cid}, AI library, Selected, {name}, {uid}, 00000000000000000000000000000000", flush=True)
    elif command == "content download":
        downloaded = True
        print("Downloading 3 file(s) (300 bytes).", flush=True)
        for cid in selected:
            print(f"Completed download of {cid}.", flush=True)
    elif command == "list_ai_libs":
        print("List of AI libraries:", flush=True)
        print("AILibCommon (v2): simulated", flush=True)
        print("AILibList (v3): simulated", flush=True)
        print("AILib.String (v2): simulated", flush=True)
    elif command.startswith("echo "):
        print(command[5:], flush=True)
    elif command == "quit":
        break
'''


def main():
    with tempfile.TemporaryDirectory(prefix="transport-empire-test-") as temp:
        fake = pathlib.Path(temp) / "openttd-fake"
        fake.write_text(FAKE_OPENTTD, encoding="utf-8")
        fake.chmod(0o755)
        env = os.environ.copy()
        env["OPENTTD_BIN"] = str(fake)
        result = subprocess.run(
            [sys.executable, str(INSTALLER)],
            env=env,
            text=True,
            capture_output=True,
            timeout=30,
        )
        if result.returncode != 0:
            sys.stderr.write(result.stdout)
            sys.stderr.write(result.stderr)
            raise SystemExit(result.returncode)
        if "All required AI libraries are installed." not in result.stdout:
            raise SystemExit("Installer did not report successful library installation.")
        print("PASS: simulated OpenTTD content update, selection, download, and rescan.")


if __name__ == "__main__":
    main()
