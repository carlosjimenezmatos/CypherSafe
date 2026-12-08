#pragma once
 
#include <QString>
#include <QList>

struct PasswordEntry
{
    int id;
    QString website;
    QString username;
    QString category;
};

class Vault
{
public:
    static bool addEntry(
        const QString& website,
        const QString& username,
        const QString& password
    );

    static bool updateEntry(
        int id,
        const QString& website,
        const QString& username,
        const QString& password
    );

    static bool deleteEntry(int id);

    static QList<PasswordEntry> getEntries(
        const QString& search = QString(),
        const QString& category = QString()
    );

    static QString revealPassword(
        int id,
        const QString& masterPassword
    );

    static QString lastError();

private:
    static QString errorMessage;
};
