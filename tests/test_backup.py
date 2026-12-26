"""Tests of the backup command."""

import contextlib
import io
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from notes.cli import main

NOW = datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
CONTENT = b'[{"id": 1,  "text": "caf\\u00e9"}]\r\n\xff'


class BackupTest(unittest.TestCase):
    """Back up a notes file in a folder of its own, at a fixed time."""

    def setUp(self):
        """Point the app at an empty folder and stop the clock."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.notes = self.folder / "my.notes.json"
        self.copy = self.folder / "my.notes-2026-01-02-030405.json"
        env = mock.patch.dict(os.environ, {"NOTES_FILE": str(self.notes)})
        env.start()
        self.addCleanup(env.stop)
        clock = mock.patch("notes.store.datetime")
        clock.start().now.return_value.astimezone.return_value = NOW
        self.addCleanup(clock.stop)

    def backup(self):
        """Run the command and return its code, output and errors."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err):
            code = main(["backup"], out)
        return code, out.getvalue(), err.getvalue()

    def test_copies_the_bytes_under_a_dated_name(self):
        """The copy is byte for byte, and its path is printed."""
        self.notes.write_bytes(CONTENT)
        self.assertEqual(
            self.backup(), (0, f"backed up to {self.copy}\n", "")
        )
        self.assertEqual(self.copy.read_bytes(), CONTENT)
        self.assertEqual(self.notes.read_bytes(), CONTENT)

    def test_no_notes_file_creates_nothing(self):
        """With nothing to copy, the path is named on stderr."""
        code, out, err = self.backup()
        self.assertEqual((code, out), (1, ""))
        self.assertIn(str(self.notes), err)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_an_existing_copy_is_kept(self):
        """A copy of the same name is never overwritten."""
        self.notes.write_bytes(CONTENT)
        self.copy.write_bytes(b"earlier")
        code, out, err = self.backup()
        self.assertEqual((code, out), (1, ""))
        self.assertIn(str(self.copy), err)
        self.assertEqual(self.copy.read_bytes(), b"earlier")


if __name__ == "__main__":
    unittest.main()
