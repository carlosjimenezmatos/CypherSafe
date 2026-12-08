#include "categories.h" 

#include <QUrl>
#include <QList>
#include <QPair>

static const QList<QPair<QString, QStringList>> CATEGORY_DOMAINS = {

    {"Social Media", {
        "facebook.com", "instagram.com", "tiktok.com",
        "snapchat.com", "twitter.com", "x.com",
        "reddit.com", "linkedin.com", "discord.com"
    }},

    {"Email", {
        "gmail.com", "mail.google.com", "outlook.com",
        "outlook.live.com", "hotmail.com",
        "mail.yahoo.com", "proton.me", "protonmail.com"
    }},

    {"Shopping", {
        "amazon.com", "amazon.co.uk", "ebay.com",
        "ebay.co.uk", "vinted.co.uk", "etsy.com",
        "asos.com", "temu.com", "aliexpress.com"
    }},

    {"Banking & Finance", {
        "paypal.com", "revolut.com", "barclays.co.uk",
        "hsbc.co.uk", "lloydsbank.com", "monzo.com",
        "starlingbank.com", "natwest.com", "wise.com"
    }},

    {"Entertainment", {
        "netflix.com", "youtube.com", "spotify.com",
        "disneyplus.com", "twitch.tv", "primevideo.com"
    }},

    {"Work", {
        "slack.com", "github.com", "gitlab.com",
        "atlassian.com", "office.com", "microsoft365.com",
        "zoom.us", "notion.so", "okta.com"
    }},

    {"Education", {
        "bathspa.ac.uk", "coursera.org", "udemy.com",
        "moodle.org", "blackboard.com", "canvaslms.com"
    }},

    {"Gaming", {
        "steampowered.com", "steamcommunity.com",
        "epicgames.com", "playstation.com", "xbox.com",
        "nintendo.com", "ea.com", "roblox.com"
    }},

    {"Travel", {
        "booking.com", "airbnb.com", "ryanair.com",
        "easyjet.com", "expedia.com", "uber.com",
        "skyscanner.net"
    }}
};

QStringList getCategories()
{
    QStringList categories;

    for (const auto& entry : CATEGORY_DOMAINS) {
        categories.append(entry.first);
    }

    categories.append("Other");

    return categories;
}

QString extractDomain(const QString& website)
{
    QString address = website.trimmed().toLower();

    if (!address.contains("://")) {
        address.prepend("https://");
    }

    QUrl url(address);

    if (!url.isValid()) {
        return QString();
    }

    return url.host();
}

QString categoriseWebsite(const QString& website)
{
    const QString domain = extractDomain(website);

    for (const auto& entry : CATEGORY_DOMAINS) {

        for (const QString& knownDomain : entry.second) {

            if (domain == knownDomain ||
                domain.endsWith("." + knownDomain)) {

                return entry.first;
            }
        }
    }

    return "Other";
}
