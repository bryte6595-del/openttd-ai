#!/usr/bin/env python3
"""Start Transport Empire in a disposable OpenTTD 13.4 game and verify it stays alive."""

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

ERROR_MARKERS = (
    "Failed to load the specified AI",
    "Failed to load library",
    "Script error",
    "AI crashed",
    "AIs are not allowed in multiplayer",
    "AIs can only be managed in a game",
    "Can't start a new AI",
)


def ensure_game_closed():
    for entry in os.scandir("/proc"):
        if not entry.name.isdigit():
            continue
        try:
            with open(os.path.join(entry.path, "comm"), encoding="utf-8") as handle:
                name = handle.read().strip().lower()
        except (OSError, UnicodeError):
            continue
        if name == "openttd":
            raise RuntimeError("An OpenTTD process is already running.")


def main():
    binary = shutil.which("openttd")
    if not binary:
        raise RuntimeError("OpenTTD executable not found.")

    version = subprocess.run(
        [binary, "--version"], capture_output=True, text=True, timeout=10
    )
    version_text = version.stdout + version.stderr
    if "13.4" not in version_text:
        raise RuntimeError("This smoke test requires OpenTTD 13.4; found: " + version_text.strip())

    ensure_game_closed()
    master, slave = pty.openpty()
    settings = termios.tcgetattr(slave)
    settings[3] &= ~termios.ECHO
    termios.tcsetattr(slave, termios.TCSANOW, settings)
    env = os.environ.copy()
    env["LC_ALL"] = "C"
    process = subprocess.Popen(
        [binary, "-D", "-x"],
        stdin=slave,
        stdout=slave,
        stderr=slave,
        close_fds=True,
        start_new_session=True,
        preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0),
        env=env,
    )
    os.close(slave)
    buffer = ""

    def send(command):
        os.write(master, (command + "\n").encode())

    def read_until(marker, timeout, description):
        nonlocal buffer
        deadline = time.monotonic() + timeout
        while marker not in buffer:
            if process.poll() is not None:
                raise RuntimeError("OpenTTD exited while " + description + ".")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RuntimeError("Timed out while " + description + ". Output: " + repr(buffer[-1200:]))
            ready, _, _ = select.select([master], [], [], min(1.0, remaining))
            if ready:
                buffer += os.read(master, 65536).decode("utf-8", "replace")
                if len(buffer) > 2_000_000:
                    buffer = buffer[-1_000_000:]
        before, buffer = buffer.split(marker, 1)
        return re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", before).replace("\r", "")

    def check_errors(output):
        lowered = output.lower()
        found = [marker for marker in ERROR_MARKERS if marker.lower() in lowered]
        if found:
            raise RuntimeError("OpenTTD reported an AI startup error: " + ", ".join(found) + ". Output: " + repr(output[-1600:]))

    try:
        time.sleep(4)
        if process.poll() is not None:
            raise RuntimeError("OpenTTD 13.4 could not start a dedicated server.")

        send("set_newgame ai_in_multiplayer 1")
        send("newgame 13401340")
        send("echo __TRANSPORT_EMPIRE_MAP_COMMAND_SENT__")
        map_log = read_until(
            "__TRANSPORT_EMPIRE_MAP_COMMAND_SENT__", 30, "starting the test map"
        )
        check_errors(map_log)
        time.sleep(10)

        send("list_dirs ai")
        send("echo __TRANSPORT_EMPIRE_AI_DIRS_END__")
        ai_dirs = read_until(
            "__TRANSPORT_EMPIRE_AI_DIRS_END__", 30, "reading OpenTTD AI directories"
        )
        send("list_dirs ailib")
        send("echo __TRANSPORT_EMPIRE_AILIB_DIRS_END__")
        ailib_dirs = read_until(
            "__TRANSPORT_EMPIRE_AILIB_DIRS_END__", 30, "reading OpenTTD AI library directories"
        )
        print("OpenTTD AI directories:\n" + ai_dirs, flush=True)
        print("OpenTTD AI library directories:\n" + ailib_dirs, flush=True)
        expected_data = os.environ.get("XDG_DATA_HOME", os.path.join(os.path.expanduser("~"), ".local", "share"))
        expected_ai_dir = os.path.join(expected_data, "openttd", "ai", "Transport-Empire")
        print("Installer AI directory exists: " + str(os.path.isfile(os.path.join(expected_ai_dir, "info.nut"))), flush=True)

        send("rescan_ai")
        send("list_ai")
        send("echo __TRANSPORT_EMPIRE_AI_LIST_END__")
        ai_list = read_until(
            "__TRANSPORT_EMPIRE_AI_LIST_END__", 30, "checking installed AIs"
        )
        if "Transport Empire" not in ai_list:
            raise RuntimeError("Transport Empire is not visible to OpenTTD 13.4. AI list: " + repr(ai_list[-1600:]))

        send("debug_level script=4")
        send('start_ai "Transport Empire"')
        send("echo __TRANSPORT_EMPIRE_START_SENT__")
        start_log = read_until(
            "__TRANSPORT_EMPIRE_START_SENT__", 30, "requesting AI startup"
        )
        check_errors(start_log)

        print("Transport Empire is listed by OpenTTD 13.4; waiting for its company to start.", flush=True)
        deadline = time.monotonic() + 75
        company_log = ""
        while time.monotonic() < deadline:
            send("companies")
            send("echo __TRANSPORT_EMPIRE_COMPANIES_END__")
            company_log = read_until(
                "__TRANSPORT_EMPIRE_COMPANIES_END__", 10, "checking the AI company"
            )
            check_errors(company_log)
            if re.search(r"Company Name:.*?\bAI\b", company_log, re.S):
                break
            time.sleep(2)
        else:
            raise RuntimeError("Transport Empire did not create an AI company. Console: " + repr(company_log[-1600:]))

        # Give the AI a little time to execute its first decisions and catch delayed load errors.
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], min(1.0, deadline - time.monotonic()))
            if ready:
                buffer += os.read(master, 65536).decode("utf-8", "replace")
        check_errors(re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", buffer).replace("\r", ""))

        print("PASS: Transport Empire started an AI company in OpenTTD 13.4.", flush=True)
        return 0
    finally:
        if process.poll() is None:
            try:
                os.write(master, b"quit\n")
            except OSError:
                pass
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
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
        print("Transport Empire smoke test failed: " + str(error), file=sys.stderr)
        raise SystemExit(1)
