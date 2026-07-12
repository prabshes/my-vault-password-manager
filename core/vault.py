import json

from core.models import PasswordEntry


class Vault:
    """
    Represents the password vault.
    """

    def __init__(self):
        self.passwords = []

    def add_entry(self, website, username, password):
        """
        Add a new password entry.
        """
        entry = PasswordEntry(
            website=website,
            username=username,
            password=password
        )

        self.passwords.append(entry)

    def list_entries(self):
        """
        Return all password entries.
        """
        return self.passwords

    def to_json(self):
        """
        Convert the vault into JSON.
        """
        return json.dumps(
            {
                "passwords": [
                    entry.to_dict()
                    for entry in self.passwords
                ]
            },
            indent=4
        )

    @classmethod
    def from_json(cls, json_data):
        """
        Create a Vault object from JSON.
        """
        data = json.loads(json_data)

        vault = cls()

        for item in data.get("passwords", []):
            vault.passwords.append(
                PasswordEntry(**item)
            )

        return vault
