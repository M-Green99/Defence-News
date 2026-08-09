import streamlit as st
from defence_news import CATEGORY_QUERIES, fetch_news, filter_and_rank


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Defence Intelligence News Scanner",
    page_icon="🛡️",
    layout="wide"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>

.stApp {
    background-color: #0b0f0d;
}

section[data-testid="stSidebar"] {
    background-color: #111713;
}

.news-card {
    padding: 18px;
    border-radius: 10px;
    background-color: #151b17;
    border: 1px solid #303830;
    margin-bottom: 15px;
}

.news-title {
    font-size: 20px;
    font-weight: 600;
}

.news-source {
    color: #8e9a91;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# TITLE
# =========================================================

st.title("🛡️ Defence Intelligence News Scanner")

st.write(
    "Worldwide open-source defence news monitoring."
)

st.divider()


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.header("🔎 Search Configuration")

    st.write(
        "Select the defence capabilities you want to monitor:"
    )

    st.divider()


    # -----------------------------------------------------
    # CAPABILITY SELECTION
    # -----------------------------------------------------

    selected_categories = []

    for category in CATEGORY_QUERIES.keys():

        selected = st.checkbox(
            category,
            value=category in [
                "Land Vehicles",
                "UAS",
                "C-UAS",
                "Air Defence"
            ],
            key=f"category_{category}"
        )

        if selected:
            selected_categories.append(category)


    st.divider()


    # -----------------------------------------------------
    # TIME RANGE
    # -----------------------------------------------------

    st.subheader("Time Window")

    hours = st.select_slider(

        "Search back",

        options=[
            6,
            12,
            24,
            48,
            72,
            96,
            168
        ],

        value=48,

        format_func=lambda x:
            f"{x} hours"
    )


    st.divider()


    # -----------------------------------------------------
    # NUMBER OF RESULTS
    # -----------------------------------------------------

    st.subheader("Results")

    max_articles = st.slider(

        "Maximum articles",

        min_value=10,

        max_value=100,

        value=50,

        step=10
    )


    st.divider()


    # -----------------------------------------------------
    # SCAN BUTTON
    # -----------------------------------------------------

    scan = st.button(

        "🔎 SCAN NEWS",

        type="primary",

        use_container_width=True
    )


# =========================================================
# NO CATEGORY SELECTED
# =========================================================

if not selected_categories:

    st.warning(
        "Select at least one defence capability from the "
        "sidebar."
    )

    st.stop()


# =========================================================
# SESSION STATE
# =========================================================

if "articles" not in st.session_state:

    st.session_state.articles = []


# =========================================================
# RUN SEARCH
# =========================================================

if scan:

    with st.spinner(
        "Scanning worldwide defence news..."
    ):

        articles = fetch_news(

            selected_categories,

            hours
        )

        articles = filter_and_rank(

            articles,

            selected_categories
        )

        st.session_state.articles = articles


# =========================================================
# RESULTS
# =========================================================

articles = st.session_state.articles


if not articles:

    st.info(
        "Select your capability areas and press "
        "'SCAN NEWS' to search the latest defence news."
    )

    st.stop()


articles = articles[:max_articles]


# =========================================================
# SUMMARY
# =========================================================

st.subheader("📊 Intelligence Scan")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Articles",
    len(articles)
)

col2.metric(
    "Capabilities",
    len(selected_categories)
)

col3.metric(
    "Sources",
    len(
        set(
            article["source"]
            for article in articles
        )
    )
)


st.divider()


# =========================================================
# ACTIVE SEARCH
# =========================================================

st.write(
    "**Active search:** "
    +
    ", ".join(selected_categories)
)


st.divider()


# =========================================================
# DISPLAY ARTICLES
# =========================================================

for article in articles:

    categories = ", ".join(
        article["categories"]
    )


    st.markdown(

        f"""
        <div class="news-card">

        <div class="news-title">
        {article["title"]}
        </div>

        <br>

        <div class="news-source">
        {article["source"]}
        •
        {article["published"].strftime(
            "%d %b %Y %H:%M UTC"
        )}
        </div>

        <br>

        <b>Capability:</b> {categories}

        <br><br>

        {article["summary"]}

        <br><br>

        <a href="{article["link"]}"
           target="_blank">
           Read original article ↗
        </a>

        </div>
        """,

        unsafe_allow_html=True
    )