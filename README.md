# My Vault Password Manager

My Vault is a local password manager written in Python.

It started as a command-line application and has since been extended with a Flask-based web interface.

The project was built as a practical learning exercise to develop skills in Python, software architecture, encryption, file storage, automated testing, Flask, frontend development, refactoring, Git, and secure application design.

Password entries are stored locally inside an encrypted vault file. The master password is never stored directly.

---

## Current Status

My Vault currently includes both:

- A fully functional command-line interface
- A local Flask web interface

Current automated test result:

```text
141 passed
```

The project is intended for local development and learning.

It has not received a professional security audit and should not be considered production-ready.

---

## Features

### Vault Management

My Vault supports:

- Create a new encrypted vault
- Unlock an existing vault
- Lock the vault
- Automatically save encrypted changes
- Change the master password from the CLI
- Clear decrypted vault state when locking
- Detect incorrect master passwords
- Detect modified or corrupted ciphertext

### Password Entries

Each entry can contain:

- Title
- Website
- Username
- Password
- Notes
- Favorite status
- Unique ID
- Creation timestamp
- Update timestamp

Supported operations include:

- Add
- View
- Search
- Edit
- Delete
- Reveal password
- Copy password
- Favorite entries

### Password Generator

The built-in password generator:

- Uses Python's `secrets` module
- Supports configurable password length
- Supports symbols
- Includes lowercase letters
- Includes uppercase letters
- Includes numbers
- Includes symbols when enabled
- Enforces a minimum password length

The web interface can generate a password directly inside the Add/Edit form.

### Search and Sorting

Search is:

- Case-insensitive
- Available across title
- Website
- Username
- Notes

Password values are intentionally excluded from search.

Entries are sorted with:

- Favorites first
- Alphabetical ordering by title

---

## Web Interface

The Flask web interface provides:

- Vault creation
- Vault unlocking
- Vault locking
- Password entry listing
- Search
- Add password
- Edit password
- Delete password
- Reveal / hide password
- Copy password
- Password generation
- Favorite entries
- Responsive desktop and mobile layout
- Accessible labels and status messages
- Local service icons for supported websites
- Generic fallback icons for unknown websites

Supported local service icons currently include:

- Facebook
- GitHub
- Google
- Instagram
- Netflix
- Spotify
- TikTok
- X / Twitter

The interface uses locally stored Lucide icons for general UI actions such as:

- Reveal
- Copy
- Edit
- Delete
- Fallback website icon

No external JavaScript CDN is required for these icons.

---

## Security Design

My Vault uses:

- AES-256-GCM authenticated encryption
- PBKDF2-HMAC-SHA256 key derivation
- Random 16-byte salt
- Fresh 12-byte nonce for each save
- 32-byte derived encryption key
- Minimum 12-character master password
- Private vault file permissions of `0600`

The master password is not stored.

The encryption key is derived from:

```text
Master password + random salt
```

AES-GCM authentication helps detect:

- Incorrect master passwords
- Modified ciphertext
- Corrupted encrypted data
- Incorrect nonces
- Incorrect encryption keys

When the vault is locked, the manager removes references to:

- Decrypted vault data
- Encryption key
- Salt

### Web Security Design

The web interface uses the existing `VaultManager` rather than implementing a separate password-storage system.

Important design choices include:

- The encrypted `vault.dat` file is never served directly to the browser
- Entry-list responses do not include plaintext passwords
- Passwords are requested separately only when Reveal or Copy is used
- Editing an entry does not automatically retrieve the current plaintext password
- Leaving the password field blank while editing preserves the existing password
- Password inputs are not placed in URLs
- Sensitive operations use POST, PUT, or DELETE requests
- Web tests use temporary vault files rather than the real vault

### Browser Session Security

The My Vault web interface uses authenticated browser sessions in addition to the encrypted vault state.

A browser is allowed to access sensitive vault operations only when:

- The vault is unlocked.
- The browser has an authenticated session.
- The browser session matches the currently active My Vault session.
- The session has not exceeded the inactivity timeout.

#### Single Active Browser Session

My Vault currently supports one active authenticated browser session at a time.

When another browser, private window, or incognito session successfully unlocks the vault, it becomes the new active session.

The previous browser session is invalidated.

Example:

```text
Browser A unlocks My Vault
        ↓
Browser A becomes the active session

Browser B unlocks My Vault
        ↓
Browser B becomes the active session
        ↓
Browser A session becomes invalid
```

If Browser A tries to access the vault again, it is returned to the unlock screen and must enter the master password again.

This behavior matches the current single-user vault design.

#### Automatic Lock After Inactivity

My Vault enforces a 10-minute inactivity timeout for authenticated browser sessions.

Activity on protected vault endpoints refreshes the session activity timer.

When a request is processed after the inactivity timeout has been exceeded and the active session is still identifiable:

