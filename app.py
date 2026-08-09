import streamlit as st
from defence_news import CATEGORY_QUERIES, fetch_news, filter_and_rank

st.set_page_config(
    page_title="Defence Intelligence News Scanner",
    page_icon="🛡️",
    layout="wide"
)

# ---------------------------------------------------------
# PAGE STYLE
# ---------------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0b0f0d;
}

.capability-button {
    padding: 15px;
    margin-bottom: 10px;
    border-radius: 8px;
    border: 1px solid #39433c;
    background-color: #151b17;
}

.news-card {
    padding: 20px;
    border-radius: 10px;
    background-color: #151b17;
    border: 1px solid #303830;
    margin-bottom: 15px;
}

</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# HEADER
# ---------------------------------------------------------

st.title("🛡️ Defence Intelligence News Scanner")

st.write(
    "Select the defence capability areas you want to monitor."
)

st.divider()


# ---------------------------------------------------------
# SESSION STATE
# ---------------------------------------------------------

if "selected_categories" not in st.session_state:
    st.session_state.selected_categories = []

if "articles" not in st.session_state:
    st.session_state.articles = []


# ---------------------------------------------------------
# CAPABILITY SELECTION
# ---------------------------------------------------------

st.subheader("Defence Capability")

st.caption(
    "Click the capabilities you want to include in the scan."
)


categories = list(CATEGORY_QUERIES.keys())


# Create three columns
col1, col2, col3 = st.columns(3)


for index, category in enumerate(categories):

    if index % 3 == 0:
        column = col1

    elif index % 3 == 1:
        column = col2

    else:
        column = col3


    with column:

        selected = category in st.session_state.selected_categories

        button_text = (
            f"✅ {category}"
            if selected
            else f"＋ {category}"
        )


        if st.button(
            button_text,
            key=f"capability_{category}",
            use_container_width=True
        ):

            if category in st.session_state.selected_categories:

                st.session_state.selected_categories.remove(
                    category
                )

            else:

                st.session_state.selected_categories.append(
                    category
                )

            st.rerun()


# ---------------------------------------------------------
# SELECT ALL / CLEAR
# ---------------------------------------------------------

col_a, col_b = st.columns(2)


with col_a:

    if st.button(
        "Select All",
        use_container_width=True
    ):

        st.session_state.selected_categories = categories

        st.rerun()


with col_b:

    if st.button(
        "Clear Selection",
        use_container_width=True
    ):

        st.session_state.selected_categories = []

        st.rerun()


# ---------------------------------------------------------
# CURRENT SELECTION
# ---------------------------------------------------------

st.divider()

if st.session_state.selected_categories:

    st.write(
        "**Selected:** "
        +
        ", ".join(
            st.session_state.selected_categories
        )
    )

else:

    st.warning(
        "No defence capabilities selected."
    )


# ---------------------------------------------------------
# SEARCH SETTINGS
# ---------------------------------------------------------

st.divider()

st.subheader("Search Settings")

col1, col2 = st.columns(2)


with col1:

    hours = st.selectbox(
        "Search period",
        [
            6,
            12,
            24,
            48,
            72,
            168
        ],
        index=3,
        format_func=lambda x:
            f"Last {x} hours"
    )


with col2:

    max_articles = st.selectbox(
        "Maximum results",
        [
            10,
            25,
            50,
            75,
            100
        ],
        index=2
    )


# ---------------------------------------------------------
# SCAN
# ---------------------------------------------------------

st.divider()


if st.button(
    "🔎 SCAN WORLDWIDE DEFENCE NEWS",
    type="primary",
    use_container_width=True
):

    if not st.session_state.selected_categories:

        st.error(
            "Please select at least one capability."
        )

    else:

        with st.spinner(
            "Scanning worldwide defence news..."
        ):

            raw_articles = fetch_news(

                st.session_state.selected_categories,

                hours
            )

            st.session_state.articles = filter_and_rank(

                raw_articles,

                st.session_state.selected_categories
            )


# ---------------------------------------------------------
# RESULTS
# ---------------------------------------------------------

if st.session_state.articles:

    st.divider()

    st.subheader("📊 Scan Results")

    articles = st.session_state.articles[
        :max_articles
    ]


    col1, col2, col3 = st.columns(3)


    with col1:
        st.metric(
            "Articles",
            len(articles)
        )


    with col2:
        st.metric(
            "Capabilities",
            len(
                st.session_state.selected_categories
            )
        )


    with col3:
        st.metric(
            "Sources",
            len(
                set(
                    article["source"]
                    for article in articles
                )
            )
        )


    st.divider()


    # -----------------------------------------------------
    # NEWS
    # -----------------------------------------------------

    for article in articles:

        capability = ", ".join(
            article["categories"]
        )


        st.markdown(

            f"""
            <div class="news-card">

            <h3>
            {article["title"]}
            </h3>

            <small>
            {article["source"]}
            •
            {article["published"].strftime(
                "%d %b %Y %H:%M UTC"
            )}
            </small>

            <br><br>

            <b>Capability:</b>
            {capability}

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