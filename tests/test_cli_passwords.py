from unittest.mock import Mock

import pytest

from core.manager import VaultManager
from core.models import PasswordEntry
from ui import password_ops


def _answers(monkeypatch, *answers):
    responses = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt: next(responses))


def test_add_uses_default_generated_length(monkeypatch):
    manager = Mock(spec=VaultManager)
    manager.generate_password.return_value = "demo-generated"
    _answers(monkeypatch, "Title", "", "user", "yes", "", "", "no")

    password_ops.add_password(manager)

    manager.generate_password.assert_called_once_with(20)
    assert manager.add_password.call_args.kwargs["password"] == "demo-generated"


@pytest.mark.parametrize("first, second", [("one", "two"), ("", "")])
def test_add_cancels_mismatch_or_empty(monkeypatch, first, second):
    manager = Mock(spec=VaultManager)
    _answers(monkeypatch, "Title", "", "user", "no")
    monkeypatch.setattr(password_ops, "getpass", Mock(side_effect=[first, second]))

    password_ops.add_password(manager)

    manager.add_password.assert_not_called()


def test_edit_accepts_confirmed_manual_password(monkeypatch):
    manager = Mock(spec=VaultManager)
    manager.list_passwords.return_value = [PasswordEntry("Example", "", "demo", "old")]
    _answers(monkeypatch, "1", "", "", "", "", "yes", "no", "keep")
    monkeypatch.setattr(password_ops, "getpass", Mock(return_value="new"))

    password_ops.update_password(manager)

    assert manager.update_password.call_args.kwargs["password"] == "new"


def test_edit_aborts_on_invalid_generation_length(monkeypatch):
    manager = Mock(spec=VaultManager)
    manager.list_passwords.return_value = [PasswordEntry("Example", "", "demo", "old")]
    _answers(monkeypatch, "1", "", "", "", "", "yes", "yes", "bad")

    password_ops.update_password(manager)

    manager.update_password.assert_not_called()


def test_standalone_generation_reports_length_error(monkeypatch, capsys):
    manager = Mock(spec=VaultManager)
    manager.generate_password.side_effect = ValueError("Too short")
    _answers(monkeypatch, "1")

    password_ops.generate_password_menu(manager)

    assert "Too short" in capsys.readouterr().out
