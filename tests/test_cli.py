"""Tests of the commands."""

import io
import os
import tempfile
import unittest
from unittest import mock

from notes.cli import main


class CliTest(unittest.TestCase):
    """Run the commands on a file of their own."""

    def setUp(self):
        """Point the app at an empty folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = os.path.join(folder.name, "notes.json")
        env = mock.patch.dict(os.environ, {"NOTES_FILE": path})
        env.start()
        self.addCleanup(env.stop)

    def run_app(self, *args):
        """Run one command and return what it wrote."""
        out = io.StringIO()
        self.assertEqual(main(list(args), out), 0)
        return out.getvalue()

    def test_a_note_added_is_listed(self):
        """An added note shows in the list."""
        self.assertEqual(self.run_app("add", "buy milk"), "added 1\n")
        self.assertEqual(self.run_app("list"), "1 buy milk\n")


if __name__ == "__main__":
    unittest.main()
