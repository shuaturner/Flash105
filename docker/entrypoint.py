from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from musicbot.youtube_oauth import effective_token


PID_DIR = Path("/tmp/flash105")
SHUTDOWN_TIMEOUT_SECONDS = 20


@dataclass(frozen=True, slots=True)
class ProcessSpec:
    name: str
    command: tuple[str, ...]
    cwd: str
    environment: dict[str, str]


PROCESS_SPECS = (
    ProcessSpec(
        name="yt-cipher",
        command=("/usr/local/bin/node", "/opt/yt-cipher/dist/server.js"),
        cwd="/opt/yt-cipher",
        environment={
            "HOST": "127.0.0.1",
            "PORT": "8001",
            "TMPDIR": "/app/data/yt-cipher-cache",
        },
    ),
    ProcessSpec(
        name="lavalink",
        command=("/usr/bin/java", "-Xms128M", "-Xmx512M", "-jar", "/opt/Lavalink/Lavalink.jar"),
        cwd="/opt/Lavalink",
        environment={},
    ),
    ProcessSpec(
        name="bot",
        command=("/usr/local/bin/python", "/app/main.py"),
        cwd="/app",
        environment={
            "LAVALINK_HOST": "127.0.0.1",
            "LAVALINK_PORT": "2333",
            "LAVALINK_PASSWORD": "youshallnotpass",
            "LAVALINK_SECURED": "false",
        },
    ),
)


def log_oauth_status() -> None:
    if os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip():
        print("YouTube OAuth: refresh token configured.", flush=True)
        return

    print("=" * 68, flush=True)
    print("YOUTUBE OAUTH SETUP REQUIRED", flush=True)
    print("Flash105 will print a Google verification link and one-time code below.", flush=True)
    print("Open https://www.google.com/device and enter the displayed code.", flush=True)
    print("Use a dedicated burner YouTube account, not your primary account.", flush=True)
    print("After approval, save the generated refresh token using:", flush=True)
    print("docker compose exec flash105 python -m musicbot.youtube_oauth set", flush=True)
    print("Then restart Flash105. Never share or commit that token.", flush=True)
    print("=" * 68, flush=True)


def start_process(spec: ProcessSpec) -> subprocess.Popen[bytes]:
    environment = os.environ.copy()
    environment.update(spec.environment)
    process = subprocess.Popen(
        spec.command,
        cwd=spec.cwd,
        env=environment,
        start_new_session=True,
    )
    (PID_DIR / f"{spec.name}.pid").write_text(str(process.pid), encoding="ascii")
    print(f"Started {spec.name} with PID {process.pid}", flush=True)
    return process


def stop_processes(processes: dict[str, subprocess.Popen[bytes]]) -> None:
    for process in processes.values():
        if process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

    deadline = time.monotonic() + SHUTDOWN_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        if all(process.poll() is not None for process in processes.values()):
            return
        time.sleep(0.1)

    for process in processes.values():
        if process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    for process in processes.values():
        try:
            process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            pass


def main() -> int:
    # Persisted changes also override a stale token baked into the container environment.
    os.environ["YOUTUBE_REFRESH_TOKEN"] = effective_token()
    PID_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    for pid_file in PID_DIR.glob("*.pid"):
        pid_file.unlink()

    stopping = False

    def request_shutdown(signum: int, _frame: object) -> None:
        nonlocal stopping
        print(f"Received signal {signum}; stopping Flash105", flush=True)
        stopping = True

    signal.signal(signal.SIGTERM, request_shutdown)
    signal.signal(signal.SIGINT, request_shutdown)
    log_oauth_status()

    processes: dict[str, subprocess.Popen[bytes]] = {}
    try:
        for spec in PROCESS_SPECS:
            processes[spec.name] = start_process(spec)

        while not stopping:
            for name, process in processes.items():
                return_code = process.poll()
                if return_code is not None:
                    print(f"{name} exited unexpectedly with code {return_code}", file=sys.stderr, flush=True)
                    return return_code or 1
            time.sleep(0.5)
        return 0
    finally:
        stop_processes(processes)
        for pid_file in PID_DIR.glob("*.pid"):
            pid_file.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
