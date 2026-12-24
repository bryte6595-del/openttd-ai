#!/usr/bin/env python3
"""Verify that Transport Empire progresses from startup to a passenger bus service."""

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
        raise RuntimeError("This route test requires OpenTTD 13.4; found: " + version_text.strip())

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
    history = []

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
                raise RuntimeError(
                    "Timed out while " + description + ". Console: " + repr(buffer[-2000:])
                )
            ready, _, _ = select.select([master], [], [], min(1.0, remaining))
            if ready:
                buffer += os.read(master, 65536).decode("utf-8", "replace")
                if len(buffer) > 2_000_000:
                    buffer = buffer[-1_000_000:]
        before, buffer = buffer.split(marker, 1)
        cleaned = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", before).replace("\r", "")
        history.append(cleaned)
        if len(history) > 20:
            del history[:-20]
        return cleaned

    def check_errors(output):
        lowered = output.lower()
        found = [marker for marker in ERROR_MARKERS if marker.lower() in lowered]
        if found:
            raise RuntimeError(
                "OpenTTD reported an AI error: "
                + ", ".join(found)
                + ". Console: "
                + repr(output[-2000:])
            )

    try:
        time.sleep(4)
        if process.poll() is not None:
            raise RuntimeError("OpenTTD 13.4 could not start a dedicated server.")

        send("newgame 13401340")
        send("echo __TRANSPORT_EMPIRE_ROUTE_MAP_END__")
        map_log = read_until(
            "__TRANSPORT_EMPIRE_ROUTE_MAP_END__", 30, "starting the route-test map"
        )
        check_errors(map_log)
        time.sleep(8)

        send("list_ai")
        send("echo __TRANSPORT_EMPIRE_ROUTE_AI_LIST_END__")
        ai_list = read_until(
            "__TRANSPORT_EMPIRE_ROUTE_AI_LIST_END__", 30, "checking the installed AI"
        )
        if "Transport Empire" not in ai_list:
            raise RuntimeError(
                "Transport Empire is not visible to OpenTTD 13.4. AI list: "
                + repr(ai_list[-1600:])
            )

        send("debug_level script=4")
        send('start_ai "Transport Empire"')
        send("echo __TRANSPORT_EMPIRE_ROUTE_START_END__")
        start_log = read_until(
            "__TRANSPORT_EMPIRE_ROUTE_START_END__", 30, "starting Transport Empire"
        )
        check_errors(start_log)

        print(
            "Transport Empire started. Waiting up to five minutes for its first passenger bus.",
            flush=True,
        )
        deadline = time.monotonic() + 300
        last_company_log = ""
        last_progress = time.monotonic()
        while time.monotonic() < deadline:
            send("companies")
            send("echo __TRANSPORT_EMPIRE_ROUTE_COMPANIES_END__")
            last_company_log = read_until(
                "__TRANSPORT_EMPIRE_ROUTE_COMPANIES_END__",
                15,
                "checking the AI company and bus fleet",
            )
            check_errors(last_company_log)

            for line in last_company_log.splitlines():
                if "Company Name:" not in line or not line.rstrip().endswith("AI"):
                    continue
                match = re.search(r"\(T:(\d+), R:(\d+), P:(\d+), S:(\d+)\)", line)
                if match:
                    road_vehicles = int(match.group(2))
                    if road_vehicles > 0:
                        print(
                            "PASS: Transport Empire created a passenger bus service "
                            + f"with {road_vehicles} road vehicle(s).",
                            flush=True,
                        )
                        return 0
            if time.monotonic() - last_progress >= 30:
                print("Route test progress: " + repr(last_company_log[-500:]), flush=True)
                last_progress = time.monotonic()
            time.sleep(5)

        diagnostic = "\n".join(history[-8:])
        raise RuntimeError(
            "Transport Empire started but did not build a bus within five minutes. "
            "Latest company state: "
            + repr(last_company_log[-1600:])
            + " Recent console output: "
            + repr(diagnostic[-5000:])
        )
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
        print("Transport Empire route test failed: " + str(error), file=sys.stderr)
        raise SystemExit(1)
