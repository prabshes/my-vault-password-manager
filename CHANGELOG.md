# Changelog

[Back to My Vault](README.md)

## v2.0.0 — CLI and Web Interface (2026-12-20)

### Web interface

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

### Security and deployment

- Added single-session enforcement, CSRF validation and background inactivity locking.
- Added master password rotation in the web interface and shared authentication rate limiting.
- Added browser security headers and restricted caching of sensitive responses.
- Replaced automatic clipboard clearing with a reminder after copying passwords.
- Tested the web service with Gunicorn, Nginx, HTTPS and systemd.
- Updated cryptography, Werkzeug and setuptools.

### Code quality and reliability

- Removed duplicate test definitions and redundant CSS rules.
- Consolidated CLI password prompts and browser password controls.
- Centralised API error handling and entry metadata serialisation.
- Prevented stale browser responses from affecting newer sessions.
- Fixed duplicate password reveal controls in Microsoft Edge.
- Restored in-memory vault state when saving fails.
- Preserved unspecified entry fields during partial updates.

### Additional security improvements

- Used private, uniquely named temporary files for vault saves.
- Added temporary file cleanup after failed writes.
- Prevented rejected CSRF requests from extending the inactivity timer.
- Added stricter JSON request and entry field validation.
- Limited generated passwords to between 12 and 1,024 characters.

### Automated testing

- Expanded the regression suite from 186 to 220 passing tests.

## v1.0.0 — CLI (2026-07-26)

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
