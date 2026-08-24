from cryptography.fernet import Fernet
from cryptography.fernet import InvalidToken


import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC



# pw
password = input("what is your password: ")
text = input("what to decrypt: ")

salt = b"unique_static_salt" 

kdf = PBKDF2HMAC(
    algorithm=hashes.SHA256(),
    length=32,
    salt=salt,
    iterations=480000,
)
password_key = base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8')))
cipher_suite = Fernet(password_key)

#newdata = cipher_suite.encrypt(text.encode('utf-8'))

#print(f"OUTPUT: {newdata}")

#newdata2 = cipher_suite.decrypt(newdata)
clean_text = text.strip()
# 2. Check if the user pasted the "b'...' " wrapper, and strip it out
if clean_text.startswith("b'") and clean_text.endswith("'"):
    clean_text = clean_text[2:-1]
elif clean_text.startswith('b"') and clean_text.endswith('"'):
    clean_text = clean_text[2:-1]

token_bytes = clean_text.encode('ascii')

# 4. Decrypt the cleaned bytes
newdata2 = cipher_suite.decrypt(token_bytes)
print(f"DECRYPT: {newdata2.decode('utf-8')}")