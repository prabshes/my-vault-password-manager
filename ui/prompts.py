def ask_yes_no(
    message: str,
    default: bool | None = None,
) -> bool:
    """
    Ask a yes/no question and return True or False.

    Accepted yes values:
    y, yes

    Accepted no values:
    n, no
    """

    while True:
        answer = input(message).strip().lower()

        if not answer and default is not None:
            return default

        if answer in {"y", "yes"}:
            return True

        if answer in {"n", "no"}:
            return False

        print("\nPlease enter y/yes or n/no.\n")
