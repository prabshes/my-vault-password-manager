# Installation and deployment

[Back to My Vault](../README.md)

Use a fresh checkout with dummy entries for local experiments. Replace `REPOSITORY-URL`, `SERVER-IP` and path placeholders with your own values. Keep private keys outside the repository.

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

## Installation

Clone or copy the repository:

```bash
git clone "REPOSITORY-URL" my_vault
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
- Viewing passwords# Installation and deployment

[Back to My Vault](../README.md) · [Security](security.md) · [Backup and recovery](backup-recovery.md)

Choose one path for each checkout.

- **Local demo** — run the CLI or a foreground server with dummy credentials.
- **Private Linux service** — use a dedicated service account, Gunicorn, systemd and Nginx.

> These examples are for a fresh installation. If My Vault is already running,
> skip to [Deployment checks](#deployment-checks). Keep your existing service,
> certificate files and data directory. Never run two writers against the same vault.

## Requirements

The tested environment uses Python 3.11 on Linux. Install Git, Python with
`venv` support and pip. The service example also needs systemd, Nginx, curl
and a trusted TLS certificate for the address clients use.

Gunicorn runs on Linux or WSL. A Windows PC can access the Linux service
through a browser. Use Bash for the commands below.

## Local demo

Replace `REPOSITORY-URL` with the Git clone URL. Use a regular user account.

```bash
git clone "REPOSITORY-URL" my_vault
cd my_vault
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

### CLI

```bash
python main.py
```

Create a test vault or unlock an existing test vault. The CLI supports adding,
viewing, searching, editing and deleting entries, generating passwords and
changing the master password. Lock the vault and exit before starting the web app.

### Web interface

Run one of the following commands at a time. Stop the foreground server with
`Ctrl+C` before switching.

For local development with Flask, use loopback only.

```bash
python -m flask --app web:create_app run --host=127.0.0.1 --port=5000
```

To exercise the background inactivity monitor, use the supplied Gunicorn configuration.

```bash
gunicorn -c gunicorn.conf.py 'web:create_app()'
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) on the same machine.
The Flask development command does not run the Gunicorn worker hooks.
Use trusted HTTPS if the browser blocks secure cookies or clipboard access.

The configuration uses one synchronous worker bound to loopback. Its 30-second
worker timeout is separate from the 10-minute vault inactivity timeout.
Multiple workers would have independent vault and session state.

## Private Linux service

```text
Browser → HTTPS on port 8443 → Nginx → HTTP on 127.0.0.1:5000 → Gunicorn → Flask
```

This example assumes a new Debian-style host. It uses `/opt/my_vault` as an
example path. If you choose another location, change every reference before
creating the virtual environment. Choose a path outside home directories that
the service account can traverse. Keep the source and virtual environment
readable but not writable by the service account.

### 1. Prepare a fresh checkout

Run this section as a regular deployment user with sudo access. Use an unused
directory and an unused service account name. Replace `REPOSITORY-URL` first.

```bash
(
    set -eu
    umask 022
    test ! -e /opt/my_vault
    sudo install -d -m 0755 -o "$(id -un)" -g "$(id -gn)" /opt/my_vault
    git clone "REPOSITORY-URL" /opt/my_vault
    cd /opt/my_vault
    python3 -m venv venv
    venv/bin/python -m pip install -r requirements.txt
    venv/bin/python -m pip check
)
```

Continue only if installation succeeded. Create the service account and a
private data directory. The service needs directory write access because
saving the vault uses a temporary file and a replacement operation.

```bash
cd /opt/my_vault
sudo useradd --system --user-group --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin myvault
sudo install -d -o myvault -g myvault -m 0700 /opt/my_vault/data
```

### 2. Initialise the vault privately

Before enabling network access, create the vault from a trusted terminal.
Use the service account so the file has the correct owner. Enter the master
password at the prompt. If migrating an existing vault, follow the
[recovery guide](backup-recovery.md) instead of creating a new one.

```bash
cd /opt/my_vault
sudo -u myvault /opt/my_vault/venv/bin/python main.py
```

Lock the vault and exit the CLI. Verify that `data/vault.dat` exists and is
owned by `myvault` before starting the service. Stop if creation failed.

```bash
sudo stat -c '%a %U:%G %n' data/ data/vault.dat
```

Expected permissions are `700 myvault:myvault` for the directory and
`600 myvault:myvault` for the file.

### 3. Configure systemd

Create `/etc/systemd/system/my-vault.service` as an administrator.
The example combines the service and hardening settings in one file.
An existing deployment may keep the hardening settings in a separate drop-in.

```ini
[Unit]
Description=My Vault Password Manager
After=network.target
RequiresMountsFor=/opt/my_vault

[Service]
Type=simple
User=myvault
Group=myvault
WorkingDirectory=/opt/my_vault
Environment=PYTHONDONTWRITEBYTECODE=1
UMask=0077
ExecStart=/opt/my_vault/venv/bin/gunicorn -c gunicorn.conf.py "web:create_app()"
Restart=on-failure
RestartSec=3
NoNewPrivileges=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectSystem=strict
ProtectHome=yes
ProtectClock=yes
ProtectHostname=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
CapabilityBoundingSet=
AmbientCapabilities=
RestrictSUIDSGID=yes
RestrictRealtime=yes
RestrictNamespaces=yes
LockPersonality=yes
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
ReadWritePaths=/opt/my_vault/data

