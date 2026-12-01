
import unittest

from cryptography.fernet import InvalidToken

from security import (
    hash_password,
    verify_password,
    generate_salt,
    derive_key,
    encrypt_password,
    decrypt_password
)


class TestSecurity(unittest.TestCase):

    def setUp(self):
        self.master_password = "TestMasterPassword123!"
        self.salt = generate_salt()
        self.key = derive_key(
            self.master_password,
            self.salt
        )

    def test_password_hashing(self):
        hashed = hash_password(self.master_password)
        self.assertNotEqual(hashed, self.master_password)

    def test_correct_password(self):
        hashed = hash_password(self.master_password)
        self.assertTrue(
            verify_password(self.master_password, hashed)
        )

    def test_incorrect_password(self):
        hashed = hash_password(self.master_password)
        self.assertFalse(
            verify_password("WrongPassword", hashed)
        )

    def test_unique_salts(self):
        self.assertNotEqual(
            generate_salt(),
            generate_salt()
        )

    def test_key_derivation(self):
        second_key = derive_key(
            self.master_password,
            self.salt
        )
        self.assertEqual(self.key, second_key)

    def test_encryption(self):
        password = "ExamplePassword123!"
        encrypted = encrypt_password(password, self.key)

        self.assertNotEqual(
            encrypted,
            password.encode("utf-8")
        )

    def test_decryption(self):
        password = "ExamplePassword123!"
        encrypted = encrypt_password(password, self.key)
        decrypted = decrypt_password(encrypted, self.key)

        self.assertEqual(password, decrypted)

    def test_wrong_encryption_key(self):
        encrypted = encrypt_password(
            "ExamplePassword123!",
            self.key
        )

        wrong_key = derive_key(
            "WrongMasterPassword",
            self.salt
        )

        with self.assertRaises(InvalidToken):
            decrypt_password(encrypted, wrong_key)


if __name__ == "__main__":
    unittest.main()
