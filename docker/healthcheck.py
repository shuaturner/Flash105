from __future__ import annotations

import os
import socket
import sys
from pathlib import Path


EXPECTED_PROCESSES = {"bot", "lavalink", "yt-cipher"}
INTERNAL_PORTS = (2333, 8001)
PID_DIR = Path("/tmp/flash105")


def main() -> int:
    for process_name in EXPECTED_PROCESSES:
        pid_file = PID_DIR / f"{process_name}.pid"
        pid = int(pid_file.read_text(encoding="ascii"))
        os.kill(pid, 0)

    for port in INTERNAL_PORTS:
        with socket.create_connection(("127.0.0.1", port), timeout=2):
            pass

    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError):
        sys.exit(1)
