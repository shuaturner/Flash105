import contextlib
import importlib.util
import io
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from musicbot import youtube_oauth as oauth


class OAuthTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "data" / "token"

    def test_override_survives_reload_and_empty_override_ignores_old_env(self):
        with patch.dict(os.environ, {"YOUTUBE_REFRESH_TOKEN": "old-token"}):
            self.assertEqual(oauth.effective_token(self.path), "old-token")
            oauth.save_token("replacement", self.path)
            self.assertEqual(oauth.effective_token(self.path), "replacement")
            oauth.save_token("", self.path)
            self.assertEqual(oauth.effective_token(self.path), "")
            self.path.unlink()
            self.assertEqual(oauth.effective_token(self.path), "old-token")

    def test_failed_replace_preserves_previous_token_and_cleans_temporary_file(self):
        oauth.save_token("previous", self.path)
        with patch.object(oauth.os, "replace", side_effect=OSError):
            with self.assertRaises(OSError):
                oauth.save_token("replacement", self.path)
        self.assertEqual(self.path.read_text(), "previous")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_set_uses_hidden_prompt_and_status_never_prints_token(self):
        output = io.StringIO()
        with patch.object(oauth, "TOKEN_PATH", self.path), patch("sys.argv", ["oauth", "set"]), patch("sys.stdin.isatty", return_value=True), patch.object(oauth.getpass, "getpass", return_value="secret-token"), contextlib.redirect_stdout(output):
            self.assertEqual(oauth.main(), 0)
        with patch.object(oauth, "TOKEN_PATH", self.path), patch("sys.argv", ["oauth", "status"]), contextlib.redirect_stdout(output):
            self.assertEqual(oauth.main(), 0)
        self.assertEqual(self.path.read_text(), "secret-token")
        self.assertNotIn("secret-token", output.getvalue())

    def test_reset_and_use_env_commands(self):
        with patch.object(oauth, "TOKEN_PATH", self.path), patch.dict(os.environ, {"YOUTUBE_REFRESH_TOKEN": "old"}), contextlib.redirect_stdout(io.StringIO()):
            with patch("sys.argv", ["oauth", "reset"]):
                self.assertEqual(oauth.main(), 0)
            self.assertEqual(oauth.effective_token(), "")
            with patch("sys.argv", ["oauth", "use-env"]):
                self.assertEqual(oauth.main(), 0)
            self.assertEqual(oauth.effective_token(), "old")

    def test_entrypoint_passes_override_to_lavalink(self):
        spec = importlib.util.spec_from_file_location("flash105_entrypoint", Path(__file__).parents[1] / "docker" / "entrypoint.py")
        entrypoint = importlib.util.module_from_spec(spec)
        import sys
        with patch.dict(sys.modules, {spec.name: entrypoint}):
            spec.loader.exec_module(entrypoint)
        with patch.dict(os.environ, {"YOUTUBE_REFRESH_TOKEN": "stale"}), patch.object(entrypoint, "effective_token", return_value="replacement"), patch.object(entrypoint, "PID_DIR", Path(self.directory.name)), patch.object(entrypoint.signal, "signal"), patch.object(entrypoint, "log_oauth_status"), patch.object(entrypoint, "start_process") as start, patch.object(entrypoint, "stop_processes"):
            start.return_value.poll.return_value = 1
            self.assertEqual(entrypoint.main(), 1)
            self.assertEqual(os.environ["YOUTUBE_REFRESH_TOKEN"], "replacement")
            self.assertEqual(start.call_args_list[1].args[0].name, "lavalink")


if __name__ == "__main__":
    unittest.main()
