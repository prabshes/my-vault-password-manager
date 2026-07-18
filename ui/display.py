def display_entries(
    entries,
    reveal_passwords: bool = False,
) -> None:
    """
    Display password entries in a numbered list.
    """

    if not entries:
        print("\nNo password entries found.\n")
        return

    print()

    for number, entry in enumerate(entries, start=1):
        favorite = "★" if entry.favorite else " "

        print(f"{number}. {favorite} {entry.title}")
        print(f"   Website : {entry.website}")
        print(f"   Username: {entry.username}")

        if reveal_passwords:
            print(f"   Password: {entry.password}")
        else:
            print("   Password: ************")

        if entry.notes:
            print(f"   Notes   : {entry.notes}")

        print("-" * 55)
