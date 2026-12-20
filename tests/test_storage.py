import os

import pytest

from core.constants import MAGIC, NONCE_LENGTH, SALT_LENGTH, VERSION
from core.exceptions import InvalidVaultError, UnsupportedVaultVersionError
from core.storage import HEADER_LENGTH, load_vault, save_vault


def test_save_and_load_vault_round_trip(tmp_path):
    vault_path = tmp_path / "vault.dat"

    salt = b"s" * SALT_LENGTH
    nonce = b"n" * NONCE_LENGTH
    ciphertext = b"encrypted-test-data"

    save_vault(
        vault_path,
        salt,
        nonce,
        ciphertext,
    )

    loaded = load_vault(vault_path)

    assert loaded["salt"] == salt
    assert loaded["nonce"] == nonce
    assert loaded["ciphertext"] == ciphertext


def test_saved_vault_contains_magic_and_version(tmp_path):
    vault_path = tmp_path / "vault.dat"

    save_vault(
        vault_path,
        b"s" * SALT_LENGTH,
        b"n" * NONCE_LENGTH,
        b"encrypted-test-data",
    )

    loaded = load_vault(vault_path)

    assert loaded["magic"] == MAGIC
    assert loaded["version"] == VERSION


def test_save_vault_rejects_invalid_salt_length(tmp_path):
    vault_path = tmp_path / "vault.dat"

    with pytest.raises(
        ValueError,
        match="Invalid salt length.",
    ):
        save_vault(
            vault_path,
            b"short-salt",
            b"n" * NONCE_LENGTH,
            b"encrypted-test-data",
        )

    assert vault_path.exists() is False


def test_save_vault_rejects_invalid_nonce_length(tmp_path):
    vault_path = tmp_path / "vault.dat"

    with pytest.raises(
        ValueError,
        match="Invalid nonce length.",
    ):
        save_vault(
            vault_path,
            b"s" * SALT_LENGTH,
            b"short",
            b"encrypted-test-data",
        )

    assert vault_path.exists() is False


def test_load_vault_missing_file_raises_error(tmp_path):
    vault_path = tmp_path / "missing-vault.dat"

    with pytest.raises(
        FileNotFoundError,
        match="Vault not found:",
    ):
        load_vault(vault_path)


def test_save_vault_creates_parent_directories(tmp_path):
    vault_path = tmp_path / "nested" / "vaults" / "vault.dat"

    save_vault(
        vault_path,
        b"s" * SALT_LENGTH,
        b"n" * NONCE_LENGTH,
        b"encrypted-test-data",
    )

    assert vault_path.exists() is True


def test_save_vault_sets_private_file_permissions(tmp_path):
    vault_path = tmp_path / "vault.dat"

    save_vault(
        vault_path,
        b"s" * SALT_LENGTH,
        b"n" * NONCE_LENGTH,
        b"encrypted-test-data",
    )

    permissions = os.stat(vault_path).st_mode & 0o777

    assert permissions == 0o600


def test_save_vault_replaces_existing_file(tmp_path):
    vault_path = tmp_path / "vault.dat"

    save_vault(
        vault_path,
        b"a" * SALT_LENGTH,
        b"b" * NONCE_LENGTH,
        b"first-ciphertext",
    )

    save_vault(
        vault_path,
        b"s" * SALT_LENGTH,
        b"n" * NONCE_LENGTH,
        b"second-ciphertext",
    )

    loaded = load_vault(vault_path)

    assert loaded["salt"] == b"s" * SALT_LENGTH
    assert loaded["nonce"] == b"n" * NONCE_LENGTH
    assert loaded["ciphertext"] == b"second-ciphertext"


def test_save_vault_removes_temporary_file_after_success(tmp_path):
    vault_path = tmp_path / "vault.dat"

    save_vault(
        vault_path,
        b"s" * SALT_LENGTH,
        b"n" * NONCE_LENGTH,
        b"encrypted-test-data",
    )

    assert vault_path.exists() is True
    assert list(tmp_path.iterdir()) == [vault_path]


