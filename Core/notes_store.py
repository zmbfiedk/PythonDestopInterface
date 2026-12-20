from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import List, Optional
from uuid import uuid4

from Core.app_paths import get_data_directory


@dataclass(frozen=True)
class Note:
    id: str
    title: str
    content: str


class NotesStore:
    """Read and write notes in the application's local JSON file."""

    def __init__(self, path: Optional[Path] = None):
        self.path = (
            Path(path)
            if path is not None
            else get_data_directory() / "Notes.json"
        )

    def load_notes(self) -> List[Note]:
        try:
            serialized_notes = self.path.read_text(encoding="utf-8")
        except FileNotFoundError:
            return []

        if not serialized_notes.strip():
            return []

        try:
            records = json.loads(serialized_notes)
        except json.JSONDecodeError as error:
            raise ValueError(f"Notes file contains invalid JSON: {error.msg}") from error

        if not isinstance(records, list):
            raise ValueError("Notes file must contain a list of notes.")

        notes = []
        seen_ids = set()
        for index, record in enumerate(records, start=1):
            if not isinstance(record, dict):
                raise ValueError(f"Note {index} must be a JSON object.")

            note_id = record.get("id")
            title = record.get("title")
            content = record.get("content")
            if not all(isinstance(value, str) and value for value in (note_id, title)):
                raise ValueError(f"Note {index} must have a non-empty id and title.")
            if not isinstance(content, str):
                raise ValueError(f"Note {index} content must be text.")
            if note_id in seen_ids:
                raise ValueError(f"Duplicate note id in notes file: {note_id}")

            seen_ids.add(note_id)
            notes.append(Note(note_id, title, content))
        return notes

    def save_note(
        self,
        note_id: Optional[str],
        title: str,
        content: str,
    ) -> Note:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("A note title is required.")
        if not isinstance(content, str):
            raise ValueError("Note content must be text.")
        if note_id is not None and (not isinstance(note_id, str) or not note_id):
            raise ValueError("Note id must be non-empty text.")

        title = title.strip()
        notes = self.load_notes()
        saved_note = Note(
            note_id if note_id is not None else uuid4().hex,
            title,
            content,
        )
        for index, note in enumerate(notes):
            if note.id == saved_note.id:
                notes[index] = saved_note
                break
        else:
            notes.append(saved_note)

        self._write_notes(notes)
        return saved_note

    def delete_note(self, note_id: str) -> bool:
        if not isinstance(note_id, str) or not note_id:
            raise ValueError("Note id must be non-empty text.")

        notes = self.load_notes()
        remaining_notes = [note for note in notes if note.id != note_id]
        if len(remaining_notes) == len(notes):
            return False
        self._write_notes(remaining_notes)
        return True

    def _write_notes(self, notes: List[Note]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        serialized_notes = json.dumps(
            [asdict(note) for note in notes],
            ensure_ascii=False,
            indent=2,
        )
        self.path.write_text(serialized_notes + "\n", encoding="utf-8")
