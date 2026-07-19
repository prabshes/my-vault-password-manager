"""Startup menu and vault access functions."""

from getpass import getpass

from core.manager import VaultManager


def create_new_vault(manager: VaultManager) -> None:
    """Create and unlock a new encrypted vault."""

    print("\n=== Create New Vault ===")

    password = getpass("Master password: ")
    confirmation = getpass("Confirm password: ")

    if password != confirmation:
        print("\nPasswords do not match.\n")
        return

    overwrite = False

    if manager.vault_exists():
        answer = input(
            "A vault already exists. Overwrite it? (y/n): "
        ).strip().lower()

        overwrite = answer in {"y", "yes"}

        if not overwrite:
            print("\nCreation cancelled.\n")
            return

    try:
        manager.create_vault(
            password,
            overwrite=overwrite,
        )
    except Exception as error:
        print(f"\nUnable to create vault: {error}\n")
        return

    print("\nVault created and unlocked successfully!\n")


def unlock_existing_vault(manager: VaultManager) -> bool:
    """Unlock an existing vault and return whether it succeeded."""

    print("\n=== Unlock Vault ===")

    if not manager.vault_exists():
        print("\nNo vault file was found.\n")
        return False

    password = getpass("Master password: ")

    try:
        manager.unlock(password)
    except Exception as error:
        print(f"\nUnable to unlock vault: {error}\n")
        return False

    print("\nVault unlocked successfully!\n")
    return True