def test_load_vault_rejects_empty_file(tmp_path):
    vault_path = tmp_path / "vault.dat"
    vault_path.write_bytes(b"")

    with pytest.raises(
        InvalidVaultError,
        match="Vault file is incomplete.",
    ):
        load_vault(vault_path)


def test_load_vault_rejects_header_only_file(tmp_path):
    vault_path = tmp_path / "vault.dat"

    header_only = MAGIC + bytes([VERSION]) + b"s" * SALT_LENGTH + b"n" * NONCE_LENGTH

    assert len(header_only) == HEADER_LENGTH
    vault_path.write_bytes(header_only)

    with pytest.raises(
        InvalidVaultError,
        match="Vault file is incomplete.",
    ):
        load_vault(vault_path)


def test_load_vault_rejects_invalid_magic_header(tmp_path):
    vault_path = tmp_path / "vault.dat"

    invalid_data = (
        b"BAD!"
        + bytes([VERSION])
        + b"s" * SALT_LENGTH
        + b"n" * NONCE_LENGTH
        + b"encrypted-test-data"
    )

    vault_path.write_bytes(invalid_data)

    with pytest.raises(
        InvalidVaultError,
        match="Invalid vault file header.",
    ):
        load_vault(vault_path)


def test_load_vault_rejects_unsupported_version(tmp_path):
    vault_path = tmp_path / "vault.dat"
    unsupported_version = VERSION + 1

    invalid_data = (
        MAGIC
        + bytes([unsupported_version])
        + b"s" * SALT_LENGTH
        + b"n" * NONCE_LENGTH
        + b"encrypted-test-data"
    )

    vault_path.write_bytes(invalid_data)

    with pytest.raises(
        UnsupportedVaultVersionError,
        match=f"Unsupported vault version: {unsupported_version}",
    ):
        load_vault(vault_path)


def test_loaded_ciphertext_contains_all_remaining_bytes(tmp_path):
    vault_path = tmp_path / "vault.dat"
    ciphertext = b"\x00\x01\x02binary-ciphertext\xff"

    save_vault(
        vault_path,
        b"s" * SALT_LENGTH,
        b"n" * NONCE_LENGTH,
        ciphertext,
    )

    loaded = load_vault(vault_path)

    assert loaded["ciphertext"] == ciphertext


@pytest.mark.parametrize("failure", ["fsync", "replace"])
def test_write_failure_keeps_original_and_removes_temp(tmp_path, monkeypatch, failure):
    path = tmp_path / "vault.dat"
    path.write_bytes(b"original")
    modes = []
    original_fsync = os.fsync

    def check_write(fd):
        modes.append(os.fstat(fd).st_mode & 0o777)
        if failure == "fsync":
            raise OSError("simulated fsync failure")
        original_fsync(fd)

    def fail_replace(source, destination):
        raise OSError("simulated replace failure")

    monkeypatch.setattr("core.storage.os.fsync", check_write)
    monkeypatch.setattr("core.storage.os.replace", fail_replace)
    old_mask = os.umask(0o022)
    try:
        with pytest.raises(OSError, match=f"simulated {failure} failure"):
            save_vault(path, b"s" * SALT_LENGTH, b"n" * NONCE_LENGTH, b"updated")
    finally:
        os.umask(old_mask)

    assert path.read_bytes() == b"original"
    assert list(tmp_path.iterdir()) == [path]
    assert modes == [0o600]


def test_save_uses_private_directory_and_leaves_other_files_alone(tmp_path):
    path = tmp_path / "data" / "vault.dat"
    old_mask = os.umask(0o022)
    try:
        save_vault(path, b"s" * SALT_LENGTH, b"n" * NONCE_LENGTH, b"first")
    finally:
        os.umask(old_mask)
    assert path.parent.stat().st_mode & 0o777 == 0o700

    other = path.with_suffix(".dat.tmp")
    other.write_bytes(b"unrelated")
    save_vault(path, b"s" * SALT_LENGTH, b"n" * NONCE_LENGTH, b"updated")
    assert other.read_bytes() == b"unrelated"
    assert load_vault(path)["ciphertext"] == b"updated"
    assert set(path.parent.iterdir()) == {path, other}
