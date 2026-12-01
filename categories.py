
from urllib.parse import urlparse


CATEGORY_DOMAINS = {
    "Social Media": [
        "facebook.com",
        "instagram.com",
        "tiktok.com",
        "snapchat.com",
        "twitter.com",
        "x.com",
        "reddit.com",
        "linkedin.com",
        "discord.com"
    ],

    "Email": [
        "gmail.com",
        "mail.google.com",
        "outlook.com",
        "outlook.live.com",
        "hotmail.com",
        "mail.yahoo.com",
        "proton.me",
        "protonmail.com"
    ],

    "Shopping": [
        "amazon.com",
        "amazon.co.uk",
        "ebay.com",
        "ebay.co.uk",
        "vinted.co.uk",
        "etsy.com",
        "asos.com",
        "temu.com",
        "aliexpress.com"
    ],

    "Banking & Finance": [
        "paypal.com",
        "revolut.com",
        "barclays.co.uk",
        "hsbc.co.uk",
        "lloydsbank.com",
        "monzo.com",
        "starlingbank.com",
        "natwest.com",
        "wise.com"
    ],

    "Entertainment": [
        "netflix.com",
        "youtube.com",
        "spotify.com",
        "disneyplus.com",
        "twitch.tv",
        "primevideo.com"
    ],

    "Work": [
        "slack.com",
        "github.com",
        "gitlab.com",
        "atlassian.com",
        "office.com",
        "microsoft365.com",
        "zoom.us",
        "notion.so",
        "okta.com"
    ],

    "Education": [
        "bathspa.ac.uk",
        "coursera.org",
        "udemy.com",
        "moodle.org",
        "blackboard.com",
        "canvaslms.com"
    ],

    "Gaming": [
        "steampowered.com",
        "steamcommunity.com",
        "epicgames.com",
        "playstation.com",
        "xbox.com",
        "nintendo.com",
        "ea.com",
        "roblox.com"
    ],

    "Travel": [
        "booking.com",
        "airbnb.com",
        "ryanair.com",
        "easyjet.com",
        "expedia.com",
        "uber.com",
        "skyscanner.net"
    ]
}


def get_categories():
    return list(CATEGORY_DOMAINS.keys()) + ["Other"]


def extract_domain(website):

    website = website.strip().lower()

    if "://" not in website:
        website = "https://" + website

    try:
        return urlparse(website).hostname or ""

    except ValueError:
        return ""


def categorise_website(website):

    domain = extract_domain(website)

    for category, domains in CATEGORY_DOMAINS.items():

        for known_domain in domains:

            if (
                domain == known_domain
                or domain.endswith("." + known_domain)
            ):
                return category

    return "Other"
