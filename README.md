# My Vault Password Manager

My Vault is a single-user Python password manager with a terminal menu and a
responsive web dashboard. Both interfaces use the same encrypted file. You can
run the CLI locally or host the web app on a private network.

[Quick start](#quick-start) · [Screenshots](#screenshots) · [Security](docs/security.md) · [Deployment](docs/deployment.md) · [Recovery](docs/backup-recovery.md) · [Changelog](CHANGELOG.md)

> **Educational project.** My Vault has not had an independent security audit.
> Try it with dummy credentials. Keep a separate recovery method for important
> accounts and a verified backup of the encrypted file.

## What you can do

- Create an encrypted vault and change its master password.
- Add, edit, search and delete saved logins. Star frequently used entries.
- Generate a password when creating or updating an entry.
- Reveal or copy a password on demand. Clear the clipboard yourself after use.
- Switch between light and dark themes on desktop or mobile.

## Screenshots

All screenshots were captured using a separate demonstration vault containing
fictional accounts and randomly generated passwords.

### Dashboard

![My Vault dashboard in dark mode](docs/images/dashboard-dark.png)

<details>
<summary><strong>View more screenshots</strong></summary>

### Light Mode Dashboard

![My Vault dashboard in light mode](docs/images/dashboard-light.png)

### Vault Authentication

|                            Light Mode                             |                            Dark Mode                            |
| :---------------------------------------------------------------: | :-------------------------------------------------------------: |
| ![Unlock vault in light mode](docs/images/unlock-vault-light.png) | ![Unlock vault in dark mode](docs/images/unlock-vault-dark.png) |

### Password Management

|                      Add Password and Password Generator                       |                           Change Master Password                           |
| :----------------------------------------------------------------------------: | :------------------------------------------------------------------------: |
| ![Add password with built-in password generator](docs/images/add-password.png) | ![Change master password securely](docs/images/change-master-password.png) |

### Mobile Interface

The responsive dashboard adapts to smaller screens with a single-column
layout and touch-friendly controls.

<p align="center">
  <img src="docs/images/dashboard-mobile.png" alt="My Vault mobile dashboard in dark mode" width="320">
</p>

</details>

## Quick start

Use a **fresh working copy** on Linux with Python 3.11 and virtual environment
support. Run the commands from the directory containing `main.py`. If you already
run My Vault as a service, use a different checkout for this exercise.

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

### Try the CLI

```bash
python main.py
```

Choose **Create Vault**, enter a unique test passphrase of at least 12 characters,
and add a dummy entry. Lock the vault and exit the CLI before opening the web app.

### Try the web interface

For a local demonstration on the same computer, run the included Gunicorn
configuration from the activated environment.

```bash
gunicorn -c gunicorn.conf.py 'web:create_app()'
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) on that computer.
Use the master password from the CLI exercise, or select **Create Vault** if
this is your first run. Stop the foreground server with `Ctrl+C` when finished.

For a separate browser device, follow the [HTTPS setup](docs/deployment.md).
The web app sets secure cookies. Use trusted HTTPS if a browser rejects the
loopback session or blocks clipboard access.

## How it works

```text
Terminal menu ──────────────────────────┐
                                        ├── VaultManager ── encrypted vault.dat
Browser ── HTTPS ── Nginx ── Flask ─────┘
                           (Gunicorn)
```

The default vault is `data/vault.dat`. The manager derives a key from the master
password using PBKDF2-HMAC-SHA256 and encrypts the serialised entries with
AES-256-GCM. The web server handles decrypted entries while unlocked, so the
host must be trusted.

### Operating limits

- **Single writer.** Close the CLI before running the web service against the
  same vault. Separate processes can overwrite one another's changes.
- **One web session.** Unlocking in a different browser replaces the previous
  session. Run one Gunicorn worker because session state lives in memory.
- **Inactivity.** The configured web service locks after 10 minutes without
  qualifying activity. Routine session checks do not extend the deadline.
- **Recovery.** There is no master password reset. A backup needs the master
  password in use when that copy was made.
- **Network.** The tested deployment uses a private network and a local
  certificate authority. See the [certificate limitations](docs/security.md)
  before using another client.

## Verification

```bash
python -m pytest -q
```

The last recorded run passed **220 tests**. Earlier release checks also covered
a dummy vault backup and restore, cross-version encryption compatibility,
a service restart, and session invalidation in the browser.

## Documentation

| Guide                                          | What you'll find                                            |
| ---------------------------------------------- | ----------------------------------------------------------- |
| [Architecture](docs/architecture.md)           | Project layout, components and vault file format            |
| [Security](docs/security.md)                   | Encryption, session handling, rate limiting and limitations |
| [Deployment](docs/deployment.md)               | Installation, CLI, Gunicorn, Nginx, HTTPS and systemd       |
| [Backup and recovery](docs/backup-recovery.md) | How to verify an encrypted copy and practise restoring it   |
| [Testing](docs/testing.md)                     | Automated tests, manual checks and development workflow     |
| [Changelog](CHANGELOG.md)                      | CLI release and unreleased web changes                      |

## Project background

I built My Vault to practise Python, Linux administration and web security in a
homelab. I started with a CLI, then added Flask routes and a browser interface
that reuse the vault manager. The web frontend uses HTML, CSS, vanilla JavaScript
and locally served icons.

## Future Roadmap

Possible future improvements include:

- Encrypted backup rotation
- Import/export
- Additional password-generator options
- Docker deployment
- Additional frontend tests
- Additional accessibility improvements
- Browser-extension integration
- Optional encrypted synchronisation

## License

My Vault Password Manager is released under the [MIT License](LICENSE).

Copyright (c) 2026 Prabin Shrestha.

You may use, modify and distribute the original project code in accordance
with the MIT License.

Third-party libraries, icons and trademarks retain their respective
licences and usage restrictions.

See [Third-Party Notices](THIRD_PARTY_NOTICES.md) for additional
attribution and licensing information.
