"""One function per chart. Every function takes the filtered data and returns a figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from filters import REGION_COLS as REGIONS

PALETTE = "viridis"
MAIN = "#31688e"
REGION_NAMES = ["North America", "Europe/PAL", "Japan", "Other"]
sns.set_theme(style="whitegrid", font_scale=1.05)


def _new(title, xlabel="", ylabel=""):
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.set_title(title, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    return fig, ax


def _no_data(fig, ax):
    ax.text(0.5, 0.5, "Not enough data for these filters", ha="center",
            va="center", transform=ax.transAxes)
    return fig


def _done(fig):
    fig.tight_layout()
    return fig


def _yearly(df):
    """Sales per release year, skipping years with no sales figures."""
    yearly = df.groupby("release_year")[REGIONS].sum(min_count=1)
    return yearly.dropna(how="all").fillna(0)


def pie_chart(df):
    fig, ax = _new("Share of Total Sales by Genre")
    sales = df.groupby("genre")["total_sales"].sum().sort_values(ascending=False)
    if sales.sum() == 0:
        return _no_data(fig, ax)
    top = sales.head(6)
    if len(sales) > 6:
        top["Remaining genres"] = sales.iloc[6:].sum()
    wedges, _, _ = ax.pie(top, autopct="%1.1f%%", startangle=90, pctdistance=0.78,
                          colors=sns.color_palette(PALETTE, len(top)),
                          textprops={"color": "white", "fontsize": 9})
    ax.legend(wedges, top.index, title="Genre", loc="center left", bbox_to_anchor=(1, 0.5))
    return _done(fig)


def histogram(df):
    fig, ax = _new("Distribution of Critic Scores", "Critic score (0-10)", "Number of games")
    data = df["critic_score"].dropna()
    if data.empty:
        return _no_data(fig, ax)
    sns.histplot(data, bins=20, color=MAIN, ax=ax)
    ax.axvline(data.median(), color="black", linestyle="--", label=f"Median: {data.median():.1f}")
    ax.legend()
    return _done(fig)


def line_chart(df):
    fig, ax = _new("Sales per Release Year by Region", "Release year", "Sales (million units)")
    yearly = _yearly(df)
    if yearly.empty:
        return _no_data(fig, ax)
    for col, name, color in zip(REGIONS, REGION_NAMES, sns.color_palette(PALETTE, 4)):
        ax.plot(yearly.index, yearly[col], marker="o", markersize=3, label=name, color=color)
    ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.legend()
    return _done(fig)


def bar_chart(df):
    fig, ax = _new("Top 10 Publishers by Total Sales", "Total sales (million units)", "Publisher")
    top = (df[df["publisher"] != "Unknown"].groupby("publisher")["total_sales"]
           .sum().nlargest(10))
    if top.empty:
        return _no_data(fig, ax)
    ax.barh(top.index[::-1], top.values[::-1], color=sns.color_palette(PALETTE, len(top)))
    return _done(fig)


def scatter_plot(df):
    fig, ax = _new("Critic Score vs Total Sales", "Critic score (0-10)",
                   "Total sales (million units, log scale)")
    data = df[df["total_sales"] > 0].dropna(subset=["critic_score"])
    if data.empty:
        return _no_data(fig, ax)
    sns.scatterplot(data=data, x="critic_score", y="total_sales", s=14, alpha=0.4,
                    color=MAIN, edgecolor=None, ax=ax)
    ax.set_yscale("log")
    ax.set_xlabel("Critic score (0-10)")
    ax.set_ylabel("Total sales (million units, log scale)")
    return _done(fig)


def box_plot(df):
    fig, ax = _new("Total Sales Spread by Genre", "Total sales (million units, log scale)", "Genre")
    df = df[df["total_sales"] > 0]
    if df.empty:
        return _no_data(fig, ax)
    order = df.groupby("genre")["total_sales"].median().sort_values(ascending=False).index
    sns.boxplot(data=df, x="total_sales", y="genre", order=order, hue="genre", hue_order=order,
                palette=PALETTE, legend=False, fliersize=2, ax=ax)
    ax.set_xscale("log")
    ax.set_xlabel("Total sales (million units, log scale)")
    ax.set_ylabel("Genre")
    return _done(fig)


def heatmap(df):
    fig, ax = _new("Correlation of Numerical Features")
    numbers = df.select_dtypes(include="number")
    numbers = numbers.loc[:, numbers.nunique() > 1]
    if len(df) < 3 or numbers.shape[1] < 2:
        return _no_data(fig, ax)
    sns.heatmap(numbers.corr(), annot=True, fmt=".2f", cmap=PALETTE, vmin=-1, vmax=1,
                annot_kws={"size": 7}, ax=ax)
    ax.tick_params(labelsize=8)
    return _done(fig)


def area_chart(df):
    fig, ax = _new("Cumulative Sales over Time", "Release year", "Cumulative sales (million units)")
    yearly = _yearly(df)
    if len(yearly) < 2:
        return _no_data(fig, ax)
    total = yearly.cumsum()
    ax.stackplot(total.index, total.T.values, labels=REGION_NAMES,
                 colors=sns.color_palette(PALETTE, 4))
    ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax.legend(loc="upper left")
    return _done(fig)


def count_plot(df):
    fig, ax = _new("Number of Games on the Top 15 Consoles", "Console", "Number of games")
    if df.empty:
        return _no_data(fig, ax)
    order = df["console"].value_counts().head(15).index
    sns.countplot(data=df, x="console", order=order, hue="console", hue_order=order,
                  palette=PALETTE, legend=False, ax=ax)
    ax.set_xlabel("Console")
    ax.set_ylabel("Number of games")
    ax.tick_params(axis="x", rotation=45)
    return _done(fig)


def violin_plot(df):
    fig, ax = _new("Critic Score Distribution by Genre", "Genre", "Critic score (0-10)")
    data = df.dropna(subset=["critic_score"])
    counts = data["genre"].value_counts()
    order = counts[counts >= 5].head(6).index
    if len(order) == 0:
        return _no_data(fig, ax)
    sns.violinplot(data=data[data["genre"].isin(order)], x="genre", y="critic_score",
                   order=order, hue="genre", hue_order=order, palette=PALETTE,
                   legend=False, cut=0, ax=ax)
    ax.set_xlabel("Genre")
    ax.set_ylabel("Critic score (0-10)")
    ax.tick_params(axis="x", rotation=30)
    return _done(fig)


def bubble_chart(df):
    fig, ax = _new("Bonus: Genres by Score and Sales (bubble size = games)",
                   "Average critic score (0-10)", "Average sales per game (million units)")
    data = df.dropna(subset=["critic_score", "total_sales"])
    if data.empty:
        return _no_data(fig, ax)
    g = data.groupby("genre").agg(score=("critic_score", "mean"),
                                  sales=("total_sales", "mean"), games=("title", "size"))
    ax.scatter(g["score"], g["sales"], s=80 + g["games"] / g["games"].max() * 900,
               alpha=0.5, color=MAIN, edgecolor="white")
    for name, row in g.nlargest(8, "games").iterrows():
        ax.annotate(name, (row["score"], row["sales"]), fontsize=8, ha="center")
    ax.margins(0.12)
    return _done(fig)
