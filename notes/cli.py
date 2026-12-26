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
    given = parser.parse_args(args)
    store = Store(os.environ.get("NOTES_FILE", "notes.json"))
    if given.command == "add":
        note = store.add(given.text)
        out.write(f"added {note['id']}\n")
    else:
        for note in store.all():
            out.write(f"{note['id']} {note['text']}\n")
    return 0
