# Testing and development

[Back to My Vault](../README.md)

## Running Tests

Run the full automated test suite:

```bash
python -m pytest -q
```

Current result:

```text
220 passed
```

For detailed output:

```bash
python -m pytest -v
```

Run one test file:

```bash
python -m pytest tests/test_web.py -v
```

Run one specific test:

```bash
python -m pytest tests/test_crypto.py::test_encrypt_and_decrypt_round_trip -v
```

### Test Coverage

The automated suite currently covers:

- Cryptography
- Key derivation
- Encryption / decryption
- Tamper detection
- Password generation
- Validation
- Vault creation
- Vault unlocking
- Locked-state behaviour
- Password entry CRUD
- Search
- Sorting
- Persistence
- Storage validation
- File permissions
- Temporary file cleanup after failed writes
- Preservation of vault state after failed saves
- Partial updates that preserve unspecified entry fields
- Password generator length limits
- Master-password changes
- Flask homepage
- Vault status API
- Unlock API
- Lock API
- Create-vault API
- Entry listing
- Entry creation
- Entry editing
- Entry deletion
- Password reveal
- Rejection of invalid settings by the password generation API
- Protection against exposing passwords in list responses
- Preservation of existing passwords during blank-password edits

Tests use temporary vault files where appropriate so the real:

```text
data/vault.dat
```

is not modified by the test suite.

## Compile Check

Check Python files for syntax errors:

```bash
python -m compileall main.py core ui web tests
```

## Manual release checks

Use a separate test vault with synthetic credentials. Keep real passwords,
tokens, vault files and identifiable account details out of screenshots and logs.

| Check | Expected result |
| --- | --- |
| Create a vault and reopen it | The saved test entry is available after unlocking |
| Edit with the password field blank | The saved password stays unchanged |
| Search and toggle favourites | Only matching entries are shown |
| Unlock in an independent browser | The previous browser returns to the unlock screen on revalidation |
| Leave the Gunicorn deployment idle for 10 minutes | The server locks even without new browser requests |
| Restart the web service | The old session expires and the vault can be reopened |
| Restore an encrypted test copy | All test fields match the original |

The last recorded compatibility exercise created a dummy vault with
`cryptography` 49.0.0, read and updated it with 51.0.1, then reopened it with
49.0.0. This result covers the tested file format and library versions.

## Additional test modules

- `tests/test_session_monitor.py` checks background locking and synchronisation.
- `tests/test_rate_limiter.py` checks failure counts, lockouts and expiry.
- `tests/test_security_headers.py` checks browser headers and caching rules.
- `tests/test_cli_passwords.py` checks CLI password prompts.
- `tests/test_entry_updates.py` checks partial edits and field validation.
- `tests/test_session_activity.py` checks inactivity timer behaviour after CSRF validation.
- `tests/test_request_validation.py` checks JSON request types and password generation limits.


## Git Workflow

Useful development commands:

```bash
git status
git diff
git log --oneline --decorate -10
```

Before publishing, review the staged diff and [repository safety guidance](security.md).
