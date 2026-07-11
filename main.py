from core.crypto import (
    generate_salt,
    generate_nonce,
    derive_key,
    encrypt,
    decrypt
)

password = input("Enter master password: ")
plaintext = input("Enter text to encrypt: ")

salt = generate_salt()
nonce = generate_nonce()

key = derive_key(password, salt)

ciphertext = encrypt(plaintext, key, nonce)

decrypted_text = decrypt(ciphertext, key, nonce)

print("\n----- Results -----")
print("Salt Length :", len(salt))
print("Nonce Length:", len(nonce))
print("Key Length  :", len(key))

print("\nCiphertext:")
print(ciphertext)

print("\nDecrypted Text:")
print(decrypted_text)
