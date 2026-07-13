#from getpass import getpass
#
#from core.manager import VaultManager
#
#
#def display_entries(entries) -> None:
#    if not entries:
#        print("\nNo password entries found.\n")
#        return
#
#    print()
#
#    for number, entry in enumerate(entries, start=1):
#        favorite = "★" if entry.favorite else " "
#
#        print(f"{number}. {favorite} {entry.title}")
#        print(f"   ID      : {entry.id}")
#        print(f"   Website : {entry.website}")
#        print(f"   Username: {entry.username}")
#        print(f"   Password: {entry.password}")
#
#        if entry.notes:
#            print(f"   Notes   : {entry.notes}")
#
#        print("-" * 55)
#
#
#def create_new_vault(manager: VaultManager) -> None:
#    print("\n=== Create New Vault ===")
#
#    password = getpass("Master password: ")
#    confirmation = getpass("Confirm password: ")
#
#    if password != confirmation:
#        print("\nPasswords do not match.\n")
#        return
#
#    if len(password) < 12:
#        print("\nUse a master password with at least 12 characters.\n")
#        return
#
#    overwrite = False
#
#    if manager.vault_exists():
#        answer = input(
#            "A vault already exists. Overwrite it? (yes/no): "
#        ).strip().lower()
#
#        overwrite = answer == "yes"
#
#        if not overwrite:
#            print("\nCreation cancelled.\n")
#            return
#
#    manager.create_vault(password, overwrite=overwrite)
#
#    print("\nVault created and unlocked successfully!\n")
#    vault_menu(manager)
#
#
#def unlock_existing_vault(manager: VaultManager) -> None:
#    print("\n=== Unlock Vault ===")
#
#    password = getpass("Master password: ")
#
#    try:
#        manager.unlock(password)
#    except Exception as error:
#        print(f"\nUnable to unlock vault: {error}\n")
#        return
#
#    print("\nVault unlocked successfully!\n")
#    vault_menu(manager)
#
#
#def add_password(manager: VaultManager) -> None:
#    print("\n=== Add Password ===")
#
#    title = input("Title: ")
#    website = input("Website: ")
#    username = input("Username: ")
#
#    use_generator = input(
#        "Generate a secure password? (yes/no): "
#    ).strip().lower()
#
#    if use_generator == "yes":
#        try:
#            length_text = input(
#                "Password length [20]: "
#            ).strip()
#
#            length = int(length_text) if length_text else 20
#            password = manager.generate_password(length)
#
#            print(f"\nGenerated password: {password}")
#        except ValueError as error:
#            print(f"\n{error}\n")
#            return
#    else:
#        password = getpass("Password: ")
#
#    notes = input("Notes (optional): ")
#
#    favorite = input(
#        "Mark as favorite? (yes/no): "
#    ).strip().lower() == "yes"
#
#    entry = manager.add_password(
#        title=title,
#        website=website,
#        username=username,
#        password=password,
#        notes=notes,
#        favorite=favorite,
#    )
#
#    print(f"\nSaved entry: {entry.title}\n")
#
#
#def update_password(manager: VaultManager) -> None:
#    display_entries(manager.list_passwords())
#
#    entry_id = input("\nEnter the full entry ID to update: ").strip()
#
#    try:
#        entry = manager.vault.get_entry(entry_id)
#    except Exception as error:
#        print(f"\n{error}\n")
#        return
#
#    print("Press Enter to keep the current value.")
#
#    title = input(f"Title [{entry.title}]: ").strip()
#    website = input(f"Website [{entry.website}]: ").strip()
#    username = input(f"Username [{entry.username}]: ").strip()
#    notes = input(f"Notes [{entry.notes}]: ").strip()
#
#    change_password = input(
#        "Change password? (yes/no): "
#    ).strip().lower()
#
#    password = None
#
#    if change_password == "yes":
#
#    generate_new = input(
#        "Generate a secure password? (yes/no): "
#    ).strip().lower()
#
#    if generate_new == "yes":
#
#        try:
#            length_text = input(
#                "Password length [20]: "
#            ).strip()
#
#            if length_text and not length_text.isdigit():
#                print("\nPlease enter a valid number.\n")
#                return
#
#            length = int(length_text) if length_text else 20
#
#            password = manager.generate_password(length)
#
#            print(f"\nGenerated password: {password}")
#
#        except ValueError as error:
#            print(f"\n{error}\n")
#            return
#
#    else:
#
#        password = getpass("New password: ")
#
#        confirmation = getpass("Confirm new password: ")
#
#        if password != confirmation:
#            print("\nPasswords do not match.\n")
#            return
#    favorite_answer = input(
#        f"Favorite ({'yes' if entry.favorite else 'no'}) "
#        "[yes/no/keep]: "
#    ).strip().lower()
#
#    favorite = None
#
#    if favorite_answer == "yes":
#        favorite = True
#    elif favorite_answer == "no":
#        favorite = False
#
#    manager.update_password(
#        entry_id,
#        title=title or None,
#        website=website or None,
#        username=username or None,
#        password=password,
#        notes=notes or None,
#        favorite=favorite,
#    )
#
#    print("\nEntry updated successfully.\n")
#
#
#def delete_password(manager: VaultManager) -> None:
#    display_entries(manager.list_passwords())
#
#    entry_id = input("\nEnter the full entry ID to delete: ").strip()
#
#    confirmation = input(
#        "Delete this entry permanently? (yes/no): "
#    ).strip().lower()
#
#    if confirmation != "yes":
#        print("\nDeletion cancelled.\n")
#        return
#
#    try:
#        manager.delete_password(entry_id)
#        print("\nEntry deleted successfully.\n")
#    except Exception as error:
#        print(f"\n{error}\n")
#
#
#def search_passwords(manager: VaultManager) -> None:
#    query = input("\nSearch: ")
#    display_entries(manager.search_passwords(query))
#
#
#def generate_password_menu(manager: VaultManager) -> None:
#    try:
#        length_text = input("Password length [20]: ").strip()
#        length = int(length_text) if length_text else 20
#
#        password = manager.generate_password(length)
#
#        print(f"\nGenerated password:\n{password}\n")
#    except ValueError as error:
#        print(f"\n{error}\n")
#
#
#def change_master_password(manager: VaultManager) -> None:
#    print("\n=== Change Master Password ===")
#
#    password = getpass("New master password: ")
#    confirmation = getpass("Confirm new master password: ")
#
#    if password != confirmation:
#        print("\nPasswords do not match.\n")
#        return
#
#    if len(password) < 12:
#        print("\nUse at least 12 characters.\n")
#        return
#
#    manager.change_master_password(password)
#
#    print("\nMaster password changed successfully.\n")
#
#
#def vault_menu(manager: VaultManager) -> None:
#    while manager.is_unlocked:
#        print("=" * 42)
#        print("               Vault Menu")
#        print("=" * 42)
#        print("1. Add Password")
#        print("2. View Passwords")
#        print("3. Search Passwords")
#        print("4. Update Password")
#        print("5. Delete Password")
#        print("6. Generate Password")
#        print("7. Change Master Password")
#        print("8. Save Vault")
#        print("9. Lock Vault")
#        print("0. Exit")
#
#        choice = input("\nSelect option: ").strip()
#
#        if choice == "1":
#            add_password(manager)
#
#        elif choice == "2":
#            display_entries(manager.list_passwords())
#
#        elif choice == "3":
#            search_passwords(manager)
#
#        elif choice == "4":
#            update_password(manager)
#
#        elif choice == "5":
#            delete_password(manager)
#
#        elif choice == "6":
#            generate_password_menu(manager)
#
#        elif choice == "7":
#            change_master_password(manager)
#
#        elif choice == "8":
#            manager.save()
#            print("\nVault saved successfully.\n")
#
#        elif choice == "9":
#            manager.lock()
#            print("\nVault locked.\n")
#
#        elif choice == "0":
#            manager.save()
#            manager.lock()
#            print("\nVault saved and locked. Goodbye!\n")
#            raise SystemExit
#
#        else:
#            print("\nInvalid option.\n")
#
#
#def run() -> None:
#    manager = VaultManager()
#
#    while True:
#        print("=" * 42)
#        print("      My Vault Password Manager")
#        print("=" * 42)
#        print("1. Create New Vault")
#        print("2. Unlock Existing Vault")
#        print("3. Exit")
#
#        choice = input("\nSelect option: ").strip()
#
#        if choice == "1":
#            create_new_vault(manager)
#
#        elif choice == "2":
#            unlock_existing_vault(manager)
#
#        elif choice == "3":
#            print("\nGoodbye!\n")
#            break
#
#        else:
#            print("\nInvalid option.\n")




