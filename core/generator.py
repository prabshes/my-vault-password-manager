import secrets
import string

from core.validation import validate_password_length

def generate_password(length: int = 20, include_symbols: bool = True) -> str:
    """
    Generate a cryptographically secure password.
    """
    valid, message = validate_password_length(length)

    if length < 12:
        raise ValueError(message)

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
