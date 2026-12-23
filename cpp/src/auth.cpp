
#include "auth.h"
#include "database.h"
#include "security.h"

#include <QSqlQuery>
#include <QSqlError>
#include <QVariant>
#include <openssl/crypto.h>

#include <exception>

int Auth::currentUserId = -1;
QString Auth::currentUsername;
QByteArray Auth::currentKey;
QString Auth::errorMessage;

bool Auth::hasAccount()
{
    QSqlQuery query(Database::connection());

    if (!query.exec(
        "SELECT COUNT(*) FROM users"
    ) || !query.next()) {

        errorMessage = query.lastError().text();
        return false;
    }

    return query.value(0).toInt() > 0;
}

bool Auth::createAccount(
    const QString& username,
    const QString& password
)
{
    errorMessage.clear();

    const QString cleanUsername =
        username.trimmed();

    if (cleanUsername.isEmpty()) {
        errorMessage = "Please enter a username.";
        return false;
    }

    if (cleanUsername.length() > 30) {
        errorMessage =
            "Username cannot exceed 30 characters.";
        return false;
    }

    if (password.length() < 8) {
        errorMessage =
            "Master password must contain at least "
            "8 characters.";

        return false;
    }

    try {

        const QString hash =
            Security::hashPassword(password);

        const QByteArray salt =
            Security::generateSalt();

        QSqlQuery query(Database::connection());

        query.prepare(
            "INSERT INTO users "
            "(username, password_hash, salt) "
            "VALUES (?, ?, ?)"
        );

        query.addBindValue(cleanUsername);
        query.addBindValue(hash);
        query.addBindValue(salt);

        if (!query.exec()) {

            errorMessage =
                "Unable to create account. "
                "The username may already exist.";

            return false;
        }

        return true;

    } catch (const std::exception&) {

        errorMessage =
            "Unable to create a secure account.";

        return false;
    }
}

bool Auth::login(
    const QString& username,
    const QString& password
)
{
    logout();
    errorMessage.clear();

    QSqlQuery query(Database::connection());

    query.prepare(
        "SELECT id, username, password_hash, salt "
        "FROM users WHERE username = ?"
    );

    query.addBindValue(username.trimmed());

    if (!query.exec()) {
        errorMessage = "Unable to access account.";
        return false;
    }

    if (!query.next()) {
        errorMessage =
            "Incorrect username or master password.";

        return false;
    }

    const int id = query.value(0).toInt();

    const QString storedUsername =
        query.value(1).toString();

    const QString storedHash =
        query.value(2).toString();

    const QByteArray salt =
        query.value(3).toByteArray();

    try {

        if (!Security::verifyPassword(
            password,
            storedHash
        )) {

            errorMessage =
                "Incorrect username or master password.";

            return false;
        }

        QByteArray key =
            Security::deriveKey(password, salt);

        currentKey = key;
        currentUsername = storedUsername;
        currentUserId = id;

        return true;

    } catch (const std::exception&) {

        logout();

        errorMessage =
            "Unable to initialise secure session.";

        return false;
    }
}

bool Auth::verifyMasterPassword(
    const QString& password
)
{
    errorMessage.clear();

    if (!isLoggedIn()) {
        errorMessage = "Please log in first.";
        return false;
    }

    QSqlQuery query(Database::connection());

    query.prepare(
        "SELECT password_hash FROM users "
        "WHERE id = ?"
    );

    query.addBindValue(currentUserId);

    if (!query.exec() || !query.next()) {
        errorMessage =
            "Unable to verify master password.";

        return false;
    }

    const QString storedHash =
        query.value(0).toString();

    if (!Security::verifyPassword(
        password,
        storedHash
    )) {

        errorMessage = "Incorrect master password.";

        return false;
    }

    return true;
}

bool Auth::isLoggedIn()
{
    return currentUserId > 0 &&
           currentKey.size() == 32;
}

int Auth::userId()
{
    return currentUserId;
}

QString Auth::username()
{
    return currentUsername;
}

QByteArray Auth::encryptionKey()
{
    return currentKey;
}

QString Auth::lastError()
{
    return errorMessage;
}

void Auth::logout()
{
    if (!currentKey.isEmpty()) {

        OPENSSL_cleanse(
            currentKey.data(),
            static_cast<size_t>(
                currentKey.size()
            )
        );

        currentKey.clear();
    }

    currentUserId = -1;
    currentUsername.clear();
    errorMessage.clear();
}