1. The browser session is invalidated.
2. The active session identifier is cleared.
3. The `VaultManager` is locked.
4. References to the decrypted vault state and active encryption key are released.
5. The frontend returns to the unlock screen when it receives a locked-session response.

The master password must then be entered again to continue using the vault.

The timeout is enforced server-side during request processing rather than by a dedicated background timer.

#### Session Cookie Security

Flask session cookies are configured with:

```text
Secure
HttpOnly
SameSite=Strict
```

The session cookie does not contain:

- The master password.
- The encryption key.
- Decrypted vault contents.
- Saved account passwords.

A random session identifier is generated after a successful unlock.

The browser session identifier must match the active server-side session identifier before protected vault operations are allowed.

The Flask session signing secret is generated when the application starts. Restarting the My Vault service therefore invalidates existing browser sessions.

#### Cross-Site Request Forgery (CSRF) Protection

My Vault implements CSRF protection to prevent unauthorized state-changing requests from external websites.

A cryptographically secure random CSRF token is generated when:

- The user successfully unlocks the vault.
- The user creates a new encrypted vault.

The token is associated with the authenticated browser session.

The frontend includes the token in protected requests using the following HTTP header:

```text
X-CSRF-Token
```

CSRF protection is enforced for the following operations:

| Operation    | HTTP Method | Endpoint                        |
| ------------ | ----------- | ------------------------------- |
| Lock vault   | POST        | `/api/vault/lock`               |
| Create entry | POST        | `/api/vault/entries`            |
| Update entry | PUT         | `/api/vault/entries/<entry_id>` |
| Delete entry | DELETE      | `/api/vault/entries/<entry_id>` |

The server validates the supplied token using Python's `secrets.compare_digest()` function.

Requests containing a missing or invalid CSRF token are rejected with:

```text
HTTP 403 Forbidden
```

CSRF tokens are associated with the active authenticated session and replaced when a new session is established.

The frontend clears its CSRF token when the vault is locked or the browser session becomes invalid.

This protection works alongside authenticated sessions, secure cookies, HTTPS, and single-active-session enforcement.

#### Protected Vault Operations

The following vault operations require a valid active browser session:

```text
List password entries
Create password entries
Update password entries
Delete password entries
Reveal passwords
Copy passwords
```

If the browser session expires or is replaced by another browser session, the web interface automatically returns to the unlock screen.

#### First-Time Vault Setup

If no vault exists, the web interface displays the Create Vault form.

The user must enter and confirm a master password before the encrypted vault is created.

After successful vault creation:

1. The encrypted vault is created.
2. The browser receives an authenticated session.
3. The new browser session becomes the active My Vault session.
4. The vault dashboard becomes available.

The master password itself is not stored by My Vault.

---

## Important Security Disclaimer

This project is intended for learning and local development.

It has not received a professional security audit.

Do not describe it as guaranteed secure or production-ready.

Do not use it as the only storage location for critical real-world credentials until the design and implementation have been independently reviewed.

Always keep a secure backup of the encrypted vault file.

The Flask development server should not be exposed directly to the public internet.

---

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

---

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
│
├── data/
│   └── vault.dat
│
├── tests/
│   ├── test_crypto.py
│   ├── test_generator.py
│   ├── test_manager.py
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
├── main.py
├── README.md
├── requirements.txt
└── .gitignore
```

---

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

---

## Requirements

The project requires:

- Python 3.11 or later
- Flask
- `cryptography`
- `pytest`

The project was developed using Python 3.11.

Install dependencies with:

```bash
pip install -r requirements.txt
```

---

## Installation

Clone or copy the repository:

```bash
git clone <repository-url>
```

Move into the project:

```bash
cd my_vault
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

---

## Running the CLI

Activate the virtual environment and run:

```bash
python main.py
```

The startup menu provides:

```text
1. Create Vault
2. Unlock Vault
0. Exit
```

After unlocking, the vault menu provides operations for:

- Adding passwords
- Viewing passwords
- Searching
- Editing
- Deleting
- Generating passwords
- Changing the master password
- Saving
- Locking the vault

---

## Running the Web Interface

Activate the virtual environment.

### Development Server

For local development and testing, run:

```bash
python -m flask --app web:create_app run --host=0.0.0.0 --port=5000
```

Flask will normally display addresses similar to:

```text
http://127.0.0.1:5000
http://SERVER-IP:5000
```

If the browser is running on another computer on the same local network, use:

```text
http://SERVER-IP:5000
```

For example:

```text
http://192.168.x.x:5000
```

`127.0.0.1` refers to the machine on which the browser itself is running.

The Flask development server is suitable for local development and testing only.

It should not be exposed directly to the public internet.

### Gunicorn Server

For a production-style WSGI server, run:

```bash
gunicorn -c gunicorn.conf.py 'web:create_app()'
```

The current Gunicorn configuration uses:

```text
Bind: 127.0.0.1:5000
Workers: 1
Worker type: sync
Timeout: 30 seconds
```

