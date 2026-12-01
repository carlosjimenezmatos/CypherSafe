
import os
import base64

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from argon2.low_level import hash_secret_raw, Type
from cryptography.fernet import Fernet


password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID
)


# Hash the master password
def hash_password(password: str) -> str:
    return password_hasher.hash(password)


# Verify the master password
def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return password_hasher.verify(stored_hash, password)
    except (VerificationError, InvalidHashError):
        return False


# Generate a random salt
def generate_salt() -> bytes:
    return os.urandom(16)


# Derive an encryption key from the master password
def derive_key(password: str, salt: bytes) -> bytes:
    raw_key = hash_secret_raw(
        secret=password.encode("utf-8"),
        salt=salt,
        time_cost=3,
        memory_cost=65536,
        parallelism=4,
        hash_len=32,
        type=Type.ID
    )

    return base64.urlsafe_b64encode(raw_key)


# Encrypt a saved password
def encrypt_password(password: str, key: bytes) -> bytes:
    cipher = Fernet(key)
    return cipher.encrypt(password.encode("utf-8"))


# Decrypt a saved password
def decrypt_password(encrypted_password: bytes, key: bytes) -> str:
    cipher = Fernet(key)
    return cipher.decrypt(encrypted_password).decode("utf-8")
