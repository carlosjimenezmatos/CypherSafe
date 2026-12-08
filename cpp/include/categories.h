#pragma once

#include <QString>
#include <QStringList>

QStringList getCategories();
QString extractDomain(const QString& website);
QString categoriseWebsite(const QString& website);
