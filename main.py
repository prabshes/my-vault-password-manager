from core.crypto import generate_salt, generate_nonce

salt = generate_salt()
nonce = generate_nonce()

print("Salt:", salt)
print("Salt Length:", len(salt))

print()

print("Nonce:", nonce)
print("Nonce Length:", len(nonce))
