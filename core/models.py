from dataclasses import dataclass, asdict


@dataclass
class PasswordEntry:
    """
    Represents one password entry inside the vault.
    """

    website: str
    username: str
    password: str

    def to_dict(self):
        """
        Convert the PasswordEntry object into a dictionary.
        """
        return asdict(self)
