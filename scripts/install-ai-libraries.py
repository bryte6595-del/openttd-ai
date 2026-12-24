#!/usr/bin/env python3
"""Install Transport Empire's BaNaNaS AI libraries through OpenTTD itself."""

import fcntl
import os
import pty
import re
import select
import shutil
import subprocess
import sys
import termios
import time

# The console prints the numeric unique_id in host-order hex, byte-reversed
# from the IDs shown on the BaNaNaS website.
LIBRARIES = {
    "46434C43": "AILib Common 2",
    "4C414C43": "AILib List 3",
    "46534C43": "AILib.String 2",
}
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
ROW = re.compile(r"^\s*(\d+),\s*AI library,\s*([^,]+),\s*([^,]+),\s*([0-9a-fA-F]{8}),")


def executable():
    override = os.environ.get("OPENTTD_BIN")
    if override:
        return [override]
    if os.environ.get("OPENTTD_FLATPAK") == "1":
        flatpak = shutil.which("flatpak")
        if flatpak:
            return [flatpak, "run", "org.openttd.OpenTTD"]
        raise RuntimeError("Flatpak was selected, but the flatpak command was not found.")
    native = shutil.which("openttd")
    if native:
        return [native]
    flatpak = shutil.which("flatpak")
    if flatpak:
        try:
            result = subprocess.run(
                [flatpak, "info", "org.openttd.OpenTTD"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=10,
            )
            if result.returncode == 0:
                return [flatpak, "run", "org.openttd.OpenTTD"]
        except (OSError, subprocess.TimeoutExpired):
            pass
    raise RuntimeError("OpenTTD was not found. Install OpenTTD first, then rerun this installer.")


def ensure_game_closed():
    proc_root = "/proc"
    if not os.path.isdir(proc_root):
        return
    for entry in os.scandir(proc_root):
        if not entry.name.isdigit():
            continue
        try:
            with open(os.path.join(entry.path, "comm"), encoding="utf-8") as handle:
                process_name = handle.read().strip().lower()
        except (OSError, UnicodeError):
            continue
        if process_name == "openttd":
            raise RuntimeError(
                "Close OpenTTD before installing its libraries, then rerun this installer."
            )


def main():
    ensure_game_closed()
    command = executable() + ["-D", "-x"]
    master, slave = pty.openpty()
    terminal_settings = termios.tcgetattr(slave)
    terminal_settings[3] &= ~termios.ECHO
    termios.tcsetattr(slave, termios.TCSANOW, terminal_settings)
    process = subprocess.Popen(
        command,
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
        start_new_session=True,
        preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0),
    )
    os.close(slave)
    buffer = ""

    def read_until(marker, timeout, description):
        nonlocal buffer
        deadline = time.monotonic() + timeout
        while marker not in buffer:
            if process.poll() is not None:
                raise RuntimeError("OpenTTD exited before " + description + ".")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RuntimeError("Timed out while " + description + ".")
            ready, _, _ = select.select([master], [], [], min(1.0, remaining))
            if ready:
                try:
                    chunk = os.read(master, 65536).decode("utf-8", "replace")
                except OSError:
                    raise RuntimeError("OpenTTD closed its console unexpectedly.")
                buffer += chunk
                if len(buffer) > 2_000_000:
                    buffer = buffer[-1_000_000:]
        before, buffer = buffer.split(marker, 1)
        return ANSI.sub("", before)

    def send(line):
        os.write(master, (line + "\n").encode())

    try:
        # Give the dedicated server time to initialize its console.
        time.sleep(4)
        if process.poll() is not None:
            raise RuntimeError("OpenTTD could not start its temporary content session.")

        print("Connecting to OpenTTD's online content catalogue...")
        send("content update ailib")
        update_log = read_until(
            "Content server connection closed.", 120, "updating the content catalogue"
        )
        if "connection failed" in update_log.lower():
            raise RuntimeError("OpenTTD could not connect to its online content service.")

        send("content state")
        send("echo __TRANSPORT_EMPIRE_STATE_END__")
        state_log = read_until(
            "__TRANSPORT_EMPIRE_STATE_END__", 30, "reading the content catalogue"
        )
        found = {}
        for line in ANSI.sub("", state_log).replace("\r", "").splitlines():
            match = ROW.match(line)
            if match:
                numeric_id, _, _, unique_id = match.groups()
                uid = unique_id.upper()
                if uid in LIBRARIES:
                    found[uid] = numeric_id

        missing = [name for uid, name in LIBRARIES.items() if uid not in found]
        if missing:
            raise RuntimeError(
                "The online catalogue did not contain: "
                + ", ".join(missing)
                + "; console response was: "
                + repr(state_log[:1200])
            )

        for uid in LIBRARIES:
            send("content select " + found[uid])

        send("content select")
        send("echo __TRANSPORT_EMPIRE_SELECTED_END__")
        selected_log = read_until(
            "__TRANSPORT_EMPIRE_SELECTED_END__", 30, "checking library dependencies"
        )
        selected_rows = []
        for line in ANSI.sub("", selected_log).replace("\r", "").splitlines():
            match = ROW.match(line)
            if match:
                numeric_id, state, name, unique_id = match.groups()
                if state.strip() in ("Selected", "Dep Selected"):
                    selected_rows.append((numeric_id, name.strip(), unique_id.upper()))

        print("Downloading required libraries and any missing dependencies...")
        send("content download")
        download_prefix = read_until(
            "Downloading ", 30, "starting the library download"
        )
        download_detail = read_until(
            " file(s)", 30, "reading the download queue"
        )
        download_log = download_prefix + "Downloading " + download_detail + " file(s)"
        count_match = re.search(r"Downloading (\d+) file\(s\)", download_log)
        if not count_match:
            raise RuntimeError("OpenTTD did not report a download count.")
        expected = int(count_match.group(1))

        if expected:
            deadline = time.monotonic() + 300
            while True:
                completed = len(
                    re.findall(r"Completed download of ", ANSI.sub("", buffer))
                )
                if completed >= expected:
                    break
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise RuntimeError(
                        f"Only {completed} of {expected} content files finished downloading."
                    )
                ready, _, _ = select.select([master], [], [], min(1.0, remaining))
                if ready:
                    buffer += os.read(master, 65536).decode("utf-8", "replace")

        send("rescan_ai")
        send("content state")
        send("echo __TRANSPORT_EMPIRE_INSTALLED_END__")
        installed_log = read_until(
            "__TRANSPORT_EMPIRE_INSTALLED_END__", 30, "verifying installed content"
        )
        installed = set()
        for line in ANSI.sub("", installed_log).replace("\r", "").splitlines():
            match = ROW.match(line)
            if match:
                _, state, _, unique_id = match.groups()
                if unique_id.upper() in LIBRARIES and state.strip() == "Installed":
                    installed.add(unique_id.upper())
        missing_after_download = [
            name for uid, name in LIBRARIES.items() if uid not in installed
        ]
        if missing_after_download:
            raise RuntimeError(
                "OpenTTD did not mark these libraries as installed: "
                + ", ".join(missing_after_download)
                + "; content state was: "
                + repr(installed_log[:1200])
            )
        send("quit")
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.terminate()
            process.wait(timeout=5)

        print("All required AI libraries are installed.")
        return 0
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
        os.close(master)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print("AI library installation failed: " + str(error), file=sys.stderr)
        raise SystemExit(1)
