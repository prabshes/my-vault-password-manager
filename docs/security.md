# Security

[Back to My Vault](../README.md)

## Important Security Disclaimer

This project is intended for learning and local development.

It has not received a professional security audit.

Do not describe it as guaranteed secure or production-ready.

Do not use it as the only storage location for critical real-world credentials until the design and implementation have been independently reviewed.

Always keep a secure backup of the encrypted vault file.

The Flask development server should not be exposed directly to the public internet.

## Security Design

My Vault uses multiple layers of security controls covering encrypted storage, authentication, browser sessions, API access, and deployment configuration.

### Cryptographic Design

| Component                      | Implementation                            |
| ------------------------------ | ----------------------------------------- |
| Encryption algorithm           | AES-256-GCM                               |
| Key derivation function        | PBKDF2-HMAC-SHA256                        |
| PBKDF2 iterations              | 600,000                                   |
| Encryption key length          | 32 bytes (256 bits)                       |
| Salt length                    | 16 bytes (128 bits)                       |
| Nonce length                   | 12 bytes (96 bits)                        |
| Minimum master password length | 12 characters                             |
| Randomness source              | Operating system cryptographic randomness |
| Vault file permissions         | `0600` on the tested Linux deployment     |
| Vault directory permissions    | `0700` on the tested Linux deployment     |

### Encryption Process

The master password is used to derive an encryption key through PBKDF2-HMAC-SHA256.

```text
Master Password
       +
Random Salt
       |
       v
PBKDF2-HMAC-SHA256
600,000 iterations
       |
       v
256-bit Encryption Key
       |
       v
AES-256-GCM Encryption
       |
       v
Encrypted Vault File
```

A randomly generated salt is created when a new vault is created or the master password is changed.

A fresh nonce is generated whenever the vault is saved.

AES-GCM provides authenticated encryption, allowing the application to detect authentication failures caused by conditions such as:

- Incorrect master passwords
- Incorrect encryption keys
- Modified ciphertext
- Corrupted encrypted data
- Incorrect nonces

The master password and derived encryption key are not saved as part of the encrypted vault file.

### Vault saves and failed writes

On Linux, My Vault requests `0700` when it creates the vault directory.
It leaves existing directory permissions unchanged. Check those permissions
when deploying to an existing directory.

My Vault writes the encrypted data to a uniquely named private file in the
same directory. It flushes the file, calls `os.fsync()` and closes it before
using `os.replace()` to atomically replace the vault file.

If a write fails before replacement, the previous file stays in place and
My Vault attempts to remove the temporary file. If an entry cannot be saved,
`VaultManager` restores the previous entries in memory. It activates a new
vault or a new master password only after the save succeeds.

A sudden shutdown can interrupt cleanup. Keep a separate
[verified backup](backup-recovery.md) for recovery.

### Vault Locking and Memory Management

When the vault is locked, `VaultManager` releases its references to:

- Decrypted vault contents
- The active encryption key
- The active salt

The web interface also clears sensitive application state and returns to the unlock screen.

Python's memory management does not guarantee immediate or secure overwriting of previously allocated memory. Releasing references should therefore not be interpreted as guaranteed memory zeroisation.

### Master Password Rotation

My Vault supports changing the master password through both the CLI and web interface.

The web-based master password change workflow includes:

- Active browser session validation
- CSRF token validation
- Current master password verification
- New master password validation
- New master password confirmation
- Generation of a new random salt
- Derivation of a new encryption key
- Re-encryption of existing vault contents

The password rotation implementation is designed to preserve the previous in-memory encryption state if saving the updated vault fails.

Automated tests verify that:

- Incorrect current master passwords are rejected.
- Invalid replacement passwords are rejected.
- Existing vault entries are preserved.
- The previous master password no longer unlocks the updated vault.
- The new master password successfully unlocks the updated vault.
- A failed save preserves the previous encryption state.

Existing backup files remain encrypted using the master password that was active when those backups were created.

## Web Application Security

### Backend Architecture

The Flask web application uses the existing `VaultManager` to perform vault operations.

The browser communicates with the backend through authenticated API requests.

Important design decisions include:

- The encrypted vault file is never served directly to the browser.
- Entry-list responses exclude plaintext account passwords.
- Saved passwords are retrieved separately when required for reveal or copy operations.
- Editing an entry does not automatically retrieve its existing plaintext password.
- Leaving the password field blank during editing preserves the existing password.
- Passwords are not included in application URLs.
- State-changing operations use POST, PUT, or DELETE requests.
- Automated web tests use temporary vault files.