[Install]
WantedBy=multi-user.target
```

Check the unit before enabling it. Stop any foreground server using port 5000.

```bash
sudo systemd-analyze verify /etc/systemd/system/my-vault.service &&
sudo systemctl daemon-reload &&
sudo systemctl enable --now my-vault
```

Check the service and the local status endpoint before configuring Nginx.

```bash
systemctl is-active my-vault
curl -q -fsS http://127.0.0.1:5000/api/vault/status
```

A fresh request should report an existing, locked vault. If the service
cannot find the vault, check the working directory and file ownership before
allowing browser access.

### 4. Configure Nginx and trusted HTTPS

Use a TLS certificate whose Subject Alternative Name matches the server IP
or DNS name. Install the server certificate chain and matching private key
outside the repository. Restrict access to the server key. If using a private
CA, verify its public certificate before trusting it on clients. Keep the CA
private key separate from the server and clients.

Restrict incoming connections to trusted clients using the host or network
firewall. Replace `SERVER-IP` with the server's private IPv4 address and adjust
the certificate paths. The example assumes the chosen address and port are
available. Verify which configuration directory your Nginx installation
includes before creating a file such as `/etc/nginx/conf.d/my-vault.conf`.
On managed NAS systems, avoid editing generated configuration files.

```nginx
server {
    listen SERVER-IP:8443 ssl;
    server_name SERVER-IP;
    server_tokens off;

    ssl_certificate     /etc/nginx/tls/my-vault-fullchain.pem;
    ssl_certificate_key /etc/nginx/tls/my-vault.key;
    ssl_protocols TLSv1.2 TLSv1.3;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $http_host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Test the configuration before applying it. For an existing Nginx instance,
reload only after the test succeeds. On a fresh installation, enable the
service at boot as well.

```bash
sudo nginx -t &&
sudo systemctl enable --now nginx &&
sudo systemctl reload nginx
```

Open `https://SERVER-IP:8443/` on a trusted client. Resolve certificate warnings
before entering any credentials. The tested private certificate lacks advertised
revocation endpoints. See the [certificate limitations](security.md).

## Deployment checks

On the server, check the service settings and listeners.

```bash
systemctl is-enabled my-vault nginx
systemctl is-active my-vault nginx
systemctl show my-vault -p User -p Group -p ProtectSystem -p ReadWritePaths
sudo ss -ltnp | grep -E ':(5000|8443)\b'
```

Expect both services to be enabled and active. Gunicorn should listen on
`127.0.0.1:5000`. Check the firewall separately to confirm which clients can reach Nginx.

From a trusted client with curl and a trusted certificate chain, replace
`SERVER-IP` below. These requests discard the response bodies and send no
browser session cookie.

```bash
curl -q -sS -o /dev/null -w 'Status: %{http_code}\n' https://SERVER-IP:8443/api/vault/status
curl -q -sS -o /dev/null -w 'Entries: %{http_code}\n' https://SERVER-IP:8443/api/vault/entries
```

Expect HTTP 200 for status and HTTP 423 for entries. An HTTP code of 000
indicates that curl did not receive an HTTP response. Inspect the error,
including certificate validation, before proceeding.

## Service maintenance

Use `sudo systemctl status my-vault` to inspect the service. Check recent logs
with `sudo journalctl -u my-vault -n 30 --no-pager`. Redact identifiers before
sharing diagnostic output.

Stop the service before working on the same vault from the CLI. Use the
service account for vault operations, then exit the CLI before restarting.
After changing a unit file, run `sudo systemctl daemon-reload` before restarting.
Restarting My Vault invalidates existing browser sessions.

See [testing](testing.md) for browser checks and the [recovery guide](backup-recovery.md)
for backup verification.

- Searching
- Editing
- Deleting
- Generating passwords
- Changing the master password
- Saving
- Locking the vault

## Running the Web Interface

### Development Server

For local development on a separate test checkout, bind Flask to loopback.

```bash
python -m flask --app web:create_app run --host=127.0.0.1 --port=5000
```

Use one server at a time. The Gunicorn hooks start the background session
monitor in the tested deployment. The standalone Flask command does not run
those hooks. Use the Gunicorn configuration for timeout and deployment tests.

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

## Deployment checks

The tested setup runs Gunicorn on loopback with one synchronous worker behind
Nginx. Use a dedicated service account and grant write access to the data
directory. Keep the certificate authority's private key off client devices.

```bash
systemctl is-enabled my-vault nginx
systemctl is-active my-vault nginx
systemctl show my-vault -p User -p Group -p ProtectSystem -p ReadWritePaths
stat -c '%a %U:%G %n' data/ data/vault.dat
```

After creating a vault, check that an independent signed-out client receives
HTTP 423 from the entries endpoint. Use the trusted HTTPS address for your
deployment. Verify the certificate and expected hostname or IP before signing in.

See [security and local certificate limitations](security.md) and
[backup and recovery](backup-recovery.md).
