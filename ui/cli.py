from core.manager import VaultManager
from ui.startup import create_new_vault, unlock_existing_vault
from ui.vault_menu import vault_menu


def run() -> None:
    """Start the password manager CLI."""

    manager = VaultManager()

    while True:
        print("=" * 42)
        print("      My Vault Password Manager")
        print("=" * 42)
        print("1. Create New Vault")
        print("2. Unlock Existing Vault")
        print("3. Exit")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            create_new_vault(manager)

            if manager.is_unlocked:
                vault_menu(manager)

        elif choice == "2":
            if unlock_existing_vault(manager):
                vault_menu(manager)

        elif choice == "3":
            print("\nGoodbye!\n")
            break

        else:
            print("\nInvalid option.\n")
