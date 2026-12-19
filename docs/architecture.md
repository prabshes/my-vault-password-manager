# Architecture

[Back to My Vault](../README.md)

## Architecture

The core application uses a layered architecture:

```text
CLI / Web Interface
        ↓
   VaultManager
        ↓
    Vault Model
        ↓
Cryptography + Storage
        ↓
Encrypted vault.dat
```

### CLI Interface

The `ui/` package handles:

- Menus
- Prompts
- Display
- User interaction
- Password operations

### Web Interface

The `web/` package contains:

- Flask application factory
- API routes
- HTML templates
- CSS
- JavaScript
- Local service icons

The browser communicates with Flask using JSON API requests.

### VaultManager

`core/manager.py` coordinates:

- Vault state
- Validation
- Encryption
- Storage
- Password generation
- Automatic saving
- Locking and unlocking

### Vault Model

`core/vault.py` handles:

- In-memory password entries
- Add operations
- Update operations
- Delete operations
- Search
- Sorting
- JSON conversion

### Cryptography

`core/crypto.py` handles:

- Salt generation
- Nonce generation
- Key derivation
- Encryption
- Decryption

### Storage

`core/storage.py` handles:

- Binary vault formatting
- Header validation
- File validation
- Temporary-file writes
- Atomic replacement
- Private file permissions

## Vault File Format

The encrypted vault uses a versioned binary format:

```text
Magic header + version + salt + nonce + ciphertext
```

Current format:

```text
PVM1
Version 1
16-byte salt
12-byte nonce
AES-GCM ciphertext
```

Default vault location:

```text
data/vault.dat
```

The vault file should not be manually edited.

It is excluded from Git using `.gitignore`.

## Project Structure

```text
my_vault/
├── core/
│   ├── __init__.py
│   ├── constants.py
│   ├── crypto.py
│   ├── exceptions.py
│   ├── generator.py
│   ├── manager.py
│   ├── models.py
│   ├── storage.py
│   ├── validation.py
│   └── vault.py
│
├── data/
│   └── vault.dat  (created locally, ignored by Git)
│
├── docs/
│   ├── architecture.md
│   ├── backup-recovery.md
│   ├── deployment.md
│   ├── security.md
│   └── testing.md
│
├── tests/
│   ├── test_crypto.py
│   ├── test_generator.py
│   ├── test_manager.py
│   ├── test_rate_limiter.py
│   ├── test_security_headers.py
│   ├── test_session_monitor.py
│   ├── test_storage.py
│   ├── test_validation.py
│   ├── test_vault.py
│   └── test_web.py
│
├── ui/
│   ├── __init__.py
│   ├── cli.py
│   ├── display.py
│   ├── password_ops.py
│   ├── prompts.py
│   ├── startup.py
│   └── vault_menu.py
│
├── web/
│   ├── __init__.py
│   ├── routes.py
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   ├── icons/
│   │   │   ├── facebook.svg
│   │   │   ├── github.svg
│   │   │   ├── google.svg
│   │   │   ├── instagram.svg
│   │   │   ├── netflix.svg
│   │   │   ├── spotify.svg
│   │   │   ├── tiktok.svg
│   │   │   └── x.svg
│   │   └── js/
│   │       ├── app.js
│   │       └── lucide.js
│   └── templates/
│       └── index.html
│
├── CHANGELOG.md
├── gunicorn.conf.py
├── main.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Features

### Vault Management

- Create a new encrypted vault
- Unlock an existing vault using a master password
- Manually lock the vault
- Automatically lock inactive web sessions
- Automatically save encrypted changes
- Change the master password through the CLI or web interface
- Re-encrypt vault contents during master password changes
- Clear application references to decrypted vault state and encryption keys when locking
- Reject incorrect master passwords
- Detect ciphertext modification or corruption through authenticated encryption

### Password Entries

Each password entry supports:

- Title
- Website
- Username
- Password
- Notes
- Favorite status
- Unique entry identifier
- Creation timestamp
- Last updated timestamp

Supported operations include:

- Add password entries
- View saved entries
- Search entries
- Edit existing entries
- Delete entries with confirmation
- Reveal and hide passwords
- Copy usernames and passwords
- Mark and unmark favorites
- Filter favorite entries
- Display entry counters

### Password Generator

The built-in password generator uses Python's `secrets` module to generate random passwords.

Features include:

- Configurable password length
- Minimum password length enforcement
- Lowercase letters
- Uppercase letters
- Numeric characters
- Optional special characters

The web interface supports password generation directly inside the Add/Edit password form.

### Search and Sorting

Case-insensitive searching is supported across:

- Entry titles
- Websites
- Usernames
- Notes

Password values are intentionally excluded from search results.

Entries are sorted using:

1. Favorite status
2. Alphabetical title order

### Web Interface Features

- Responsive desktop and mobile layouts
- Persistent light and dark theme preferences
- Password visibility controls
- Locally hosted service icons
- Favorite filtering and entry counters
- Dynamic empty states
- Add and edit password dialogs
- Keyboard navigation within dialogs
- Form validation and error feedback
- Master password management
- Automatic session monitoring
- Sensitive interface state cleanup when locking

## Web Interface

My Vault provides a responsive browser-based interface built using Flask, HTML, CSS, and vanilla JavaScript.

The web interface communicates with the Python backend through a JSON API and uses the same underlying vault management, encryption, and storage components as the CLI.

The application does not require Node.js or an external frontend framework.

### First-Time Vault Setup

When no encrypted vault exists, the application displays the Create Vault form.

The user must enter and confirm a master password before the vault is created.

After successful creation:

1. A new encrypted vault file is created.
2. An authenticated browser session is established.
3. A session-specific CSRF token is generated.
4. The vault dashboard becomes available.

### Local Frontend Assets

Frontend resources are served locally, including JavaScript, CSS, Lucide icons, and supported website icons.

Supported website icons include:

- Facebook
- GitHub
- Google
- Instagram
- Netflix
- Spotify
- TikTok
- X / Twitter

A generic fallback icon is displayed for unsupported websites.

Website icons do not require requests to external favicon services.

### Theme Preferences

The interface supports light and dark themes.

The selected theme preference is stored using browser `localStorage` so that it persists between visits.

Vault entries, master passwords, and encryption keys are not intentionally stored in `localStorage`.

## Current Status

| Component                         | Status                    |
| --------------------------------- | ------------------------- |
| Command-line interface            | Implemented               |
| Web interface                     | Implemented               |
| AES-256-GCM encryption            | Implemented               |
| PBKDF2-HMAC-SHA256 key derivation | Implemented               |
| Master password rotation          | Implemented               |
| Browser session authentication    | Implemented               |
| Automatic web vault locking       | Implemented               |
| CSRF protection                   | Implemented               |
| Authentication rate limiting      | Implemented               |
| Browser security headers          | Implemented               |
| Responsive mobile layout          | Implemented               |
| Light and dark themes             | Implemented               |
| Gunicorn deployment               | Tested                    |
| Nginx HTTPS reverse proxy         | Tested                    |
| systemd service hardening         | Tested                    |
| Encrypted backup and recovery     | Tested with a dummy vault |
| Automated tests                   | 186 passed                |

### Project Purpose

My Vault is an educational and cybersecurity portfolio project designed to demonstrate the complete development lifecycle of a security-sensitive application, from initial design and implementation through testing, deployment, hardening, maintenance, and documentation.

The application has been deployed and tested within a private homelab environment.

> **Security notice:** This project has not undergone an independent professional security audit. It should not be treated as a production-grade replacement for an established, independently audited password manager.
