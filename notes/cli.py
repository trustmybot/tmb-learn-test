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
    given = parser.parse_args(args)
    store = Store(os.environ.get("NOTES_FILE", "notes.json"))
    if given.command == "add":
        note = store.add(given.text)
        out.write(f"added {note['id']}\n")
    else:
        for note in store.all():
            out.write(f"{describe(note)}\n")
    return 0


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
