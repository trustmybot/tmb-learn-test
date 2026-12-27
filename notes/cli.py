"""The commands of the app."""

import argparse
import os
import sys
from datetime import datetime

from notes.store import Store


def main(args, out=sys.stdout):
    """Run one command and return its exit code."""
    parser = argparse.ArgumentParser(prog="notes")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("text")
    commands.add_parser("list")
    since = commands.add_parser("since")
    since.add_argument("days", type=whole_days)
    given = parser.parse_args(args)
    store = Store(os.environ.get("NOTES_FILE", "notes.json"))
    if given.command == "add":
        note = store.add(given.text)
        out.write(f"added {note['id']}\n")
    elif given.command == "since":
        notes = added_within(store.all(), given.days)
        for note in notes:
            out.write(f"{describe(note)}\n")
        if not notes:
            out.write(
                f"No notes were added in the last {given.days} days, "
                "so there is nothing to show here for that time.\n"
            )
    else:
        for note in store.all():
            out.write(f"{describe(note)}\n")
    return 0


def whole_days(text):
    """Read a number of days, a whole number of 0 or more."""
    try:
        days = int(text)
    except ValueError:
        days = -1
    if days < 0:
        raise argparse.ArgumentTypeError(
            f"days must be a whole number of 0 or more, got {text!r}"
        )
    return days


def added_within(notes, days):
    """Return the notes added in the last days times 24 hours.

    A note with no date is left out, as its age is unknown.
    """
    now = datetime.now().astimezone()
    recent = []
    for note in notes:
        if "added" not in note:
            continue
        age = now - datetime.fromisoformat(note["added"]).astimezone()
        # In seconds, as a timedelta of very many days overflows.
        if age.total_seconds() <= days * 86400:
            recent.append(note)
    return recent


def describe(note):
    """Return a note's line in the list.

    The date is in local time, if the note has one.
    """
    parts = [str(note["id"])]
    if "added" in note:
        added = datetime.fromisoformat(note["added"]).astimezone()
        parts.append(added.strftime("%Y-%m-%d %H:%M"))
    parts.append(note["text"])
    return " ".join(parts)
