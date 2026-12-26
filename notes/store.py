"""Keep the notes in a JSON file."""

import json
from datetime import datetime
from pathlib import Path

BACKUP_NAME = "{stem}-{time:%Y-%m-%d-%H%M%S}{suffix}"


class Store:
    """The notes, oldest first."""

    def __init__(self, path):
        """Open the notes kept at a path."""
        self.path = Path(path)

    def all(self):
        """Return every note."""
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text())

    def add(self, text):
        """Add a note and return it."""
        notes = self.all()
        note = {"id": len(notes) + 1, "text": text}
        self.path.write_text(json.dumps([*notes, note]))
        return note

    def backup(self):
        """Copy the notes file beside itself and return the copy's path.

        Raise FileNotFoundError with no notes file, and FileExistsError
        rather than overwrite an earlier copy.
        """
        data = self.path.read_bytes()
        name = BACKUP_NAME.format(
            stem=self.path.stem,
            time=datetime.now().astimezone(),
            suffix=self.path.suffix,
        )
        target = self.path.with_name(name)
        with target.open("xb") as copy:
            copy.write(data)
        return target