#######################################New####################################################

from getpass import getpass

from core.manager import VaultManager


def display_entries(entries, reveal_passwords: bool = True) -> None:
    """
    Display password entries in a readable numbered list.
    """

    if not entries:
        print("\nNo password entries found.\n")
        return

    print()

    for number, entry in enumerate(entries, start=1):
        favorite = "★" if entry.favorite else " "

        print(f"{number}. {favorite} {entry.title}")
        print(f"   ID      : {entry.id}")
        print(f"   Website : {entry.website}")
        print(f"   Username: {entry.username}")

        if reveal_passwords:
            print(f"   Password: {entry.password}")
        else:
            print("   Password: ************")

        if entry.notes:
            print(f"   Notes   : {entry.notes}")

        print("-" * 55)


def select_entry(manager: VaultManager, action: str):
    """
    Let the user select an entry by number instead of copying a UUID.
    """

    entries = manager.list_passwords()

    if not entries:
        print("\nNo password entries found.\n")
        return None

    display_entries(entries, reveal_passwords=False)

    selection = input(
        f"\nSelect the entry number to {action}: "
    ).strip()

    if not selection.isdigit():
        print("\nPlease enter a valid entry number.\n")
        return None

    index = int(selection) - 1

    if index < 0 or index >= len(entries):
        print("\nEntry number is out of range.\n")
        return None

    return entries[index]


