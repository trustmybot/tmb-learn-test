"""Tests of the commands."""

import io
import json
import os
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from notes.cli import main


class CliTest(unittest.TestCase):
    """Run the commands on a file of their own."""

    def setUp(self):
        """Point the app at an empty folder, two hours ahead of UTC."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name, "notes.json")
        env = mock.patch.dict(
            os.environ, {"NOTES_FILE": str(self.path), "TZ": "UTC-02"}
        )
        self.addCleanup(time.tzset)
        env.start()
        self.addCleanup(env.stop)
        time.tzset()

    def run_app(self, *args):
        """Run one command and return what it wrote."""
        out = io.StringIO()
        self.assertEqual(main(list(args), out), 0)
        return out.getvalue()

    def test_a_note_added_is_listed(self):
        """An added note shows in the list."""
        self.assertEqual(self.run_app("add", "buy milk"), "added 1\n")
        self.assertRegex(
            self.run_app("list"),
            r"^1 \d{4}-\d\d-\d\d \d\d:\d\d buy milk\n$",
        )

    def test_an_added_note_keeps_its_time_and_offset(self):
        """The saved note holds when it was added, with the UTC offset."""
        before = datetime.now().astimezone().replace(microsecond=0)
        self.run_app("add", "buy milk")
        [note] = json.loads(self.path.read_text())
        added = datetime.fromisoformat(note["added"])
        self.assertEqual(added.utcoffset().total_seconds(), 7200)
        self.assertTrue(before <= added <= datetime.now().astimezone())

    def test_a_date_is_listed_in_local_time(self):
        """A date saved in another zone shows in the reader's zone."""
        note = {
            "id": 1,
            "text": "buy milk",
            "added": "2026-03-04T23:30:59-05:00",
        }
        self.path.write_text(json.dumps([note]))
        self.assertEqual(self.run_app("list"), "1 2026-03-05 06:30 buy milk\n")

    def test_old_notes_still_list_and_stay_unchanged_after_an_add(self):
        """A file without dates lists, and adding keeps its notes as is."""
        old = {"id": 1, "text": "buy milk"}
        self.path.write_text(json.dumps([old]))
        self.assertEqual(self.run_app("list"), "1 buy milk\n")
        self.run_app("add", "buy eggs")
        self.assertEqual(json.loads(self.path.read_text())[0], old)
        self.assertRegex(
            self.run_app("list"),
            r"^1 buy milk\n2 \d{4}-\d\d-\d\d \d\d:\d\d buy eggs\n$",
        )


if __name__ == "__main__":
    unittest.main()
