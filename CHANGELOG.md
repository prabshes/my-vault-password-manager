# Changelog

[Back to My Vault](README.md)

## Unreleased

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

### Security and deployment

- Added single-session enforcement, CSRF validation and background inactivity locking.
- Added master password rotation in the web interface and shared authentication rate limiting.
- Added browser security headers and restricted caching of sensitive responses.
- Replaced automatic clipboard clearing with a reminder after copying passwords.
- Tested the web service with Gunicorn, Nginx, HTTPS and systemd.
- Updated cryptography, Werkzeug and setuptools. The recorded regression run passed 186 tests.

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
