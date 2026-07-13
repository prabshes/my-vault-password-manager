import secrets
import string


def generate_password(length: int = 20, include_symbols: bool = True) -> str:
    """
    Generate a cryptographically secure password.
    """

    if length < 12:
        raise ValueError("Password length must be at least 12 characters.")

    groups = [
        string.ascii_lowercase,
        string.ascii_uppercase,
        string.digits,
    ]

    if include_symbols:
        groups.append("!@#$%^&*()-_=+[]{}")

    password = []

    # Ensure at least one character from each group
    for group in groups:
        password.append(secrets.choice(group))

    alphabet = "".join(groups)

    while len(password) < length:
        password.append(secrets.choice(alphabet))

    secrets.SystemRandom().shuffle(password)

    return "".join(password)
