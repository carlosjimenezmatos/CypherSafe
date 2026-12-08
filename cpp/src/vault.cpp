#include "vault.h" 
#include "auth.h"
#include "database.h"
#include "security.h"
#include "categories.h"

#include <QSqlQuery>
#include <QSqlError>
#include <QVariant>

#include <exception>

QString Vault::errorMessage;

bool Vault::addEntry(
    const QString& website,
    const QString& username,
    const QString& password
)
{
    errorMessage.clear();

    if (!Auth::isLoggedIn()) {
        errorMessage = "Please log in first.";
        return false;
    }

    if (website.trimmed().isEmpty() ||
        username.trimmed().isEmpty() ||
        password.isEmpty()) {

        errorMessage = "Please complete all fields.";
        return false;
    }

    try {

        const QByteArray encrypted =
            Security::encryptPassword(
                password,
                Auth::encryptionKey()
            );

        const QString category =
            categoriseWebsite(website);

        QSqlQuery query(Database::connection());

        query.prepare(
            "INSERT INTO passwords "
            "(user_id, website, username, "
            "encrypted_password, category) "
            "VALUES (?, ?, ?, ?, ?)"
        );

        query.addBindValue(Auth::userId());
        query.addBindValue(website.trimmed());
        query.addBindValue(username.trimmed());
        query.addBindValue(encrypted);
        query.addBindValue(category);

        if (!query.exec()) {
            errorMessage = "Unable to save password.";
            return false;
        }

        return true;

    } catch (const std::exception&) {

        errorMessage =
            "Unable to encrypt password.";

        return false;
    }
}

bool Vault::updateEntry(
    int id,
    const QString& website,
    const QString& username,
    const QString& password
)
{
    errorMessage.clear();

    if (!Auth::isLoggedIn()) {
        errorMessage = "Please log in first.";
        return false;
    }

    if (website.trimmed().isEmpty() ||
        username.trimmed().isEmpty()) {

        errorMessage =
            "Website and username are required.";

        return false;
    }

    try {

        QSqlQuery query(Database::connection());

        if (password.isEmpty()) {

            query.prepare(
                "UPDATE passwords SET "
                "website = ?, username = ?, "
                "category = ?, "
                "updated_at = CURRENT_TIMESTAMP "
                "WHERE id = ? AND user_id = ?"
            );

            query.addBindValue(website.trimmed());
            query.addBindValue(username.trimmed());

            query.addBindValue(
                categoriseWebsite(website)
            );

            query.addBindValue(id);
            query.addBindValue(Auth::userId());

        } else {

            const QByteArray encrypted =
                Security::encryptPassword(
                    password,
                    Auth::encryptionKey()
                );

            query.prepare(
                "UPDATE passwords SET "
                "website = ?, username = ?, "
                "encrypted_password = ?, "
                "category = ?, "
                "updated_at = CURRENT_TIMESTAMP "
                "WHERE id = ? AND user_id = ?"
            );

            query.addBindValue(website.trimmed());
            query.addBindValue(username.trimmed());
            query.addBindValue(encrypted);

            query.addBindValue(
                categoriseWebsite(website)
            );

            query.addBindValue(id);
            query.addBindValue(Auth::userId());
        }

        if (!query.exec()) {
            errorMessage =
                "Unable to update password.";

            return false;
        }

        if (query.numRowsAffected() == 0) {
            errorMessage = "Password entry not found.";
            return false;
        }

        return true;

    } catch (const std::exception&) {

        errorMessage =
            "Unable to update encrypted password.";

        return false;
    }
}

bool Vault::deleteEntry(int id)
{
    errorMessage.clear();

    if (!Auth::isLoggedIn()) {
        errorMessage = "Please log in first.";
        return false;
    }

    QSqlQuery query(Database::connection());

    query.prepare(
        "DELETE FROM passwords "
        "WHERE id = ? AND user_id = ?"
    );

    query.addBindValue(id);
    query.addBindValue(Auth::userId());

    if (!query.exec()) {
        errorMessage = "Unable to delete password.";
        return false;
    }

    if (query.numRowsAffected() == 0) {
        errorMessage = "Password entry not found.";
        return false;
    }

    return true;
}

QList<PasswordEntry> Vault::getEntries(
    const QString& search,
    const QString& category
)
{
    errorMessage.clear();

    QList<PasswordEntry> entries;

    if (!Auth::isLoggedIn()) {
        errorMessage = "Please log in first.";
        return entries;
    }

    QString sql =
        "SELECT id, website, username, category "
        "FROM passwords WHERE user_id = ?";

    const bool hasSearch =
        !search.trimmed().isEmpty();

    const bool hasCategory =
        !category.isEmpty() &&
        category != "All Categories" &&
        category != "All";

    if (hasSearch) {

        sql +=
            " AND (website LIKE ? "
            "OR username LIKE ? "
            "OR category LIKE ?)";
    }

    if (hasCategory) {
        sql += " AND category = ?";
    }

    sql += " ORDER BY website COLLATE NOCASE";

    QSqlQuery query(Database::connection());

    query.prepare(sql);

    query.addBindValue(Auth::userId());

    if (hasSearch) {

        const QString pattern =
            "%" + search.trimmed() + "%";

        query.addBindValue(pattern);
        query.addBindValue(pattern);
        query.addBindValue(pattern);
    }

    if (hasCategory) {
        query.addBindValue(category);
    }

    if (!query.exec()) {
        errorMessage =
            "Unable to retrieve password entries.";

        return entries;
    }

    while (query.next()) {

        PasswordEntry entry;

        entry.id =
            query.value(0).toInt();

        entry.website =
            query.value(1).toString();

        entry.username =
            query.value(2).toString();

        entry.category =
            query.value(3).toString();

        entries.append(entry);
    }

    return entries;
}

QString Vault::revealPassword(
    int id,
    const QString& masterPassword
)
{
    errorMessage.clear();

    if (!Auth::isLoggedIn()) {
        errorMessage = "Please log in first.";
        return QString();
    }

    if (!Auth::verifyMasterPassword(
        masterPassword
    )) {

        errorMessage = Auth::lastError();

        return QString();
    }

    QSqlQuery query(Database::connection());

    query.prepare(
        "SELECT encrypted_password "
        "FROM passwords "
        "WHERE id = ? AND user_id = ?"
    );

    query.addBindValue(id);
    query.addBindValue(Auth::userId());

    if (!query.exec() || !query.next()) {

        errorMessage =
            "Password entry not found.";

        return QString();
    }

    try {

        const QByteArray encrypted =
            query.value(0).toByteArray();

        return Security::decryptPassword(
            encrypted,
            Auth::encryptionKey()
        );

    } catch (const std::exception&) {

        errorMessage =
            "Unable to decrypt password.";

        return QString();
    }
}

QString Vault::lastError()
{
    return errorMessage;
}
