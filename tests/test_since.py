"""Tests of the since command."""

import io
import json
import os
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from notes.cli import main


def ago(offset=0, **age):
    """Return the time that long ago, written with a UTC offset in hours."""
    zone = timezone(timedelta(hours=offset))
    return (datetime.now(zone) - timedelta(**age)).isoformat()


def nothing(days):
    """Return the output when no note matches."""
    return (
        f"No notes were added in the last {days} days, so there is "
        "nothing to show here for that time.\n"
    )


class SinceTest(unittest.TestCase):
    """Run since on a file of its own."""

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

    def save(self, *added):
        """Save one note per time, None for a note with no date."""
        notes = []
        for number, when in enumerate(added, 1):
            note = {"id": number, "text": f"note {number}"}
            if when is not None:
                note["added"] = when
            notes.append(note)
        self.path.write_text(json.dumps(notes))

    def run_app(self, *args):
        """Run one command and return what it wrote."""
        out = io.StringIO()
        self.assertEqual(main(list(args), out), 0)
        return out.getvalue()

    def shown(self, days):
        """Return the numbers of the notes that since shows."""
        lines = self.run_app("since", str(days)).splitlines()
        return [int(line.split()[0]) for line in lines]

    def test_recent_notes_are_listed_as_list_does_and_others_left_out(self):
        """Old and undated notes are left out, the rest keep their lines."""
        self.save(ago(hours=1), ago(days=3), None, ago(minutes=1))
        lines = self.run_app("list").splitlines(keepends=True)
        self.assertEqual(self.run_app("since", "2"), lines[0] + lines[3])

    def test_the_limit_is_days_times_24_hours(self):
        """A note just inside the limit is listed, just outside is not."""
        self.save(ago(days=2, minutes=1), ago(days=2, minutes=-1))
        self.assertEqual(self.shown(2), [2])

    def test_another_offset_is_judged_by_the_instant(self):
        """The clock time of another zone does not change a note's age."""
        self.save(ago(offset=-12, hours=23), ago(offset=14, hours=25))
        self.assertEqual(self.shown(1), [1])

    def test_no_match_prints_the_sentence(self):
        """Old and undated notes alone give the exact sentence."""
        self.save(ago(days=3), None)
        for days in ("0", "1", "2"):
            self.assertEqual(self.run_app("since", days), nothing(days))

    def test_a_missing_or_empty_file_prints_the_sentence(self):
        """No file, an empty file and an empty list have no notes."""
        self.assertEqual(self.run_app("since", "7"), nothing(7))
        for text in ("", "[]"):
            self.path.write_text(text)
            self.assertEqual(self.run_app("since", "7"), nothing(7))

    def test_a_very_large_number_of_days_does_not_crash(self):
        """Days past what a timedelta holds list every dated note."""
        self.save(ago(days=4000), None)
        for days in (10**6, 10**9, 10**400):
            self.assertEqual(self.shown(days), [1])

    def test_a_negative_or_non_number_is_a_usage_error(self):
        """Argparse refuses it and says what days must be."""
        for days in ("-1", "1.5", "week", ""):
            with self.subTest(days=days):
                with mock.patch("sys.stderr", new_callable=io.StringIO) as err:
                    with self.assertRaises(SystemExit) as stop:
                        main(["since", days], io.StringIO())
                self.assertEqual(stop.exception.code, 2)
                self.assertIn("usage: notes since", err.getvalue())
                self.assertIn("whole number of 0 or more", err.getvalue())


if __name__ == "__main__":
    unittest.main()
