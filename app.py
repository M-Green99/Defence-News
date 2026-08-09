import streamlit as st
from defence_news import CATEGORY_QUERIES, fetch_news, filter_and_rank

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------

st.set_page_config(
    page_title="Defence Intelligence News Scanner",
    page_icon="🛡️",
    layout="wide"
)

# ---------------------------------------------------------
# CUSTOM CSS
# ---------------------------------------------------------

st.markdown("""
<style>

.main {
    background-color: #0b0f0d;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1 {
    font-size: 2.5rem !important;
}

.news-card {
    padding: 20px;
    border-radius: 10px;
    background-color: #151a17;
    border: 1px solid #2c332f;
    margin-bottom: 15px;
}

.news-title {
    font-size: 20px;
    font-weight: 600;
}

.news-meta {
    color: #8d9891;
    font-size: 13px;
}

.category {
    display: inline-block;
    padding: 4px 8px;
    margin-right: 5px;
    border-radius: 5px;
    background-color: #263229;
    color: #a9d5b2;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------

st.title("🛡️ Defence Intelligence News Scanner")

st.markdown(
    """
    **Worldwide open-source defence news monitoring**

    Select the defence capability areas you want to monitor and scan
    the latest publicly available defence news.
    """
)

st.divider()


# ---------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------

with st.sidebar:

    st.header("⚙️ Scan Configuration")

    st.subheader("Capability Areas")

    selected_categories = st.multiselect(

        "Select areas to monitor",

        options=list(CATEGORY_QUERIES.keys()),

        default=[
            "Land Vehicles",
            "UAS",
            "C-UAS",
            "Air Defence",
            "Electronic Warfare"
        ]
    )

    st.divider()

    st.subheader("Time Window")

    hours = st.slider(

        "Search the last",

        min_value=6,
        max_value=168,
        value=48,
        step=6
    )

    st.caption(
        f"Searching approximately the last {hours} hours."
    )

    st.divider()

    st.subheader("Results")

    max_articles = st.slider(

        "Maximum articles",

        min_value=10,
        max_value=100,
        value=40,
        step=10
    )

    st.divider()

    scan_button = st.button(

        "🔎 SCAN DEFENCE NEWS",

        type="primary",

        use_container_width=True
    )


# ---------------------------------------------------------
# CHECK SELECTION
# ---------------------------------------------------------

if not selected_categories:

    st.warning(
        "Please select at least one defence capability area."
    )

    st.stop()


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

if "articles" not in st.session_state:

    st.session_state.articles = []

if "last_scan" not in st.session_state:

    st.session_state.last_scan = None


# ---------------------------------------------------------
# RUN SCAN
# ---------------------------------------------------------

if scan_button:

    with st.spinner(
        "Scanning worldwide defence news..."
    ):

        raw_articles = fetch_news(

            selected_categories,

            hours
        )

        st.session_state.articles = filter_and_rank(

            raw_articles,

            selected_categories
        )

        st.session_state.last_scan = (
            st.session_state.articles
        )


# ---------------------------------------------------------
# DISPLAY RESULTS
# ---------------------------------------------------------

articles = st.session_state.articles[:max_articles]


if not articles:

    st.info(
        "No scan has been run yet. Select your capability areas "
        "and press SCAN DEFENCE NEWS."
    )

    st.stop()


# ---------------------------------------------------------
# SUMMARY METRICS
# ---------------------------------------------------------

st.subheader("📊 Scan Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Articles",
    len(articles)
)

col2.metric(
    "Capability Areas",
    len(selected_categories)
)

unique_sources = len(
    set(
        article["source"]
        for article in articles
    )
)

col3.metric(
    "Sources",
    unique_sources
)

latest_article = articles[0]["published"]

col4.metric(
    "Latest",
    latest_article.strftime("%H:%M UTC")
)


st.divider()


# ---------------------------------------------------------
# CATEGORY TABS
# ---------------------------------------------------------

tabs = st.tabs(
    ["🌍 ALL NEWS"] + selected_categories
)


# ---------------------------------------------------------
# ARTICLE RENDERER
# ---------------------------------------------------------

def display_articles(article_list):

    if not article_list:

        st.info(
            "No relevant articles found for this category."
        )

        return


    for article in article_list:

        categories = ""

        for category in article["categories"]:

            categories += (
                f'<span class="category">'
                f'{category}'
                f'</span>'
            )


        st.markdown(

            f"""
            <div class="news-card">

                <div class="news-title">
                    {article["title"]}
                </div>

                <br>

                <div class="news-meta">

                    {article["source"]}

                    &nbsp; • &nbsp;

                    {article["published"].strftime(
                        "%d %b %Y %H:%M UTC"
                    )}

                </div>

                <br>

                {categories}

                <br><br>

                {article["summary"]}

                <br><br>

                <a href="{article["link"]}" target="_blank">
                    Read Original Article ↗
                </a>

            </div>
            """,

            unsafe_allow_html=True
        )


# ---------------------------------------------------------
# ALL NEWS
# ---------------------------------------------------------

with tabs[0]:

    display_articles(articles)


# ---------------------------------------------------------
# CATEGORY TABS
# ---------------------------------------------------------

for index, category in enumerate(
    selected_categories,
    start=1
):

    category_articles = [

        article

        for article in articles

        if category in article["categories"]

    ]

    with tabs[index]:

        display_articles(
            category_articles
        )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.divider()

st.caption(
    "Defence Intelligence News Scanner • "
    "Open-source news aggregation tool"
)