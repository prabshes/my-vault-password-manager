from core.manager import create_vault


password = input("Master Password: ")

text = input("Text to encrypt: ")

result = create_vault(password, text)

print("\nVault created successfully!")

print("Salt Length :", len(result["salt"]))
print("Nonce Length:", len(result["nonce"]))
print("Key Length  :", len(result["key"]))

print("\nCiphertext:")
print(result["ciphertext"])
