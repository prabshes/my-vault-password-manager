"""Unlocked vault menu."""

from core.manager import VaultManager


def vault_menu(manager: VaultManager) -> None:
    """Display the unlocked-vault menu."""

    from ui.password_ops import (
        view_passwords,
        add_password,
        change_master_password,
        delete_password,
        generate_password_menu,
        search_passwords,
        update_password,
    )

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

        choice = input("\nSelect option: ").strip()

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
                print(f"\nUnable to save vault: {error}\n")

        elif choice == "9":
            manager.lock()
            print("\nVault locked.\n")

        elif choice == "0":
            try:
                manager.save()
            except Exception as error:
                print(f"\nUnable to save vault: {error}\n")
                continue

            manager.lock()
            print("\nVault saved and locked. Goodbye!\n")
            raise SystemExit

        else:
            print("\nInvalid option.\n")
