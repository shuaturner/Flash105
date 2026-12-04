"""Manage a persistent YouTube OAuth override without recreating the container."""
from __future__ import annotations

import argparse
import getpass
import os
import sys
import tempfile
from pathlib import Path


TOKEN_PATH = Path("/app/data/youtube-refresh-token")


def effective_token(path: Path | None = None) -> str:
    path = TOKEN_PATH if path is None else path
    # An empty override deliberately starts a fresh device authorization flow.
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()


def save_token(token: str, path: Path | None = None) -> None:
    path = TOKEN_PATH if path is None else path
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=".youtube-token-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            stream.write(token)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("set", "reset", "status", "use-env"))
    args = parser.parse_args()
    try:
        if args.action == "status":
            source = "saved override" if TOKEN_PATH.exists() else "container environment"
            state = "configured" if effective_token() else "device authorization required"
            print(f"YouTube OAuth: {state} ({source}).")
            print("Changes take effect on the next container restart.")
            return 0
        if args.action == "set":
            if not sys.stdin.isatty():
                parser.error("set requires an interactive terminal; use docker compose exec flash105 python -m musicbot.youtube_oauth set")
            token = getpass.getpass("YouTube refresh token (hidden): ").strip()
            if not token or any(char.isspace() for char in token):
                parser.error("provide a non-empty refresh token without whitespace")
            save_token(token)
            print("YouTube refresh token saved.")
        elif args.action == "reset":
            save_token("")
            print("Saved a reset override. The next start will request Google device authorization.")
        else:
            TOKEN_PATH.unlink(missing_ok=True)
            print("Saved override removed. The next start will use YOUTUBE_REFRESH_TOKEN.")
    except (OSError, UnicodeError):
        print("Unable to access the OAuth file. Check /app/data permissions and encoding.", file=sys.stderr)
        return 1
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled; saved token unchanged.", file=sys.stderr)
        return 1
    print("Restart Flash105 to apply the change (this interrupts playback).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