def create_new_vault(manager: VaultManager) -> None:
    """
    Create and unlock a new encrypted vault.
    """

    print("\n=== Create New Vault ===")

    password = getpass("Master password: ")
    confirmation = getpass("Confirm password: ")

    if password != confirmation:
        print("\nPasswords do not match.\n")
        return

    if len(password) < 12:
        print(
            "\nUse a master password with at least "
            "12 characters.\n"
        )
        return

    overwrite = False

    if manager.vault_exists():
        answer = input(
            "A vault already exists. Overwrite it? (yes/no): "
        ).strip().lower()

        overwrite = answer == "yes"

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

    vault_menu(manager)


def unlock_existing_vault(manager: VaultManager) -> None:
    """
    Unlock an existing encrypted vault.
    """

    print("\n=== Unlock Vault ===")

    if not manager.vault_exists():
        print("\nNo vault file was found.\n")
        return

    password = getpass("Master password: ")

    try:
        manager.unlock(password)
    except Exception as error:
        print(f"\nUnable to unlock vault: {error}\n")
        return

    print("\nVault unlocked successfully!\n")

    vault_menu(manager)


def add_password(manager: VaultManager) -> None:
    """
    Add a new password entry and save the vault.
    """

    print("\n=== Add Password ===")

    title = input("Title: ").strip()
    website = input("Website: ").strip()
    username = input("Username: ").strip()

    if not title and not website:
        print("\nA title or website is required.\n")
        return

    use_generator = input(
        "Generate a secure password? (yes/no): "
    ).strip().lower()

    if use_generator == "yes":
        try:
            length_text = input(
                "Password length [20]: "
            ).strip()

            if length_text and not length_text.isdigit():
                print("\nPlease enter a valid number.\n")
                return

            length = int(length_text) if length_text else 20

            password = manager.generate_password(length)

            print(f"\nGenerated password: {password}")

        except ValueError as error:
            print(f"\n{error}\n")
            return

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

    favorite = input(
        "Mark as favorite? (yes/no): "
    ).strip().lower() == "yes"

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
    """
    Display all stored password entries.
    """

    reveal = input(
        "\nReveal passwords? (yes/no): "
    ).strip().lower() == "yes"

    display_entries(
        manager.list_passwords(),
        reveal_passwords=reveal,
    )


