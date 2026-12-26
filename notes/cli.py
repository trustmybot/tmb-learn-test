"""The commands of the app."""

import argparse
import os
import sys

from notes.store import Store


def main(args, out=sys.stdout):
    """Run one command and return its exit code."""
    parser = argparse.ArgumentParser(prog="notes")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add")
    add.add_argument("text")
    commands.add_parser("list")
    commands.add_parser("backup")
    given = parser.parse_args(args)
    store = Store(os.environ.get("NOTES_FILE", "notes.json"))
    if given.command == "add":
        note = store.add(given.text)
        out.write(f"added {note['id']}\n")
    elif given.command == "backup":
        try:
            copy = store.backup()
        except FileNotFoundError:
            sys.stderr.write(f"no notes file to back up at {store.path}\n")
            return 1
        except FileExistsError as error:
            sys.stderr.write(
                f"{error.filename} already exists, not overwritten; "
                "try again in a second\n"
            )
            return 1
        out.write(f"backed up to {copy}\n")
    else:
        for note in store.all():
            out.write(f"{note['id']} {note['text']}\n")
    return 0
