MIN_MASTER_PASSWORD_LENGTH = 12
MIN_GENERATED_PASSWORD_LENGTH = 12
MAX_GENERATED_PASSWORD_LENGTH = 1024


def validate_master_password(password: str) -> tuple[bool, str]:
    """
    Validate a master password.

    Returns:
        A tuple containing:
        - True/False for validity
        - A message describing the result
    """

    if not password:
        return False, "Master password cannot be empty."

    if len(password) < MIN_MASTER_PASSWORD_LENGTH:
        return (
            False,
            f"Master password must contain at least "
            f"{MIN_MASTER_PASSWORD_LENGTH} characters.",
        )

    return True, ""


def validate_password_length(length: int) -> tuple[bool, str]:
    """
    Validate the requested generated-password length.
    """

    if not isinstance(length, int) or isinstance(length, bool):
        return False, "Password length must be an integer."

    if length > MAX_GENERATED_PASSWORD_LENGTH:
        return False, f"Password length must be at most {MAX_GENERATED_PASSWORD_LENGTH}."

    if length < MIN_GENERATED_PASSWORD_LENGTH:
        return (
            False,
            f"Password length must be at least "
            f"{MIN_GENERATED_PASSWORD_LENGTH}.",
        )

    return True, ""
