#pragma once
 
#include <QObject>
#include <QString>
#include <QIcon>
#include <QNetworkAccessManager>
#include <QSet>
#include <QUrl>

class FaviconManager : public QObject
{
    Q_OBJECT

public:
    explicit FaviconManager(QObject* parent = nullptr);

    QIcon getIcon(const QString& website);

    void setOnlineEnabled(bool enabled);

    bool isOnlineEnabled() const;

signals:
    void iconReady(const QString& domain);

private:
    QNetworkAccessManager* network;

    QString cacheDirectory;

    bool onlineEnabled = false;

    QSet<QString> pendingDownloads;

    QString getDomain(const QString& website) const;

    QString cachePath(const QString& domain) const;

    QIcon fallbackIcon() const;

    void downloadIcon(const QString& domain);
};
