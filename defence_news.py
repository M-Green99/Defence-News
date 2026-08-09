from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

from urllib.parse import quote

import feedparser
import requests

import re
import time


# =========================================================
# DEFENCE CAPABILITY CATEGORIES
# =========================================================

CATEGORY_QUERIES = {

    "Land Vehicles": [

        '"armoured vehicle"',
        '"armored vehicle"',
        '"combat vehicle"',
        '"infantry fighting vehicle"',
        '"IFV"',
        '"APC"',
        '"main battle tank"',
        '"MBT"',
        '"ground combat vehicle"',
        '"uncrewed ground vehicle"',
        '"UGV"',
        '"military vehicle"',
        '"turret"

    ],

    "UAS": [

        '"uncrewed aerial system"',
        '"unmanned aerial system"',
        '"UAS"',
        '"UAV"',
        '"drone"',
        '"military drone"',
        '"uncrewed aircraft"',
        '"loitering munition"',
        '"loitering weapon"

    ],

    "C-UAS": [

        '"counter-UAS"',
        '"counter UAS"',
        '"counter-drone"',
        '"counter drone"',
        '"C-UAS"',
        '"drone defence"',
        '"drone defense"',
        '"anti-drone"',
        '"drone detection"',
        '"drone defeat"

    ],

    "Air Defence": [

        '"air defence"',
        '"air defense"',
        '"SHORAD"',
        '"VSHORAD"',
        '"GBAD"',
        '"ground based air defence"',
        '"ground based air defense"',
        '"surface-to-air missile"',
        '"SAM"',
        '"air defence system"',
        '"air defense system"

    ],

    "Electronic Warfare": [

        '"electronic warfare"',
        '"electronic attack"',
        '"electronic support"',
        '"electronic protection"',
        '"jamming"',
        '"electronic warfare system"',
        '"EW system"

    ],

    "Sensors & Radar": [

        '"military radar"',
        '"air surveillance radar"',
        '"ground surveillance radar"',
        '"multifunction radar"',
        '"passive radar"',
        '"passive sensing"',
        '"radar system"',
        '"defence radar"',
        '"defense radar"

    ],

    "Command & Control": [

        '"command and control" defence',
        '"command and control" defense',
        '"C2" military',
        '"battle management system"',
        '"command system"',
        '"command centre" military',
        '"command center" military',
        '"integrated air defence"',
        '"integrated air defense"

    ],

    "Missiles & Weapons": [

        '"defence missile"',
        '"defense missile"',
        '"air-to-air missile"',
        '"surface-to-air missile"',
        '"anti-ship missile"',
        '"long-range fires"',
        '"precision strike"',
        '"munition"',
        '"guided weapon"',
        '"missile system"

    ],

    "Maritime": [

        '"naval defence"',
        '"naval defense"',
        '"warship"',
        '"frigate"',
        '"destroyer"',
        '"aircraft carrier"',
        '"uncrewed surface vessel"',
        '"USV"',
        '"maritime patrol"',
        '"naval drone"

    ],

    "Space & ISR": [

        '"military satellite"',
        '"space defence"',
        '"space defense"',
        '"ISR satellite"',
        '"military ISR"',
        '"earth observation"',
        '"space surveillance"',
        '"military space"

    ],

    "Autonomy & AI": [

        '"military AI"',
        '"defence AI"',
        '"defense AI"',
        '"military autonomy"',
        '"autonomous weapon"',
        '"autonomous weapons"',
        '"autonomous system"',
        '"AI-enabled defence"',
        '"AI-enabled defense"',
        '"military artificial intelligence"

    ],

    "Defence Industry": [

        '"defence industry"',
        '"defense industry"',
        '"defence contract"',
        '"defense contract"',
        '"military procurement"',
        '"defence procurement"',
        '"defense procurement"',
        '"defence spending"',
        '"defense spending"',
        '"military contract"

    ]

}


# =========================================================
# HTTP SETTINGS
# =========================================================

HEADERS = {

    "User-Agent":
        "DefenceNewsScanner/1.0 "
        "(open-source defence news monitoring tool)"

}


# =========================================================
# GOOGLE NEWS RSS URL
# =========================================================

def google_news_url(query):

    encoded_query = quote(query)

    return (

        "https://news.google.com/rss/search?"

        f"q={encoded_query}"

        "&hl=en-GB"

        "&gl=GB"

        "&ceid=GB:en"

    )


# =========================================================
# DATE PARSER
# =========================================================

