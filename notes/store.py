"""Keep the notes in a JSON file."""

import json
from datetime import datetime
from pathlib import Path


class Store:
    """The notes, oldest first."""

    def __init__(self, path):
        """Open the notes kept at a path."""
        self.path = Path(path)

    def all(self):
        """Return every note."""
        if not self.path.exists():
            return []
        text = self.path.read_text()
        return json.loads(text) if text.strip() else []

    def add(self, text):
        """Add a note and return it."""
        notes = self.all()
        added = datetime.now().astimezone().isoformat(timespec="seconds")
        note = {"id": len(notes) + 1, "text": text, "added": added}
        self.path.write_text(json.dumps([*notes, note]))
        return note