def search_passwords(manager: VaultManager) -> None:
    """
    Search password entries.
    """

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
    """
    Update an existing password entry.
    """

    entry = select_entry(manager, "update")

    if entry is None:
        return

    print("\nPress Enter to keep the current value.")

    title = input(
        f"Title [{entry.title}]: "
    ).strip()

    website = input(
        f"Website [{entry.website}]: "
    ).strip()

    username = input(
        f"Username [{entry.username}]: "
    ).strip()

    notes = input(
        f"Notes [{entry.notes}]: "
    ).strip()

    change_password = input(
        "Change password? (yes/no): "
    ).strip().lower()

    password = None

    if change_password == "yes":
        generate_new = input(
            "Generate a secure password? (yes/no): "
        ).strip().lower()

        if generate_new == "yes":
            try:
                length_text = input(
                    "Password length [20]: "
                ).strip()

                if length_text and not length_text.isdigit():
                    print("\nPlease enter a valid number.\n")
                    return

                length = (
                    int(length_text)
                    if length_text
                    else 20
                )

                password = manager.generate_password(length)

                print(
                    f"\nGenerated password: {password}"
                )

            except ValueError as error:
                print(f"\n{error}\n")
                return

        else:
            password = getpass("New password: ")
            confirmation = getpass(
                "Confirm new password: "
            )

            if password != confirmation:
                print("\nPasswords do not match.\n")
                return

            if not password:
                print("\nPassword cannot be empty.\n")
                return

    favorite_answer = input(
        f"Favorite "
        f"({'yes' if entry.favorite else 'no'}) "
        "[yes/no/keep]: "
    ).strip().lower()

    favorite = None

    if favorite_answer == "yes":
        favorite = True
    elif favorite_answer == "no":
        favorite = False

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
    """
    Delete an existing password entry.
    """

    entry = select_entry(manager, "delete")

    if entry is None:
        return

    print(f"\nSelected entry: {entry.title}")

    confirmation = input(
        "Delete this entry permanently? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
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
    """
    Generate a standalone secure password.
    """

    try:
        length_text = input(
            "Password length [20]: "
        ).strip()

        if length_text and not length_text.isdigit():
            print(
                "\nPlease enter a number, such as 20.\n"
            )
            return

        length = int(length_text) if length_text else 20

        password = manager.generate_password(length)

        print(f"\nGenerated password:\n{password}\n")

    except ValueError as error:
        print(f"\n{error}\n")


def change_master_password(
    manager: VaultManager,
) -> None:
    """
    Change the vault master password.
    """

    print("\n=== Change Master Password ===")

    password = getpass("New master password: ")
    confirmation = getpass(
        "Confirm new master password: "
    )

    if password != confirmation:
        print("\nPasswords do not match.\n")
        return

    if len(password) < 12:
        print("\nUse at least 12 characters.\n")
        return

    try:
        manager.change_master_password(password)
    except Exception as error:
        print(
            f"\nUnable to change master password: "
            f"{error}\n"
        )
        return

    print("\nMaster password changed successfully.\n")


def vault_menu(manager: VaultManager) -> None:
    """
    Display the unlocked-vault menu.
    """

    while manager.is_unlocked:
        print("=" * 42)
        print("               Vault Menu")
        print("=" * 42)
        print("1. Add Password")
        print("2. View Passwords")
        print("3. Search Passwords")
        print("4. Update Password")
        print("5. Delete Password")
        print("6. Generate Password")
        print("7. Change Master Password")
        print("8. Save Vault")
        print("9. Lock Vault")
        print("0. Exit")

        choice = input(
            "\nSelect option: "
        ).strip()

        if choice == "1":
            add_password(manager)

        elif choice == "2":
            view_passwords(manager)

        elif choice == "3":
            search_passwords(manager)

        elif choice == "4":
            update_password(manager)

        elif choice == "5":
            delete_password(manager)

        elif choice == "6":
            generate_password_menu(manager)

        elif choice == "7":
            change_master_password(manager)

        elif choice == "8":
            try:
                manager.save()
                print("\nVault saved successfully.\n")
            except Exception as error:
                print(
                    f"\nUnable to save vault: "
                    f"{error}\n"
                )

        elif choice == "9":
            manager.lock()
            print("\nVault locked.\n")

        elif choice == "0":
            try:
                manager.save()
            except Exception as error:
                print(
                    f"\nUnable to save vault: "
                    f"{error}\n"
                )
                continue

            manager.lock()

            print(
                "\nVault saved and locked. Goodbye!\n"
            )

            raise SystemExit

        else:
            print("\nInvalid option.\n")


def run() -> None:
    """
    Start the password manager CLI.
    """

    manager = VaultManager()

    while True:
        print("=" * 42)
        print("      My Vault Password Manager")
        print("=" * 42)
        print("1. Create New Vault")
        print("2. Unlock Existing Vault")
        print("3. Exit")

        choice = input(
            "\nSelect option: "
        ).strip()

        if choice == "1":
            create_new_vault(manager)

        elif choice == "2":
            unlock_existing_vault(manager)

        elif choice == "3":
            print("\nGoodbye!\n")
            break

        else:
            print("\nInvalid option.\n")
