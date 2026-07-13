import json

from core.exceptions import EntryNotFoundError
from core.models import PasswordEntry, utc_now


class Vault:
    """Represents the decrypted password vault in memory."""

    def __init__(self, passwords: list[PasswordEntry] | None = None):
        self.passwords = passwords or []

    def add_entry(
        self,
        title: str,
        website: str,
        username: str,
        password: str,
        notes: str = "",
        favorite: bool = False,
    ) -> PasswordEntry:
        entry = PasswordEntry(
            title=title.strip() or website.strip() or "Untitled",
            website=website.strip(),
            username=username.strip(),
            password=password,
            notes=notes.strip(),
            favorite=favorite,
        )

        self.passwords.append(entry)
        return entry

    def get_entry(self, entry_id: str) -> PasswordEntry:
        for entry in self.passwords:
            if entry.id == entry_id:
                return entry

        raise EntryNotFoundError("Password entry not found.")

    def update_entry(self, entry_id: str, **changes) -> PasswordEntry:
        entry = self.get_entry(entry_id)

        allowed_fields = {
            "title",
            "website",
            "username",
            "password",
            "notes",
            "favorite",
        }

        for field_name, value in changes.items():
            if field_name in allowed_fields and value is not None:
                setattr(entry, field_name, value)

        entry.updated_at = utc_now()
        return entry

    def delete_entry(self, entry_id: str) -> None:
        entry = self.get_entry(entry_id)
        self.passwords.remove(entry)

    def search(self, query: str) -> list[PasswordEntry]:
        query = query.strip().lower()

        if not query:
            return self.list_entries()

        return [
            entry
            for entry in self.passwords
            if query in entry.title.lower()
            or query in entry.website.lower()
            or query in entry.username.lower()
            or query in entry.notes.lower()
        ]

    def list_entries(self) -> list[PasswordEntry]:
        return sorted(
            self.passwords,
            key=lambda entry: (
                not entry.favorite,
                entry.title.lower(),
            ),
        )

    def count(self) -> int:
        return len(self.passwords)

    def is_empty(self) -> bool:
        return not self.passwords

    def to_json(self) -> str:
        return json.dumps(
            {
                "passwords": [
                    entry.to_dict()
                    for entry in self.passwords
                ]
            },
            indent=4,
        )

    @classmethod
    def from_json(cls, json_data: str) -> "Vault":
        data = json.loads(json_data)

        passwords = [
            PasswordEntry.from_dict(item)
            for item in data.get("passwords", [])
        ]

        return cls(passwords=passwords)
