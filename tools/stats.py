"""Print statistics on the notes."""

import os
import re
import sys
from collections import Counter
from pathlib import Path

# Run by path, only tools/ is on sys.path: add the project root for `notes`.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from notes.store import Store  # noqa: E402


def main(out=sys.stdout):
    """Print the note count, the word count and the three most used words."""
    notes = Store(os.environ.get("NOTES_FILE", "notes.json")).all()
    words = Counter(
        word
        for note in notes
        for word in re.findall(r"(?:[^\W_]|')+", note["text"].lower())
    )
    out.write(f"notes: {len(notes)}\n")
    out.write(f"words: {sum(words.values())}\n")
    for word, count in words.most_common(3):
        out.write(f"{word}: {count}\n")


if __name__ == "__main__":
    main()