During an unlocked web session, the backend holds decrypted vault data in application memory.

The server must therefore be treated as a trusted component of the application.

### Browser Session Authentication

My Vault uses authenticated browser sessions in addition to the encrypted vault state.

Access to protected vault operations requires:

- An unlocked vault
- An authenticated browser session
- A matching active server-side session identifier
- A session that has not exceeded its inactivity timeout

The application generates a cryptographically random session identifier after successful authentication.

### Single Active Session

My Vault supports one active authenticated web session at a time.

When another browser or independent browser session successfully unlocks the vault, the newly authenticated session replaces the previous session.

```text
Browser A unlocks My Vault
            |
            v
Browser A becomes active
            |
            v
Browser B unlocks My Vault
            |
            v
Browser B becomes active
            |
            v
Browser A loses authorised access
```

The previous session can no longer perform protected vault operations.

Frontend session monitoring detects the invalid session and returns the affected browser to the unlock screen.

An invalidated session cannot extend the active session's inactivity timer or lock the newly authenticated session.

### Automatic Inactivity Locking

My Vault enforces a 10-minute inactivity timeout for authenticated web sessions.

Session activity is tracked on the server.

The application uses two complementary enforcement mechanisms:

1. Request-based timeout validation.
2. A dedicated background session monitor in the Gunicorn deployment.

The background monitor allows expired vault sessions to be locked even when no additional browser requests are received.

When inactivity exceeds the configured timeout:

1. The active browser session is invalidated.
2. The server-side session identifier is cleared.
3. The server-side activity timestamp is cleared.
4. `VaultManager` locks the vault.
5. References to decrypted vault data and encryption keys are released.
6. The frontend returns to the unlock screen when it detects the expired session.

The master password must be entered again to continue accessing the vault.

Routine session status checks do not refresh the server-side inactivity timer.

Requests rejected because of missing or invalid CSRF tokens do not refresh
the inactivity timer. Activity is refreshed after the required session and
CSRF checks pass.

### Background Session Monitor

The Gunicorn configuration starts a dedicated session monitor inside the application worker.

The monitor:

- Periodically checks the active session's inactivity deadline.
- Operates independently of browser requests.
- Uses synchronised access to shared vault state.
- Locks expired vault sessions.
- Stops during normal worker shutdown.

A reentrant lock (`threading.RLock`) coordinates access between request processing and the background monitor.

The current deployment uses a single synchronous Gunicorn worker because vault and session state are maintained in process memory.

Running multiple independent workers would require a different approach to shared state and synchronisation.

### Frontend Session Monitoring

The browser periodically checks the server-side session status.

Additional checks occur when:

- The browser window regains focus.
- A background tab becomes visible.
- A cached page is restored.

The frontend also responds to network disconnection events and session verification failures.

When the local session is cleared, the interface removes or resets sensitive application state, including:

- Loaded password entries
- Rendered password cards
- Search input
- Temporary form data
- Master password input
- Active CSRF token
- Session monitoring timers

Session generation tracking helps prevent delayed responses from previous sessions from repopulating sensitive interface data.

Clearing the browser interface does not guarantee immediate server-side locking during a network failure. The server-side inactivity monitor remains responsible for enforcing the timeout.

### Session Cookie Security

Flask session cookies are configured with the following attributes:

| Attribute         | Purpose                                                 |
| ----------------- | ------------------------------------------------------- |
| `Secure`          | Restricts cookie transmission to secure connections     |
| `HttpOnly`        | Prevents direct JavaScript access to the session cookie |
| `SameSite=Strict` | Restricts cross-site cookie transmission                |

The session cookie does not contain:

- The master password
- The vault encryption key
- Decrypted vault contents
- Saved account passwords

The Flask application generates a random session signing secret during startup.

Restarting the application invalidates existing authenticated browser sessions.

### Cross-Site Request Forgery Protection

My Vault implements Cross-Site Request Forgery (CSRF) protection for authenticated state-changing vault operations.

A cryptographically random CSRF token is generated when an authenticated session is established.

The frontend includes this token in protected requests using the following HTTP header:

```text
X-CSRF-Token
```

Protected operations include:

- Locking the vault
- Creating password entries
- Updating password entries
- Deleting password entries
- Changing the master password

The server validates the supplied token using Python's `secrets.compare_digest()` function.

Authenticated requests requiring CSRF protection are rejected when the supplied token is missing or invalid.

```text
HTTP 403 Forbidden
```