def parse_date(entry):

    for key in [

        "published",
        "updated"

    ]:

        value = entry.get(key)

        if value:

            try:

                date = parsedate_to_datetime(
                    value
                )

                if date.tzinfo is None:

                    date = date.replace(
                        tzinfo=timezone.utc
                    )

                return date.astimezone(
                    timezone.utc
                )

            except Exception:

                pass


    for key in [

        "published_parsed",
        "updated_parsed"

    ]:

        value = entry.get(key)

        if value:

            try:

                return datetime(
                    *value[:6],
                    tzinfo=timezone.utc
                )

            except Exception:

                pass


    return datetime.now(
        timezone.utc
    )


# =========================================================
# CLEAN ARTICLE TEXT
# =========================================================

def clean_html(text):

    if not text:

        return ""

    text = re.sub(
        r"<[^>]+>",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# SOURCE NAME
# =========================================================

def get_source(entry):

    source = entry.get(
        "source"
    )

    if isinstance(
        source,
        dict
    ):

        return source.get(
            "title",
            "Unknown Source"
        )

    return "Unknown Source"


# =========================================================
# BUILD SEARCH QUERY
# =========================================================

def build_query(category):

    terms = CATEGORY_QUERIES[
        category
    ]

    query = " OR ".join(
        terms
    )

    defence_context = (

        "military OR "
        "defence OR "
        "defense OR "
        "armed forces OR "
        "NATO"

    )

    return (

        f"({query}) "
        f"AND ({defence_context})"

    )


# =========================================================
# FETCH NEWS
# =========================================================

def fetch_news(
    categories,
    hours=48
):

    cutoff = (

        datetime.now(
            timezone.utc
        )

        -

        timedelta(
            hours=hours
        )

    )


    results = []


    for category in categories:

        query = build_query(
            category
        )

        url = google_news_url(
            query
        )


        try:

            response = requests.get(

                url,

                headers=HEADERS,

                timeout=15

            )

            response.raise_for_status()


            feed = feedparser.parse(
                response.content
            )


            for entry in feed.entries:

                published = parse_date(
                    entry
                )


                if published < cutoff:

                    continue


                title = clean_html(
                    entry.get(
                        "title",
                        ""
                    )
                )


                summary = clean_html(
                    entry.get(
                        "summary",
                        ""
                    )
                )


                link = entry.get(
                    "link",
                    ""
                )


                source = get_source(
                    entry
                )


                if not title or not link:

                    continue


                results.append({

                    "title":
                        title,

                    "summary":
                        summary,

                    "link":
                        link,

                    "source":
                        source,

                    "published":
                        published,

                    "categories":
                        [category],

                    "score":
                        0

                })


            time.sleep(
                0.2
            )


        except Exception:

            continue


    return results


# =========================================================
# SCORE ARTICLE
# =========================================================

def score_article(
    article
):

    text = (

        article["title"]

        +

        " "

        +

        article["summary"]

    ).lower()


    score = 0


    # -----------------------------------------------------
    # FRESHNESS
    # -----------------------------------------------------

    age_hours = (

        datetime.now(
            timezone.utc
        )

        -

        article["published"]

    ).total_seconds() / 3600


    score += max(
        0,
        int(
            48 - age_hours
        )
    )


    # -----------------------------------------------------
    # IMPORTANT DEFENCE EVENTS
    # -----------------------------------------------------

    important_terms = [

        "contract",
        "contract award",
        "procurement",
        "selected",
        "ordered",
        "orders",
        "delivery",
        "agreement",
        "programme",
        "program",
        "trial",
        "test",
        "deployment",
        "production",
        "investment",
        "funding",
        "launch"

    ]


    title = article[
        "title"
    ].lower()


    for term in important_terms:

        if term in title:

            score += 5


    # -----------------------------------------------------
    # DEFENCE RELEVANCE
    # -----------------------------------------------------

    defence_terms = [

        "military",
        "defence",
        "defense",
        "armed forces",
        "nato",
        "army",
        "navy",
        "air force"

    ]


    for term in defence_terms:

        if term in text:

            score += 2


    return score


# =========================================================
# DEDUPLICATE AND RANK
# =========================================================

def filter_and_rank(
    articles,
    categories
):

    merged = {}


    for article in articles:

        key = re.sub(

            r"[^a-z0-9]+",

            " ",

            article["title"].lower()

        ).strip()


        if key in merged:

            existing = merged[key]


            existing[
                "categories"
            ] = sorted(

                set(

                    existing[
                        "categories"
                    ]

                    +

                    article[
                        "categories"
                    ]

                )

            )


            if len(
                article["summary"]
            ) > len(
                existing["summary"]
            ):

                existing[
                    "summary"
                ] = article[
                    "summary"
                ]


        else:

            merged[key] = article


    output = list(
        merged.values()
    )


    for article in output:

        article[
            "score"
        ] = score_article(
            article
        )


    output.sort(

        key=lambda x: (

            x["score"],

            x["published"]

        ),

        reverse=True

    )


    return output