#include "favicon.h"
 
#include <QNetworkRequest>
#include <QNetworkReply>
#include <QStandardPaths>
#include <QDir>
#include <QFile>
#include <QFileInfo>
#include <QPixmap>
#include <QPainter>
#include <QCryptographicHash>
#include <QImageReader>
#include <QBuffer>
#include <QRegularExpression>
#include <QSettings>

FaviconManager::FaviconManager(QObject* parent)
    : QObject(parent)
{
    network = new QNetworkAccessManager(this);

    cacheDirectory =
        QStandardPaths::writableLocation(
            QStandardPaths::CacheLocation
        ) + "/favicons";

    QDir().mkpath(cacheDirectory);

    QSettings settings("CypherSafe", "CypherSafe");

    onlineEnabled = settings.value(
        "onlineFavicons",
        false
    ).toBool();
}

void FaviconManager::setOnlineEnabled(bool enabled)
{
    onlineEnabled = enabled;

    QSettings settings("CypherSafe", "CypherSafe");

    settings.setValue(
        "onlineFavicons",
        enabled
    );

    if (!enabled) {

        const auto replies =
            network->findChildren<QNetworkReply*>();

        for (QNetworkReply* reply : replies) {
            reply->abort();
        }
    }
}

bool FaviconManager::isOnlineEnabled() const
{
    return onlineEnabled;
}

QString FaviconManager::getDomain(
    const QString& website
) const
{
    QString address = website.trimmed();

    if (!address.contains("://")) {
        address.prepend("https://");
    }

    QUrl url(address);

    if (!url.isValid()) {
        return QString();
    }

    QString domain = url.host().toLower();

    static const QRegularExpression validDomain(
        R"(^(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,63}$)"
    );

    if (!validDomain.match(domain).hasMatch()) {
        return QString();
    }

    if (domain.endsWith(".local") ||
        domain.endsWith(".internal") ||
        domain.endsWith(".localhost") ||
        domain.endsWith(".test")) {

        return QString();
    }

    return domain;
}

QString FaviconManager::cachePath(
    const QString& domain
) const
{
    QByteArray hash =
        QCryptographicHash::hash(
            domain.toUtf8(),
            QCryptographicHash::Sha256
        ).toHex();

    return cacheDirectory +
           "/" +
           QString::fromLatin1(hash) +
           ".png";
}

QIcon FaviconManager::fallbackIcon() const
{
    QPixmap pixmap(32, 32);

    pixmap.fill(Qt::transparent);

    QPainter painter(&pixmap);

    painter.setRenderHint(
        QPainter::Antialiasing
    );

    QPen pen(QColor("#07543F"), 2);

    painter.setPen(pen);

    painter.drawEllipse(
        QRectF(3, 3, 26, 26)
    );

    painter.drawEllipse(
        QRectF(10, 3, 12, 26)
    );

    painter.drawLine(
        QPointF(3, 16),
        QPointF(29, 16)
    );

    painter.drawLine(
        QPointF(6, 10),
        QPointF(26, 10)
    );

    painter.drawLine(
        QPointF(6, 22),
        QPointF(26, 22)
    );

    painter.end();

    return QIcon(pixmap);
}

QIcon FaviconManager::getIcon(
    const QString& website
)
{
    QString domain = getDomain(website);

    if (domain.isEmpty()) {
        return fallbackIcon();
    }

    QString path = cachePath(domain);

    if (QFileInfo::exists(path)) {

        QIcon icon(path);

        if (!icon.isNull()) {
            return icon;
        }
    }

    if (onlineEnabled &&
        !pendingDownloads.contains(domain)) {

        downloadIcon(domain);
    }

    return fallbackIcon();
}

void FaviconManager::downloadIcon(
    const QString& domain
)
{
    if (!onlineEnabled ||
        pendingDownloads.contains(domain)) {

        return;
    }

    pendingDownloads.insert(domain);

    QUrl url;

    url.setScheme("https");
    url.setHost(domain);
    url.setPath("/favicon.ico");

    QNetworkRequest request(url);

    request.setHeader(
        QNetworkRequest::UserAgentHeader,
        "CypherSafe/2.0"
    );

    request.setTransferTimeout(5000);

    request.setAttribute(
        QNetworkRequest::RedirectPolicyAttribute,
        QNetworkRequest::ManualRedirectPolicy
    );

    QNetworkReply* reply = network->get(request);

    connect(
        reply,
        &QNetworkReply::downloadProgress,
        this,
        [reply](qint64 received, qint64 total) {

            constexpr qint64 maxSize = 512 * 1024;

            if (received > maxSize ||
                total > maxSize) {

                reply->abort();
            }
        }
    );

    connect(
        reply,
        &QNetworkReply::finished,
        this,
        [this, reply, domain]() {

            pendingDownloads.remove(domain);

            if (!onlineEnabled ||
                reply->error() != QNetworkReply::NoError) {

                reply->deleteLater();

                return;
            }

            int status = reply->attribute(
                QNetworkRequest::HttpStatusCodeAttribute
            ).toInt();

            if (status != 200) {

                reply->deleteLater();

                return;
            }

            QByteArray data = reply->readAll();

            reply->deleteLater();

            if (data.isEmpty() ||
                data.size() > 512 * 1024) {

                return;
            }

            QBuffer buffer(&data);

            buffer.open(QIODevice::ReadOnly);

            QImageReader reader(&buffer);

            QByteArray format =
                reader.format().toLower();

            if (format != "ico" &&
                format != "png" &&
                format != "jpeg" &&
                format != "jpg" &&
                format != "webp") {

                return;
            }

            QSize size = reader.size();

            if (!size.isValid() ||
                size.width() > 1024 ||
                size.height() > 1024) {

                return;
            }

            QImage image = reader.read();

            if (image.isNull()) {
                return;
            }

            image = image.scaled(
                32,
                32,
                Qt::KeepAspectRatio,
                Qt::SmoothTransformation
            );

            if (image.save(
                cachePath(domain),
                "PNG"
            )) {

                emit iconReady(domain);
            }
        }
    );
}
