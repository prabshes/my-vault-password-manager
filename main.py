from core.manager import create_vault, unlock_vault
from core.vault import Vault

password = input("Master Password: ")

# Create a new vault
vault = Vault()

vault.add_entry(
    website="github.com",
    username="prabin",
    password="Secret123!"
)

create_vault(
    password,
    vault.to_json()
)

print("\nVault saved successfully!")

# Unlock the vault
loaded_vault = unlock_vault(password)

print("\nVault unlocked!")

print("\nStored Entries:\n")

for entry in loaded_vault.list_entries():
    print(f"Website : {entry.website}")
    print(f"Username: {entry.username}")
    print(f"Password: {entry.password}")
    print("-" * 30)
