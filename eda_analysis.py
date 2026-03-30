"""
Netflix EDA Analysis
====================
Exploratory Data Analysis on the Netflix Movies & TV Shows dataset.
Dataset: https://www.kaggle.com/datasets/shivamb/netflix-shows
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings

warnings.filterwarnings("ignore")

# ── Configuration ──────────────────────────────────────────────────────────────
sns.set_theme(style="darkgrid", palette="muted")
plt.rcParams["figure.figsize"] = (12, 6)
DATASET_PATH = "data/netflix_titles.csv"


# ── 1. Load & Inspect Data ─────────────────────────────────────────────────────
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    print("=" * 60)
    print("DATASET OVERVIEW")
    print("=" * 60)
    print(f"Shape      : {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"Columns    : {list(df.columns)}\n")
    print("Data Types:")
    print(df.dtypes)
    print("\nMissing Values:")
    print(df.isnull().sum())
    return df


# ── 2. Data Cleaning ───────────────────────────────────────────────────────────
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Fill missing values
    df["director"].fillna("Unknown", inplace=True)
    df["cast"].fillna("Unknown", inplace=True)
    df["country"].fillna("Unknown", inplace=True)
    df["rating"].fillna("Not Rated", inplace=True)
    df.dropna(subset=["date_added"], inplace=True)

    # Parse date columns
    df["date_added"] = pd.to_datetime(df["date_added"].str.strip(), errors="coerce")
    df["year_added"] = df["date_added"].dt.year
    df["month_added"] = df["date_added"].dt.month_name()

    # Extract duration
    df["duration_int"] = df["duration"].str.extract(r"(\d+)").astype(float)
    df["duration_unit"] = df["duration"].str.extract(r"([A-Za-z]+)")

    print("\n✅ Data cleaned successfully.")
    return df


# ── 3. Univariate Analysis ─────────────────────────────────────────────────────
def plot_content_type(df: pd.DataFrame):
    counts = df["type"].value_counts()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Bar chart
    sns.barplot(x=counts.index, y=counts.values, ax=axes[0], palette="viridis")
    axes[0].set_title("Content Count by Type")
    axes[0].set_xlabel("Type")
    axes[0].set_ylabel("Count")
    for i, v in enumerate(counts.values):
        axes[0].text(i, v + 20, str(v), ha="center", fontweight="bold")

    # Pie chart
    axes[1].pie(counts.values, labels=counts.index, autopct="%1.1f%%",
                colors=["#1f77b4", "#ff7f0e"], startangle=90)
    axes[1].set_title("Content Type Distribution")

    plt.suptitle("Netflix: Movies vs TV Shows", fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig("data/content_type.png", dpi=150)
    plt.show()
    print("📊 Saved: data/content_type.png")


def plot_top_countries(df: pd.DataFrame, top_n: int = 10):
    country_series = (
        df["country"]
        .str.split(", ")
        .explode()
        .str.strip()
        .replace("Unknown", np.nan)
        .dropna()
        .value_counts()
        .head(top_n)
    )

    plt.figure(figsize=(12, 6))
    sns.barplot(x=country_series.values, y=country_series.index, palette="rocket")
    plt.title(f"Top {top_n} Countries Producing Netflix Content", fontsize=14, fontweight="bold")
    plt.xlabel("Number of Titles")
    plt.ylabel("Country")
    plt.tight_layout()
    plt.savefig("data/top_countries.png", dpi=150)
    plt.show()
    print("📊 Saved: data/top_countries.png")


def plot_ratings_distribution(df: pd.DataFrame):
    order = df["rating"].value_counts().index
    plt.figure(figsize=(12, 5))
    sns.countplot(data=df, x="rating", hue="type", order=order, palette="Set2")
    plt.title("Content Rating Distribution by Type", fontsize=14, fontweight="bold")
    plt.xlabel("Rating")
    plt.ylabel("Count")
    plt.xticks(rotation=30)
    plt.legend(title="Type")
    plt.tight_layout()
    plt.savefig("data/ratings.png", dpi=150)
    plt.show()
    print("📊 Saved: data/ratings.png")


# ── 4. Time Series Analysis ────────────────────────────────────────────────────
def plot_content_over_years(df: pd.DataFrame):
    yearly = (
        df.groupby(["year_added", "type"])
        .size()
        .reset_index(name="count")
        .dropna(subset=["year_added"])
    )
    yearly["year_added"] = yearly["year_added"].astype(int)

    plt.figure(figsize=(14, 6))
    sns.lineplot(data=yearly, x="year_added", y="count", hue="type",
                 marker="o", linewidth=2.5)
    plt.title("Netflix Content Added Per Year", fontsize=14, fontweight="bold")
    plt.xlabel("Year")
    plt.ylabel("Titles Added")
    plt.xticks(rotation=30)
    plt.legend(title="Type")
    plt.tight_layout()
    plt.savefig("data/content_over_years.png", dpi=150)
    plt.show()
    print("📊 Saved: data/content_over_years.png")


# ── 5. Genre Analysis ──────────────────────────────────────────────────────────
def plot_top_genres(df: pd.DataFrame, top_n: int = 15):
    genre_series = (
        df["listed_in"]
        .str.split(", ")
        .explode()
        .str.strip()
        .value_counts()
        .head(top_n)
    )

    plt.figure(figsize=(12, 6))
    sns.barplot(x=genre_series.values, y=genre_series.index, palette="coolwarm")
    plt.title(f"Top {top_n} Genres on Netflix", fontsize=14, fontweight="bold")
    plt.xlabel("Number of Titles")
    plt.ylabel("Genre")
    plt.tight_layout()
    plt.savefig("data/top_genres.png", dpi=150)
    plt.show()
    print("📊 Saved: data/top_genres.png")


# ── 6. Correlation Heatmap ─────────────────────────────────────────────────────
def plot_monthly_heatmap(df: pd.DataFrame):
    month_order = ["January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]
    pivot = (
        df.groupby(["year_added", "month_added"])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=month_order, fill_value=0)
        .dropna()
    )
    pivot.index = pivot.index.astype(int)

    plt.figure(figsize=(14, 7))
    sns.heatmap(pivot, cmap="YlOrRd", linewidths=0.5, annot=True, fmt="d", annot_kws={"size": 8})
    plt.title("Netflix Content Additions — Monthly Heatmap", fontsize=14, fontweight="bold")
    plt.xlabel("Month")
    plt.ylabel("Year")
    plt.tight_layout()
    plt.savefig("data/monthly_heatmap.png", dpi=150)
    plt.show()
    print("📊 Saved: data/monthly_heatmap.png")


# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df_raw = load_data(DATASET_PATH)
    df = clean_data(df_raw)

    print("\n📽️  Running Analysis...\n")
    plot_content_type(df)
    plot_top_countries(df)
    plot_ratings_distribution(df)
    plot_content_over_years(df)
    plot_top_genres(df)
    plot_monthly_heatmap(df)

    print("\n✅ All plots saved to data/")
    print("🚀 Run `python dashboard.py` to launch the interactive dashboard.")
