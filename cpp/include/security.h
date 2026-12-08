#pragma once
 
#include <QString>
#include <QByteArray>

class Security
{
public:
    static QString hashPassword(const QString& password);

    static bool verifyPassword(
        const QString& password,
        const QString& storedHash
    );

    static QByteArray generateSalt();

    static QByteArray deriveKey(
        const QString& password,
        const QByteArray& salt
    );

    static QByteArray encryptPassword(
        const QString& password,
        const QByteArray& key
    );

    static QString decryptPassword(
        const QByteArray& encryptedPassword,
        const QByteArray& key
    );
};
