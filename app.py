import streamlit as st
from search_engine import search_places, df
from pathlib import Path
from urllib.parse import quote
import base64

st.set_page_config(
    page_title="Saudi Heritage Explorer",
    page_icon="🏛️",
    layout="wide"
)

# Website styling
st.markdown("""
<style>

.stApp {
    background-color: #F6F7F1;
}

.stApp {
    color: #173F33;
}

div.stButton > button {
    background-color: #176B50;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    width: 100%;
}

div.stButton > button p {
    color: white !important;
}

div.stButton > button:hover {
    background-color: #12523E;
    color: white;
}

div[data-testid="stTextInput"] input {
    background-color: white;
    color: #173F33;
    border-radius: 10px;
    direction: rtl;
    text-align: right;
}

div[data-testid="stTextInput"] input::placeholder {
    color: #87968B;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: white;
    border: 1px solid #D9E6DB;
    border-radius: 16px;
    padding: 12px;
    margin-bottom: 15px;
}

div[data-testid="stVerticalBlockBorderWrapper"] h3 {
    color: #176B50 !important;
}

div[data-testid="stVerticalBlockBorderWrapper"] p {
    line-height: 1.7;
}

.stat-card {
    background-color: white;
    border: 1px solid #D9E6DB;
    border-radius: 16px;
    padding: 22px;
    text-align: center;
    margin-bottom: 15px;
}

.stat-number {
    color: #176B50;
    font-size: 32px;
    font-weight: bold;
}

.stat-label {
    color: #596C60;
    font-size: 15px;
}
[data-testid="stToolbar"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# Heritage banner
image_path = Path(__file__).parent / "heritage.jpeg"

image_data = base64.b64encode(
    image_path.read_bytes()
).decode()

st.markdown(f"""
<style>
.heritage-header {{
    background-color: #173F33;
    border-radius: 20px;
    overflow: hidden;
    margin-bottom: 25px;
}}

.heritage-header img {{
    width: 100%;
    height: 220px;
    object-fit: cover;
    object-position: center 75%;
    display: block;
}}

.heritage-content {{
    padding: 18px 25px;
}}

.heritage-content h1,
.heritage-content h1 * {{
    color: #FFFFFF !important;
    font-size: 30px;
}}

.heritage-content .gold {{
    color: #E3C68A !important;
    font-size: 15px;
    font-weight: 600;
}}

.heritage-content .description {{
    color: #E5F0E9 !important;
    font-size: 18px;
}}
</style>

<div class="heritage-header">
<img src="data:image/jpeg;base64,{image_data}">
<div class="heritage-content">
<div class="gold">EXPLORE THE KINGDOM'S HERITAGE</div>
<h1>Saudi Heritage Explorer</h1>
<div class="description">Discover historical places, cultural landmarks, and stories from across Saudi Arabia.</div>
<div class="gold" style="margin-top:20px;">✦ Discover · Search · Explore</div>
</div>
</div>
""", unsafe_allow_html=True)


# Statistics cards
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
<div class="stat-card">
<div class="stat-number">{len(df)}</div>
<div class="stat-label">Historical Places</div>
</div>
""", unsafe_allow_html=True)

with col2:
    st.markdown("""
<div class="stat-card">
<div class="stat-number">2</div>
<div class="stat-label">Retrieval Models</div>
</div>
""", unsafe_allow_html=True)

with col3:
    st.markdown("""
<div class="stat-card">
<div class="stat-number">10</div>
<div class="stat-label">Top Search Results</div>
</div>
""", unsafe_allow_html=True)


st.divider()

# Search section
st.subheader("🔎 Explore Historical Places")

if "query" not in st.session_state:
    st.session_state.query = ""


# Popular search suggestions
def set_query(value):
    st.session_state.query = value


st.caption("Popular searches")

p1, p2, p3, p4 = st.columns(4)

with p1:
    st.button("الرياض", on_click=set_query,
              args=("الرياض",))

with p2:
    st.button("العلا", on_click=set_query,
              args=("العلا",))

with p3:
    st.button("الدرعية", on_click=set_query,
              args=("الدرعية",))

with p4:
    st.button("القصور التاريخية", on_click=set_query,
              args=("القصور التاريخية",))


query = st.text_input(
    "Enter your search query:",
    placeholder="مثال: المواقع التاريخية في الرياض",
    key="query"
)

model = st.radio(
    "Choose a retrieval model:",
    ["BM25", "TF-IDF"],
    horizontal=True
)


# Search functionality
if st.button("Search Heritage", type="primary"):

    if query.strip() == "":
        st.warning("Please enter a search query.")

    else:
        st.toast("Search submitted successfully!")

        with st.spinner("Searching historical places..."):
            results = search_places(query, model)

        if results.empty:
            st.warning("No historical places found.")

        else:
            st.divider()

            st.subheader(f"Search Results ({len(results)})")
            st.caption(f"Query: {query} | Retrieval model: {model}")

            places = df.copy()
            places["docno"] = places["docno"].astype(str)

            results = results.copy()
            results["docno"] = results["docno"].astype(str)

            detailed_results = results.merge(
                places,
                on="docno",
                how="left"
            )

            for _, place in detailed_results.iterrows():

                with st.container(border=True):

                    st.subheader(
                        f"#{int(place['rank']) + 1} — "
                        f"{place['الاسم']}"
                    )

                    c1, c2, c3 = st.columns(3)

                    with c1:
                        st.write(
                            f"📍 **Region:** {place['المنطقة']}"
                        )

                    with c2:
                        st.write(
                            f"🏙️ **City:** {place['المدينة/المحافظة']}"
                        )

                    with c3:
                        st.write(
                            f"🏛️ **Type:** {place['النوع']}"
                        )

                    st.write(
                        f"📝 **Description:** {place['الوصف']}"
                    )

                    st.caption(
                        f"Rank: {int(place['rank']) + 1} | "
                        f"Relevance Score: {place['score']:.4f}"
                    )

                    map_query = (
                        f"{place['الاسم']} "
                        f"{place['المدينة/المحافظة']} "
                        "Saudi Arabia"
                    )

                    map_url = (
                        "https://www.google.com/maps/search/"
                        f"?api=1&query={quote(map_query)}"
                    )

                    st.markdown(
                        f"[📍 Search on Google Maps]({map_url})"
                    )


# Footer
st.divider()

st.markdown("""
<div style="text-align:center;padding:15px;">
<p style="color:#176B50;font-weight:bold;">
Saudi Heritage Explorer
</p>
<p style="font-size:13px;color:#87968B;">
DS321 — Information Retrieval Project
</p>
<p style="font-size:12px;color:#87968B;">
Preserving the past. Exploring the future.
</p>
</div>
""", unsafe_allow_html=True)
