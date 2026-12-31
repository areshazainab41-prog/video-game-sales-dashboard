"""Video Game Sales and Industry Analysis dashboard. Run with: streamlit run app.py"""
import matplotlib.pyplot as plt
import streamlit as st

import charts
from filters import apply_filters, clean_data, load_raw_data

st.set_page_config(page_title="Video Game Sales Dashboard", layout="wide")


@st.cache_data
def get_data():
    return clean_data(load_raw_data())


df = get_data()

st.title("Video Game Sales and Industry Analysis")
st.write("Explore how video game sales differ by genre, console, publisher, region "
         "and review score. Use the sidebar to filter; every chart updates together.")

# ---------- Sidebar filters ----------
# Changing the version number gives every widget a new key, which resets it
st.session_state.setdefault("version", 0)
v = st.session_state["version"]


def reset_filters():
    st.session_state["version"] += 1


st.sidebar.header("Filters")
first, last = df["release_date"].min().date(), df["release_date"].max().date()
dates = st.sidebar.slider("Release date range", first, last, (first, last),
                          format="YYYY-MM-DD", key=f"dates_{v}")
genres = st.sidebar.multiselect("Genre (category)", sorted(df["genre"].unique()), key=f"genres_{v}")
consoles = st.sidebar.multiselect("Console", sorted(df["console"].unique()), key=f"consoles_{v}")
publishers = st.sidebar.multiselect("Publisher", sorted(df["publisher"].unique()), key=f"publishers_{v}")

number_cols = [c for c in df.select_dtypes(include="number").columns if c != "release_year"]
num_col = st.sidebar.selectbox("Numerical column", number_cols,
                               index=number_cols.index("total_sales"), key=f"num_col_{v}")
low, high = float(df[num_col].min()), float(df[num_col].max())
num_range = st.sidebar.slider(f"{num_col} range", low, high, (low, high), key=f"range_{num_col}_{v}")

search = st.sidebar.text_input("Search (game, developer, etc.)", key=f"search_{v}")
st.sidebar.button("Reset all filters", on_click=reset_filters)

# A slider left at its full range is ignored, so rows with missing values are kept
filtered = apply_filters(
    df,
    dates=dates if dates != (first, last) else None,
    genres=genres, consoles=consoles, publishers=publishers,
    numeric_col=num_col,
    numeric_range=num_range if num_range != (low, high) else None,
    search=search,
)

if filtered.empty:
    st.warning("No games match these filters. Change them or press Reset.")
    st.stop()


# ---------- KPI cards ----------
def fmt(value, digits=1):
    return "N/A" if value != value else f"{value:,.{digits}f}"


sold = filtered.dropna(subset=["total_sales"])
cols = st.columns(4)
cols[0].metric("Total records", f"{len(filtered):,}")
cols[1].metric("Total sales (M)", fmt(sold["total_sales"].sum(min_count=1)))
cols[2].metric("Average sales per game (M)", fmt(sold["total_sales"].mean(), 2))
cols[3].metric("Average critic score (0-10)", fmt(filtered["critic_score"].mean()))
if not sold.empty:
    best = sold.loc[sold["total_sales"].idxmax()]
    worst = sold.loc[sold["total_sales"].idxmin()]
    st.info(f"**Highest seller:** {best['title']} ({best['console']}), {best['total_sales']:.2f} M  \n"
            f"**Lowest seller:** {worst['title']} ({worst['console']}), {worst['total_sales']:.2f} M")
st.caption(f"Sales figures exist for {len(sold):,} of the {len(filtered):,} selected records. "
           "Sales totals and charts use only those.")


# ---------- Charts ----------
def show(left, right):
    for column, function in zip(st.columns(2), (left, right)):
        if function:
            fig = function(filtered)
            column.pyplot(fig)
            plt.close(fig)


st.header("1. Market Overview")
show(charts.pie_chart, charts.bar_chart)
show(charts.count_plot, charts.box_plot)

st.header("2. Trends over Time")
show(charts.line_chart, charts.area_chart)
st.caption("Sales data after 2018 is very incomplete, so the drop in recent years is not a real market crash.")

st.header("3. Review Scores")
show(charts.histogram, charts.violin_plot)
show(charts.scatter_plot, charts.bubble_chart)

st.header("4. Correlations")
show(charts.heatmap, None)

with st.expander("View filtered data"):
    st.dataframe(filtered)
