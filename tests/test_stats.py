"""Tests of the statistics script."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "tools" / "stats.py"


class StatsTest(unittest.TestCase):
    """Run the script on a file of its own."""

    def setUp(self):
        """Make an empty folder."""
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.path = os.path.join(self.folder, "notes.json")

    def run_script(self):
        """Run the script and return what it wrote."""
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            cwd=self.folder,
            env={**os.environ, "NOTES_FILE": self.path},
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def write_notes(self, *texts):
        """Write notes holding these texts."""
        notes = [{"id": i, "text": text} for i, text in enumerate(texts, 1)]
        Path(self.path).write_text(json.dumps(notes))

    def test_counts_and_top_three_ignoring_case(self):
        """Words are compared without case, ties in first-appearance order."""
        self.write_notes("Tea tea don't", "TEA, milk; Don't eggs", "milk 2")
        self.assertEqual(
            self.run_script(),
            "notes: 3\nwords: 9\ntea: 3\ndon't: 2\nmilk: 2\n",
        )

    def test_fewer_than_three_words(self):
        """Only the words there are get printed."""
        self.write_notes("milk_milk")
        self.assertEqual(self.run_script(), "notes: 1\nwords: 2\nmilk: 2\n")

    def test_no_notes_file(self):
        """A missing file counts as no notes."""
        self.assertEqual(self.run_script(), "notes: 0\nwords: 0\n")


if __name__ == "__main__":
    unittest.main()
