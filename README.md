# My Vault Password Manager

My Vault is a local command-line password manager written in Python.

The project was built as a practical learning exercise to understand Python development, software architecture, encryption, file storage, automated testing, refactoring, and Git.

The application stores password entries inside an encrypted local vault file. The master password is never stored directly.

## Current Status

The command-line version is fully functional and currently includes:

* Vault creation and unlocking
* AES-256-GCM authenticated encryption
* PBKDF2-HMAC-SHA256 key derivation
* Add, view, update, and delete password entries
* Search by title, website, username, and notes
* Favorite-first and alphabetical sorting
* Secure password generation
* Master-password changes
* Automatic encrypted saving
* Vault locking
* Modular user-interface structure
* Automated test coverage

Current automated test result:

```text
116 passed
```

## Features

### Vault Management

* Create a new encrypted vault
* Unlock an existing vault
* Save changes manually
* Automatically save changes after adding, updating, or deleting entries
* Change the master password
* Lock the vault and clear decrypted state from the manager

### Password Entries

Each password entry can contain:

* Title
* Website
* Username
* Password
* Notes
* Favorite status
* Unique ID
* Creation timestamp
* Update timestamp

### Password Generator

The built-in password generator:

* Uses Python's `secrets` module
* Supports custom password lengths
* Supports passwords with or without symbols
* Guarantees lowercase letters
* Guarantees uppercase letters
* Guarantees numbers
* Guarantees symbols when enabled
* Enforces a minimum length of 12 characters

### Search and Sorting

Search is:

* Case-insensitive
* Available across title, website, username, and notes
* Designed not to search password values

Password entries are displayed with:

* Favorites first
* Alphabetical sorting by title within each group

## Security Design

My Vault uses:

* AES-256-GCM for encryption and authentication
* PBKDF2-HMAC-SHA256 for key derivation
* A random 16-byte salt
* A fresh 12-byte nonce for every save
* A 32-byte derived encryption key
* A minimum master-password length of 12 characters
* Private vault file permissions of `0600`

The master password is not stored.

The encryption key is derived from the master password and the stored salt.

AES-GCM detects:

* Incorrect master passwords
* Modified ciphertext
* Corrupted encrypted data
* Incorrect nonces
* Incorrect encryption keys

When the vault is locked, the manager removes its references to:

* The decrypted vault
* The encryption key
* The salt

## Important Security Disclaimer

This project is intended for learning and local development.

It has not received a professional security audit and should not be described as guaranteed secure or production-ready.

Do not use it as the only storage location for critical real-world credentials until the design and implementation have been independently reviewed.

Always keep secure backups of the encrypted vault file.

## Vault File Format

The encrypted vault file uses the following binary structure:

```text
Magic header + version + salt + nonce + ciphertext
```

Current format:

```text
PVM1 + version 1 + 16-byte salt + 12-byte nonce + AES-GCM ciphertext
```

Default vault location:

```text
data/vault.dat
```

Do not manually edit the encrypted vault file.

## Project Structure

```text
my_vault/
├── core/
│   ├── constants.py
│   ├── crypto.py
│   ├── exceptions.py
│   ├── generator.py
│   ├── manager.py
│   ├── models.py
│   ├── storage.py
│   ├── validation.py
│   └── vault.py
├── data/
│   └── vault.dat
├── tests/
│   ├── test_crypto.py
│   ├── test_generator.py
│   ├── test_manager.py
│   ├── test_storage.py
│   ├── test_validation.py
│   └── test_vault.py
├── ui/
│   ├── __init__.py
│   ├── cli.py
│   ├── display.py
│   ├── password_ops.py
│   ├── prompts.py
│   ├── startup.py
│   └── vault_menu.py
├── main.py
├── README.md
└── requirements.txt
```

## Architecture

The project uses a layered structure:

```text
User Interface
      ↓
VaultManager
      ↓
Vault Model
      ↓
Cryptography and Storage
```

### User Interface

The `ui/` package handles:

* Menus
* Prompts
* Display
* User interaction

### VaultManager

`core/manager.py` coordinates:

* Vault state
* Validation
* Encryption
* Storage
* Password generation
* Automatic saving

### Vault Model

`core/vault.py` handles:

* In-memory password entries
* Add, update, and delete operations
* Search
* Sorting
* JSON conversion

### Cryptography

`core/crypto.py` handles:

* Salt generation
* Nonce generation
* Key derivation
* Encryption
* Decryption

### Storage

`core/storage.py` handles:

* Binary vault formatting
* File validation
* Temporary-file writes
* Atomic replacement
* Private file permissions

## Requirements

* Python 3.11 or later
* `cryptography`
* `pytest`

The project was developed with:

```text
Python 3.11.2
cryptography 49.0.0
pytest 9.1.1
```

## Installation

Clone or copy the project to your local system.

Move into the project directory:

```bash
cd /path/to/my_vault
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it on Linux:

```bash
source venv/bin/activate
```

Activate it on Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

Activate the virtual environment and run:

```bash
python main.py
```

The startup menu allows you to:

```text
1. Create Vault
2. Unlock Vault
0. Exit
```

After unlocking, the vault menu provides:

```text
1. Add Password
2. View Passwords
3. Search Passwords
4. Update Password
5. Delete Password
6. Generate Password
7. Change Master Password
8. Save Vault
9. Lock Vault
0. Exit
```

## Running Tests

Run the complete automated test suite:

```bash
python -m pytest -v
```

Run a specific test file:

```bash
python -m pytest tests/test_manager.py -v
```

Run one specific test:

```bash
python -m pytest tests/test_crypto.py::test_encrypt_and_decrypt_round_trip -v
```

Current test coverage includes:

* Validation
* Password generation
* Cryptography
* Vault management
* Vault model behaviour
* Storage behaviour
* Persistence
* Search
* Sorting
* Error handling
* Master-password changes

## Compile Check

Check all Python files for syntax errors:

```bash
python -m compileall main.py core ui tests
```

## Git Workflow

Useful development commands:

```bash
git status
git log --oneline --decorate -10
git diff
```

The project is currently developed locally. A remote Git repository can be added later.

## Backup Warning

The encrypted vault file is normally stored at:

```text
data/vault.dat
```

Keep a secure backup of this file.

If the file is deleted or damaged and no backup exists, the stored password entries may be permanently lost.

A forgotten master password cannot be recovered because the master password is not stored.

## Current Limitations

* Command-line interface only
* No automatic lock timeout
* No clipboard integration
* No import or export workflow
* No automatic backup rotation
* No account recovery
* No professional security audit
* No browser or mobile interface
* No multi-user support

## Future Roadmap

Planned future work may include:

* HTML, CSS, and JavaScript frontend
* Python web backend
* REST API
* Clipboard support
* Automatic lock timeout
* Encrypted backup rotation
* Import and export
* Additional password-generator settings
* Improved error messages
* API tests
* Frontend tests
* Docker deployment
* Reverse-proxy configuration
* Local full-stack web interface

The existing `VaultManager` and core modules will be reused by the future web application.

## Version History

### Version 1.0 Development

Completed:

* Encrypted vault format
* Password-entry model
* CRUD operations
* Search and sorting
* Password generator
* Master-password changes
* Modular CLI
* Validation
* Automated core tests

The final Version 1.0 release will be completed after documentation, manual regression testing, and Git tag review.
