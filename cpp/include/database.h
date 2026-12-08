#pragma once

#include <QString>
#include <QSqlDatabase>

class Database
{
public:
    static bool initialize();
    static QSqlDatabase connection();
    static QString databasePath();
    static QString lastError();
    static void close();

private:
    static QString errorMessage;
};