Gunicorn is bound only to the local loopback interface so it is not directly exposed to the LAN.

One worker is currently used because My Vault stores the active `VaultManager` in application memory.

Using multiple Gunicorn worker processes would create separate in-memory vault states for each worker.

### Nginx HTTPS Reverse Proxy

Nginx is configured as a reverse proxy in front of Gunicorn.

Current local HTTPS access:

```text
https://SERVER-IP:8443
```

For example:

```text
https://192.168.x.x:8443
```

The request flow is:

```text
Browser
   ↓ HTTPS
Nginx :8443
   ↓ HTTP
127.0.0.1:5000
   ↓
Gunicorn
   ↓
My Vault
```

A locally generated certificate authority is used for the HTTPS certificate.

The CA certificate must be trusted on each client device that accesses My Vault.

Do not distribute or expose the CA private key or the server private key.

---

### systemd Service

My Vault can run as a systemd service so Gunicorn starts automatically at boot and does not depend on an open terminal session.

The service file is:

```text
/etc/systemd/system/my-vault.service
```

Useful service commands:

```bash
sudo systemctl start my-vault
sudo systemctl stop my-vault
sudo systemctl restart my-vault
sudo systemctl status my-vault
```

Enable automatic startup at boot:

```bash
sudo systemctl enable my-vault
```

Check whether the service is enabled:

```bash
systemctl is-enabled my-vault
```

Check whether the service is currently running:

```bash
systemctl is-active my-vault
```

Expected status:

```text
enabled
active
```

Gunicorn continues to listen only on:

```text
127.0.0.1:5000
```

Nginx connects to Gunicorn locally and provides HTTPS access to My Vault.

After changing the systemd service file, reload systemd with:

```bash
sudo systemctl daemon-reload
```

---

## Clipboard Note

Browser clipboard functionality depends on browser security rules.

Some Clipboard API functionality may require:

- `localhost`
- HTTPS
- A secure browser context

Clipboard auto-clear may not be available when accessing the development server through plain HTTP on a LAN IP address.

---

## Running Tests

Run the full automated test suite:

```bash
python -m pytest -q
```

Current result:

```text
141 passed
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
- Password generation
- Protection against exposing passwords in list responses
- Preservation of existing passwords during blank-password edits

Tests use temporary vault files where appropriate so the real:

```text
data/vault.dat
```

is not modified by the test suite.

---

## Compile Check

Check Python files for syntax errors:

```bash
python -m compileall main.py core ui web tests
```

---

## Repository Safety

The following local or sensitive files are excluded through `.gitignore`:

```text
data/vault.dat
.env
.env.*
*.pem
*.key
venv/
__pycache__/
```

Before publishing the repository, Git history was also checked to confirm that the real vault file, environment files, and key files had not been committed.

Do not commit:

- Real master passwords
- Real saved passwords
- API keys
- Tokens
- Private keys
- Environment secrets
- Real encrypted vault data

Test credentials in the automated test suite are deliberately fake.

---

## Git Workflow

Useful development commands:

```bash
git status
git diff
git log --oneline --decorate -10
```

Development of the web interface has been performed on:

```text
feature/web-interface
```

The stable CLI release was developed separately before the web-interface phase.

---

## Backup Warning

The encrypted vault is normally stored at:

```text
data/vault.dat
```

Keep a secure backup of this file.

If the vault file is deleted or damaged and no backup exists, stored password entries may be permanently lost.

A forgotten master password cannot currently be recovered because the master password is not stored.

---

## Current Limitations

Current limitations include:

- Local single-user design
- No automatic lock timeout
- No account recovery
- No automatic encrypted backup rotation
- No import/export workflow
- Clipboard behaviour depends on browser security context
- Flask development server is not a production deployment
- No professional security audit
- No cloud synchronisation
- No multi-user authentication
- No browser-extension integration

---

## Future Roadmap

Possible future improvements include:

- Automatic vault lock timeout
- Encrypted backup rotation
- Import/export
- Additional password-generator options
- Production WSGI deployment
- HTTPS / reverse proxy
- Docker deployment
- Additional frontend tests
- Additional accessibility improvements
- Browser-extension integration
- Optional encrypted synchronisation

---

## Version History

### Version 1.0 - CLI

Completed features include:

- Encrypted vault format
- Password-entry model
- CRUD operations
- Search and sorting
- Password generator
- Master-password changes
- Modular CLI
- Validation
- Automated tests

### Web Interface Phase

The web phase added:

- Flask application factory
- JSON API
- Vault creation and unlocking
- Dashboard
- Entry CRUD
- Password reveal
- Clipboard copy
- Password generation
- Locking
- Responsive frontend
- Accessibility improvements
- Local service icons
- Automated web tests

Current automated test status:

```text
141 passed
```

---

## License

No license has been selected yet.

Add an appropriate open-source license before distributing the project if required.
