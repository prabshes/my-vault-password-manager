# Backup and recovery

[Back to My Vault](../README.md)

## Backup Warning

The encrypted vault is normally stored at:

```text
data/vault.dat
```

Keep a secure backup of this file.

If the vault file is deleted or damaged and no backup exists, stored password entries may be permanently lost.

A forgotten master password cannot currently be recovered because the master password is not stored.

## Make and verify a backup

1. Finish any edits. Lock the vault, close the CLI and stop other writers.
2. Copy the encrypted file to a private backup location outside the repository.
   Keep an additional copy on a separate device. Restrict access to the owner.
3. Compare the copy against the original while the vault is unchanged.
4. Practise restoring to a separate location before relying on the backup.

For example, from the project root on Linux, set `BACKUP_PARENT` to a private,
existing directory on your backup device. This example creates a fresh directory
and refuses to proceed if the source is empty.

```bash
(
    set -eu
    umask 077
    test -s data/vault.dat
    test -d "${BACKUP_PARENT:?Set BACKUP_PARENT to your private backup directory}"
    copy_dir=$(mktemp -d "$BACKUP_PARENT/my-vault.XXXXXXXX")
    install -m 600 data/vault.dat "$copy_dir/vault.dat"
    cmp data/vault.dat "$copy_dir/vault.dat"
    printf 'Verified copy in %s\n' "$copy_dir"
)
```

A successful comparison confirms that the bytes matched at that point.
It does not test whether you can unlock the copy.

## Practise recovery without replacing the live vault

Use a trusted local terminal and the project's virtual environment. Set
`BACKUP_FILE` to the full path of the encrypted backup. The following exercise
reads a temporary copy and does not display entries or save changes.

```bash
python - "${BACKUP_FILE:?Set BACKUP_FILE to the backup file}" <<'PYTHON'
import sys
from getpass import getpass
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from core.manager import VaultManager

with TemporaryDirectory() as folder:
    restored = Path(folder) / "restored.dat"
    copyfile(sys.argv[1], restored)
    manager = VaultManager(restored)
    try:
        manager.unlock(getpass("Master password for this backup: "))
        print("Backup opened. Entry count:", len(manager.list_passwords()))
    finally:
        manager.lock()
PYTHON
```

Confirm that the count matches the expected snapshot. For a full recovery drill,
use a dummy vault and verify all fields of a known entry.

## Recover a live deployment

Stop the service and close all CLI sessions first. Preserve the current file
separately, even if it appears damaged. Verify the chosen backup in isolation.
Restore it to the configured vault path with the service account as owner.
On the tested Linux host the directory uses mode `0700` and the file `0600`.
Restart the service, unlock with the password for that snapshot and check the
entries before resuming edits.

Restoring an older snapshot loses later changes. Changing the master password
does not re-encrypt existing backups. Keep a tested backup made after rotation.
