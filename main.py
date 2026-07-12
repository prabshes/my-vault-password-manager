from core.vault import Vault

vault = Vault()

vault.add_entry(
    website="github.com",
    username="prabin",
    password="Secret123!"
)

vault.add_entry(
    website="gmail.com",
    username="demo@example.com",
    password="AnotherPassword!"
)

print(vault.to_json())
