#pragma once 

#include <QString>
#include <QByteArray>

class Auth
{
public:
    static bool hasAccount();

    static bool createAccount(
        const QString& username,
        const QString& password
    );

    static bool login(
        const QString& username,
        const QString& password
    );

    static bool verifyMasterPassword(
        const QString& password
    );

    static bool isLoggedIn();

    static int userId();

    static QString username();

    static QByteArray encryptionKey();

    static QString lastError();

    static void logout();

private:
    static int currentUserId;
    static QString currentUsername;
    static QByteArray currentKey;
    static QString errorMessage;
};
