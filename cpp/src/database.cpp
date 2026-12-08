#include "database.h"
 
#include <QDir>
#include <QStandardPaths>
#include <QSqlQuery>
#include <QSqlError>
#include <QStringList>

QString Database::errorMessage;

QString Database::databasePath()
{
    QString basePath = qEnvironmentVariable("LOCALAPPDATA");

    if (basePath.isEmpty()) {
        basePath = QStandardPaths::writableLocation(
            QStandardPaths::GenericDataLocation
        );
    }

    QString directory = basePath + "/CypherSafeCPP/data";

    QDir().mkpath(directory);

    return directory + "/cyphersafe.db";
}

QSqlDatabase Database::connection()
{
    const QString name = "CypherSafeConnection";

    if (QSqlDatabase::contains(name)) {
        return QSqlDatabase::database(name);
    }

    QSqlDatabase db = QSqlDatabase::addDatabase(
        "QSQLITE",
        name
    );

    db.setDatabaseName(databasePath());

    return db;
}

bool Database::initialize()
{
    errorMessage.clear();

    QSqlDatabase db = connection();

    if (!db.open()) {
        errorMessage = db.lastError().text();
        return false;
    }

    QSqlQuery query(db);

    if (!query.exec("PRAGMA foreign_keys = ON")) {
        errorMessage = query.lastError().text();
        return false;
    }

    const QStringList statements = {

        R"(
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                salt BLOB NOT NULL,
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            )
        )",

        R"(
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                website TEXT NOT NULL,
                username TEXT NOT NULL,
                encrypted_password BLOB NOT NULL,
                category TEXT NOT NULL DEFAULT 'Other',
                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        )",

        R"(
            CREATE INDEX IF NOT EXISTS idx_passwords_user
            ON passwords(user_id)
        )",

        R"(
            CREATE INDEX IF NOT EXISTS idx_passwords_category
            ON passwords(user_id, category)
        )"
    };

    if (!db.transaction()) {
        errorMessage = db.lastError().text();
        return false;
    }

    for (const QString& statement : statements) {

        if (!query.exec(statement)) {
            errorMessage = query.lastError().text();
            db.rollback();
            return false;
        }
    }

    if (!db.commit()) {
        errorMessage = db.lastError().text();
        db.rollback();
        return false;
    }

    return true;
}

QString Database::lastError()
{
    return errorMessage;
}

void Database::close()
{
    const QString name = "CypherSafeConnection";

    if (QSqlDatabase::contains(name)) {

        {
            QSqlDatabase db = QSqlDatabase::database(
                name,
                false
            );

            db.close();
        }

        QSqlDatabase::removeDatabase(name);
    }
}
