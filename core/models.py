from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from uuid import uuid4


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class PasswordEntry:
    title: str
    website: str
    username: str
    password: str

    notes: str = ""
    favorite: bool = False

    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=utc_now)
    updated_at: str = field(default_factory=utc_now)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        website = data.get("website", "")

        return cls(
            id=data.get("id", str(uuid4())),
            title=data.get("title", website or "Untitled"),
            website=website,
            username=data.get("username", ""),
            password=data.get("password", ""),
            notes=data.get("notes", ""),
            favorite=data.get("favorite", False),
            created_at=data.get("created_at", utc_now()),
            updated_at=data.get("updated_at", utc_now()),
        )
