"""Password-related CLI operations."""

from getpass import getpass

from core.manager import VaultManager
from ui.display import display_entries
from ui.prompts import ask_yes_no


def prompt_password_length(default: int = 20) -> int | None:
    """Ask for a password length and validate numeric input."""

    length_text = input(f"Password length [{default}]: ").strip()

    if not length_text:
        return default

    if not length_text.isdigit():
        print("\nPlease enter a valid number.\n")
        return None

    return int(length_text)


def select_entry(manager: VaultManager, action: str):
    """Allow the user to select an entry by its displayed number."""

    entries = manager.list_passwords()

    if not entries:
        print("\nNo password entries found.\n")
        return None

    display_entries(
        entries,
        reveal_passwords=False,
    )

    selection = input(f"\nSelect the entry number to {action}: ").strip()

    if not selection.isdigit():
        print("\nPlease enter a valid entry number.\n")
        return None

    index = int(selection) - 1

    if index < 0 or index >= len(entries):
        print("\nEntry number is out of range.\n")
        return None

    return entries[index]


def add_password(manager: VaultManager) -> None:
    """Add a new password entry and save the vault."""

    print("\n=== Add Password ===")

    title = input("Title: ").strip()
    website = input("Website: ").strip()
    username = input("Username: ").strip()

    if not title and not website:
        print("\nA title or website is required.\n")
        return

    if ask_yes_no("Generate a secure password? (y/n): "):
        length = prompt_password_length()

        if length is None:
            return

        try:
            password = manager.generate_password(length)
        except ValueError as error:
            print(f"\n{error}\n")
            return

        print(f"\nGenerated password: {password}")

    else:
        password = getpass("Password: ")
        confirmation = getpass("Confirm password: ")

        if password != confirmation:
            print("\nPasswords do not match.\n")
            return

        if not password:
            print("\nPassword cannot be empty.\n")
            return

    notes = input("Notes (optional): ").strip()

    favorite = ask_yes_no("Mark as favorite? (y/n): ")

    try:
        entry = manager.add_password(
            title=title,
            website=website,
            username=username,
            password=password,
            notes=notes,
            favorite=favorite,
        )
    except Exception as error:
        print(f"\nUnable to save entry: {error}\n")
        return

    print(f"\nSaved entry: {entry.title}\n")


def view_passwords(manager: VaultManager) -> None:
    """Display all stored password entries."""

    reveal = ask_yes_no("\nReveal passwords? (y/n): ")

    display_entries(
        manager.list_passwords(),
        reveal_passwords=reveal,
    )


def search_passwords(manager: VaultManager) -> None:
    """Search password entries."""

    query = input("\nSearch: ").strip()

    if not query:
        print("\nSearch cannot be empty.\n")
        return

    entries = manager.search_passwords(query)

    display_entries(
        entries,
        reveal_passwords=False,
    )


def update_password(manager: VaultManager) -> None:
    """Update an existing password entry."""

    entry = select_entry(manager, "update")

    if entry is None:
        return

    print("\nPress Enter to keep the current value.")

    title = input(f"Title [{entry.title}]: ").strip()

    website = input(f"Website [{entry.website}]: ").strip()

    username = input(f"Username [{entry.username}]: ").strip()

    notes = input(f"Notes [{entry.notes}]: ").strip()

    password = None

    if ask_yes_no("Change password? (y/n): "):
        if ask_yes_no("Generate a secure password? (y/n): "):
            length = prompt_password_length()

            if length is None:
                return

            try:
                password = manager.generate_password(length)
            except ValueError as error:
                print(f"\n{error}\n")
                return

            print(f"\nGenerated password: {password}")

        else:
            password = getpass("New password: ")
            confirmation = getpass("Confirm new password: ")

            if password != confirmation:
                print("\nPasswords do not match.\n")
                return

            if not password:
                print("\nPassword cannot be empty.\n")
                return

    favorite_answer = (
        input(f"Favorite " f"({'yes' if entry.favorite else 'no'}) " "[y/n/keep]: ")
        .strip()
        .lower()
    )

    favorite = None

    if favorite_answer in {"y", "yes"}:
        favorite = True

    elif favorite_answer in {"n", "no"}:
        favorite = False

    elif favorite_answer not in {"", "keep", "k"}:
        print("\nPlease enter y, n, or keep.\n")
        return

    try:
        manager.update_password(
            entry.id,
            title=title or None,
            website=website or None,
            username=username or None,
            password=password,
            notes=notes or None,
            favorite=favorite,
        )
    except Exception as error:
        print(f"\nUnable to update entry: {error}\n")
        return

    print("\nEntry updated successfully.\n")


def delete_password(manager: VaultManager) -> None:
    """Delete an existing password entry."""

    entry = select_entry(manager, "delete")

    if entry is None:
        return

    print(f"\nSelected entry: {entry.title}")

    if not ask_yes_no("Delete this entry permanently? (y/n): "):
        print("\nDeletion cancelled.\n")
        return

    try:
        manager.delete_password(entry.id)
    except Exception as error:
        print(f"\nUnable to delete entry: {error}\n")
        return

    print("\nEntry deleted successfully.\n")


def generate_password_menu(
    manager: VaultManager,
) -> None:
    """Generate a standalone secure password."""

    length = prompt_password_length()

    if length is None:
        return

    try:
        password = manager.generate_password(length)
    except ValueError as error:
        print(f"\n{error}\n")
        return

    print(f"\nGenerated password:\n{password}\n")


def change_master_password(
    manager: VaultManager,
) -> None:
    """Change the vault master password."""

    print("\n=== Change Master Password ===")

    password = getpass("New master password: ")
    confirmation = getpass("Confirm new master password: ")

    if password != confirmation:
        print("\nPasswords do not match.\n")
        return

    try:
        manager.change_master_password(password)
    except Exception as error:
        print(f"\nUnable to change master password: " f"{error}\n")
        return

    print("\nMaster password changed successfully.\n")
