#include "security.h" 

#include <argon2.h>
#include <openssl/evp.h>
#include <openssl/rand.h>

#include <memory>
#include <stdexcept>

namespace {

constexpr uint32_t TIME_COST = 3;
constexpr uint32_t MEMORY_COST = 65536;
constexpr uint32_t PARALLELISM = 4;

constexpr int SALT_LENGTH = 16;
constexpr int KEY_LENGTH = 32;
constexpr int NONCE_LENGTH = 12;
constexpr int TAG_LENGTH = 16;

using CipherContext = std::unique_ptr<
    EVP_CIPHER_CTX,
    decltype(&EVP_CIPHER_CTX_free)
>;

QByteArray randomBytes(int length)
{
    QByteArray result(length, '\0');

    if (RAND_bytes(
        reinterpret_cast<unsigned char*>(result.data()),
        length
    ) != 1) {
        throw std::runtime_error(
            "Secure random generation failed."
        );
    }

    return result;
}

void requireSuccess(int result)
{
    if (result != 1) {
        throw std::runtime_error(
            "Cryptographic operation failed."
        );
    }
}

}

QString Security::hashPassword(const QString& password)
{
    const QByteArray input = password.toUtf8();
    const QByteArray salt = generateSalt();

    char encoded[512] = {};

    int result = argon2id_hash_encoded(
        TIME_COST,
        MEMORY_COST,
        PARALLELISM,
        input.constData(),
        input.size(),
        salt.constData(),
        salt.size(),
        KEY_LENGTH,
        encoded,
        sizeof(encoded)
    );

    if (result != ARGON2_OK) {
        throw std::runtime_error(
            "Password hashing failed."
        );
    }

    return QString::fromLatin1(encoded);
}

bool Security::verifyPassword(
    const QString& password,
    const QString& storedHash
)
{
    const QByteArray input = password.toUtf8();
    const QByteArray hash = storedHash.toLatin1();

    return argon2id_verify(
        hash.constData(),
        input.constData(),
        input.size()
    ) == ARGON2_OK;
}

QByteArray Security::generateSalt()
{
    return randomBytes(SALT_LENGTH);
}

QByteArray Security::deriveKey(
    const QString& password,
    const QByteArray& salt
)
{
    if (salt.size() != SALT_LENGTH) {
        throw std::runtime_error("Invalid salt.");
    }

    const QByteArray input = password.toUtf8();

    QByteArray key(KEY_LENGTH, '\0');

    int result = argon2id_hash_raw(
        TIME_COST,
        MEMORY_COST,
        PARALLELISM,
        input.constData(),
        input.size(),
        salt.constData(),
        salt.size(),
        key.data(),
        key.size()
    );

    if (result != ARGON2_OK) {
        throw std::runtime_error(
            "Encryption key derivation failed."
        );
    }

    return key;
}

QByteArray Security::encryptPassword(
    const QString& password,
    const QByteArray& key
)
{
    if (key.size() != KEY_LENGTH) {
        throw std::runtime_error(
            "Invalid encryption key."
        );
    }

    const QByteArray plaintext = password.toUtf8();
    const QByteArray nonce = randomBytes(NONCE_LENGTH);

    QByteArray ciphertext(
        plaintext.size() + 16,
        '\0'
    );

    QByteArray tag(TAG_LENGTH, '\0');

    CipherContext ctx(
        EVP_CIPHER_CTX_new(),
        EVP_CIPHER_CTX_free
    );

    if (!ctx) {
        throw std::runtime_error(
            "Cannot initialise encryption."
        );
    }

    requireSuccess(EVP_EncryptInit_ex(
        ctx.get(),
        EVP_aes_256_gcm(),
        nullptr,
        nullptr,
        nullptr
    ));

    requireSuccess(EVP_CIPHER_CTX_ctrl(
        ctx.get(),
        EVP_CTRL_GCM_SET_IVLEN,
        NONCE_LENGTH,
        nullptr
    ));

    requireSuccess(EVP_EncryptInit_ex(
        ctx.get(),
        nullptr,
        nullptr,
        reinterpret_cast<const unsigned char*>(
            key.constData()
        ),
        reinterpret_cast<const unsigned char*>(
            nonce.constData()
        )
    ));

    int length = 0;
    int total = 0;

    requireSuccess(EVP_EncryptUpdate(
        ctx.get(),
        reinterpret_cast<unsigned char*>(
            ciphertext.data()
        ),
        &length,
        reinterpret_cast<const unsigned char*>(
            plaintext.constData()
        ),
        static_cast<int>(plaintext.size())
    ));

    total = length;

    requireSuccess(EVP_EncryptFinal_ex(
        ctx.get(),
        reinterpret_cast<unsigned char*>(
            ciphertext.data() + total
        ),
        &length
    ));

    total += length;
    ciphertext.resize(total);

    requireSuccess(EVP_CIPHER_CTX_ctrl(
        ctx.get(),
        EVP_CTRL_GCM_GET_TAG,
        TAG_LENGTH,
        tag.data()
    ));

    return nonce + tag + ciphertext;
}

QString Security::decryptPassword(
    const QByteArray& encryptedPassword,
    const QByteArray& key
)
{
    if (key.size() != KEY_LENGTH) {
        throw std::runtime_error(
            "Invalid decryption key."
        );
    }

    if (encryptedPassword.size() <
        NONCE_LENGTH + TAG_LENGTH) {
        throw std::runtime_error(
            "Invalid encrypted password."
        );
    }

    const QByteArray nonce =
        encryptedPassword.left(NONCE_LENGTH);

    QByteArray tag =
        encryptedPassword.mid(
            NONCE_LENGTH,
            TAG_LENGTH
        );

    const QByteArray ciphertext =
        encryptedPassword.mid(
            NONCE_LENGTH + TAG_LENGTH
        );

    QByteArray plaintext(
        ciphertext.size() + 16,
        '\0'
    );

    CipherContext ctx(
        EVP_CIPHER_CTX_new(),
        EVP_CIPHER_CTX_free
    );

    if (!ctx) {
        throw std::runtime_error(
            "Cannot initialise decryption."
        );
    }

    requireSuccess(EVP_DecryptInit_ex(
        ctx.get(),
        EVP_aes_256_gcm(),
        nullptr,
        nullptr,
        nullptr
    ));

    requireSuccess(EVP_CIPHER_CTX_ctrl(
        ctx.get(),
        EVP_CTRL_GCM_SET_IVLEN,
        NONCE_LENGTH,
        nullptr
    ));

    requireSuccess(EVP_DecryptInit_ex(
        ctx.get(),
        nullptr,
        nullptr,
        reinterpret_cast<const unsigned char*>(
            key.constData()
        ),
        reinterpret_cast<const unsigned char*>(
            nonce.constData()
        )
    ));

    int length = 0;
    int total = 0;

    requireSuccess(EVP_DecryptUpdate(
        ctx.get(),
        reinterpret_cast<unsigned char*>(
            plaintext.data()
        ),
        &length,
        reinterpret_cast<const unsigned char*>(
            ciphertext.constData()
        ),
        static_cast<int>(ciphertext.size())
    ));

    total = length;

    requireSuccess(EVP_CIPHER_CTX_ctrl(
        ctx.get(),
        EVP_CTRL_GCM_SET_TAG,
        TAG_LENGTH,
        tag.data()
    ));

    requireSuccess(EVP_DecryptFinal_ex(
        ctx.get(),
        reinterpret_cast<unsigned char*>(
            plaintext.data() + total
        ),
        &length
    ));

    total += length;
    plaintext.resize(total);

    return QString::fromUtf8(plaintext);
}