The frontend clears its CSRF token when the vault session is cleared.

### Authentication Rate Limiting

My Vault implements shared authentication rate limiting to reduce repeated online password-guessing attempts.

The rate limiter is applied to sensitive authentication workflows, including vault unlocking and current master password verification during password changes.

The implementation includes:

- Failed authentication attempt tracking
- A 60-second lockout after five failed attempts by default
- Automatic lockout expiry
- Failure counter reset following successful authentication
- Protection against blocked attempts indefinitely extending an existing lockout

Rate limiting is maintained in application memory and follows the current single-user deployment model.

Online rate limiting does not protect against offline password-guessing attempts against a stolen encrypted vault file.

A strong, unique master password remains essential.

Blocked authentication requests return HTTP 429 with a `Retry-After` header and a `retry_after` value in seconds.

### Browser Security Headers

The Flask application applies browser security headers to reduce exposure to common web application risks.

| Header                            | Purpose                                                               |
| --------------------------------- | --------------------------------------------------------------------- |
| `Content-Security-Policy`         | Restricts permitted resource sources and browser behaviour            |
| `X-Content-Type-Options: nosniff` | Reduces MIME-type sniffing risks                                      |
| `X-Frame-Options: DENY`           | Prevents framing of application pages                                 |
| `Referrer-Policy: no-referrer`    | Prevents referrer information from being transmitted                  |
| `Permissions-Policy`              | Restricts unnecessary browser capabilities                            |
| `Cache-Control: no-store`         | Instructs clients and intermediaries not to store sensitive responses |

The Content Security Policy restricts executable JavaScript and stylesheets to locally hosted resources.

The policy does not require `unsafe-inline` or `unsafe-eval`.

Static frontend assets retain normal caching behaviour.

### Protected API Responses

The application uses HTTP response codes to communicate authentication and security-related conditions.

| HTTP Status             | Description                             |
| ----------------------- | --------------------------------------- |
| `200 OK`                | Successful request                      |
| `400 Bad Request`       | Invalid request data                    |
| `403 Forbidden`         | Failed authorisation or CSRF validation |
| `423 Locked`            | Locked vault or invalid vault session   |
| `429 Too Many Requests` | Authentication rate limit reached       |

Unauthenticated status requests can determine whether a vault exists and whether the requesting browser has an authenticated session.

They do not receive saved password entries or the active authenticated session's CSRF token.

### HTTPS and Deployment Security

The tested Linux deployment uses the following architecture:

```text
Web Browser
     |
     | HTTPS
     v
Nginx Reverse Proxy
     |
     | Localhost HTTP
     v
Gunicorn
     |
     v
Flask Application
     |
     v
VaultManager
     |
     v
Encrypted Vault Storage
```

Deployment security measures include:

- HTTPS termination through Nginx
- Gunicorn bound to the loopback interface
- A dedicated non-root service account
- Restricted vault file and directory permissions
- systemd service hardening
- Restricted filesystem write access
- Private temporary directories
- Kernel and privilege restrictions
- A single application worker
- Disabled unused Gunicorn control socket

The homelab deployment uses a locally issued HTTPS certificate.

Client devices must trust the issuing certificate authority.

The tested local certificate does not advertise certificate revocation distribution points or an OCSP responder. Clients requiring strict revocation verification may reject the connection.

Certificate revocation checking should not be globally disabled to work around this limitation.

The application is intended for use within a trusted private network. Direct public internet exposure is outside the current deployment design.

## Clipboard Note

The dashboard uses the browser Clipboard API. Copying depends on browser
permissions and the connection's security context. My Vault displays a reminder
after copying a password. It does not automatically clear the system clipboard.

Clear sensitive clipboard contents after use. Locking the vault cannot remove
copies held by clipboard history, synchronisation services or other applications.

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

Review tracked files and commit history before publishing. Ignore rules do not remove previously tracked content.

Do not commit:

- Real master passwords
- Real saved passwords
- API keys
- Tokens
- Private keys
- Environment secrets
- Real encrypted vault data

Test credentials in the automated test suite are deliberately fake.

## Current Limitations

- The CLI and web service are separate processes. Avoid concurrent writes to the same file.
- Web session and rate-limit state live in a single worker and reset on restart.
- There is no forgotten-password recovery, automatic backup rotation or cloud sync.
- There is no multi-user access model, browser extension or import/export workflow.
- An unlocked server or compromised client can expose sensitive information.
- The project has not undergone an independent professional security audit.
