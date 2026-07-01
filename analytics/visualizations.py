"""
Matplotlib / Seaborn chart generation for export-quality analytics.

Generates publication-quality charts saved as PNG images in static/charts/.
All charts use a dark theme that matches the dashboard aesthetic.
"""

from database.repository import ProductRepository
from config import Config
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import logging
from typing import Optional

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for server-side rendering


logger = logging.getLogger(__name__)

# ─── Chart Theme Configuration ──────────────────────────────────────────
DARK_BG = "#0f172a"
CARD_BG = "#1e293b"
TEXT_COLOR = "#f1f5f9"
GRID_COLOR = "#334155"
ACCENT_COLORS = [
    "#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6",
    "#06b6d4", "#ec4899", "#14b8a6", "#f97316", "#6366f1",
]

# Apply the dark theme globally
plt.rcParams.update({
    "figure.facecolor": DARK_BG,
    "axes.facecolor": CARD_BG,
    "axes.edgecolor": GRID_COLOR,
    "axes.labelcolor": TEXT_COLOR,
    "text.color": TEXT_COLOR,
    "xtick.color": TEXT_COLOR,
    "ytick.color": TEXT_COLOR,
    "grid.color": GRID_COLOR,
    "grid.alpha": 0.3,
    "font.family": "sans-serif",
    "font.size": 11,
})


def _save_chart(fig: plt.Figure, filename: str) -> str:
    """Save a chart to the static/charts/ directory and return the relative path."""
    Config.init_directories()
    filepath = Config.CHARTS_DIR / filename
    fig.savefig(
        filepath,
        dpi=150,
        bbox_inches="tight",
        facecolor=fig.get_facecolor(),
        edgecolor="none",
        pad_inches=0.3,
    )
    plt.close(fig)
    logger.info(f"Chart saved: {filepath}")
    # Return path relative to static/ for URL generation
    return f"charts/{filename}"


def _get_dataframe() -> Optional[pd.DataFrame]:
    """Load product data into a Pandas DataFrame."""
    data = ProductRepository.get_products_dataframe_data()
    if not data:
        return None
    df = pd.DataFrame(data)
    return df if not df.empty else None


# ─── Chart Generators ───────────────────────────────────────────────────

def generate_price_distribution_chart() -> Optional[str]:
    """Generate a histogram of product price distribution."""
    df = _get_dataframe()
    if df is None:
        return None

    fig, ax = plt.subplots(figsize=(10, 6))

    prices = df["price"].dropna()
    if prices.empty:
        plt.close(fig)
        return None

    ax.hist(
        prices, bins=20, color=ACCENT_COLORS[0], alpha=0.85,
        edgecolor=DARK_BG, linewidth=0.8,
    )
    ax.set_xlabel("Price (₹)", fontsize=12, fontweight="500")
    ax.set_ylabel("Number of Products", fontsize=12, fontweight="500")
    ax.set_title("Price Distribution", fontsize=16, fontweight="bold", pad=15)
    ax.grid(axis="y", alpha=0.3)

    return _save_chart(fig, "price_distribution.png")


def generate_category_price_chart() -> Optional[str]:
    """Generate a bar chart of average price per category."""
    df = _get_dataframe()
    if df is None:
        return None

    fig, ax = plt.subplots(figsize=(10, 6))

    cat_prices = (
        df.groupby("category")["price"]
        .mean()
        .sort_values(ascending=True)
    )

    if cat_prices.empty:
        plt.close(fig)
        return None

    bars = ax.barh(
        list(cat_prices.index), list(cat_prices.values),
        color=ACCENT_COLORS[:len(cat_prices)],
        height=0.5, edgecolor=DARK_BG, linewidth=0.5,
    )

    # Add value labels on bars
    for bar, val in zip(bars, cat_prices.values):
        ax.text(
            bar.get_width() + cat_prices.max() * 0.02,
            bar.get_y() + bar.get_height() / 2,
            f"₹{val:,.0f}",
            va="center", fontsize=10, color=TEXT_COLOR,
        )

    ax.set_xlabel("Average Price (₹)", fontsize=12, fontweight="500")
    ax.set_title(
        "Average Price by Category",
        fontsize=16,
        fontweight="bold",
        pad=15)
    ax.grid(axis="x", alpha=0.3)

    return _save_chart(fig, "category_price.png")


def generate_rating_distribution_chart() -> Optional[str]:
    """Generate a bar chart of rating distribution (1–5 stars)."""
    df = _get_dataframe()
    if df is None:
        return None

    fig, ax = plt.subplots(figsize=(10, 6))

    ratings = df["rating"].dropna().astype(int)
    if ratings.empty:
        plt.close(fig)
        return None

    rating_counts = ratings.value_counts().sort_index()
    all_ratings = pd.Series({i: 0 for i in range(1, 6)})
    all_ratings.update(rating_counts)

    colors = [ACCENT_COLORS[4], ACCENT_COLORS[3], ACCENT_COLORS[2],
              ACCENT_COLORS[1], ACCENT_COLORS[0]]

    bars = ax.bar(
        [f"{r} ★" for r in all_ratings.index],
        list(all_ratings.values),
        color=colors, edgecolor=DARK_BG, linewidth=0.5,
        width=0.6,
    )

    # Add count labels
    for bar, val in zip(bars, all_ratings.values):
        if val > 0:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + all_ratings.max() * 0.02,
                str(int(val)),
                ha="center", fontsize=11, fontweight="bold", color=TEXT_COLOR,
            )

    ax.set_ylabel("Number of Products", fontsize=12, fontweight="500")
    ax.set_title("Rating Distribution", fontsize=16, fontweight="bold", pad=15)
    ax.grid(axis="y", alpha=0.3)

    return _save_chart(fig, "rating_distribution.png")


def generate_brand_comparison_chart() -> Optional[str]:
    """Generate a grouped bar chart comparing brands by product count and avg rating."""
    df = _get_dataframe()
    if df is None:
        return None

    brand_stats = (
        df.groupby("brand")
        .agg(count=("brand", "size"), avg_price=("price", "mean"))
        .sort_values("count", ascending=False)
        .head(10)
    )

    if brand_stats.empty:
        plt.close()
        return None

    fig, ax1 = plt.subplots(figsize=(12, 6))

    x = np.arange(len(brand_stats))
    width = 0.4

    ax1.bar(
        x - width / 2, brand_stats["count"], width,
        label="Product Count", color=ACCENT_COLORS[0], alpha=0.85,
        edgecolor=DARK_BG,
    )

    ax1.set_ylabel("Product Count", fontsize=12, color=ACCENT_COLORS[0])
    ax1.set_xticks(x)
    ax1.set_xticklabels(
        brand_stats.index,
        rotation=45,
        ha="right",
        fontsize=10)
    ax1.tick_params(axis="y", labelcolor=ACCENT_COLORS[0])

    ax2 = ax1.twinx()
    ax2.bar(
        x + width / 2, brand_stats["avg_price"], width,
        label="Avg Price (₹)", color=ACCENT_COLORS[1], alpha=0.85,
        edgecolor=DARK_BG,
    )
    ax2.set_ylabel("Average Price (₹)", fontsize=12, color=ACCENT_COLORS[1])
    ax2.tick_params(axis="y", labelcolor=ACCENT_COLORS[1])

    ax1.set_title("Brand Comparison: Products & Pricing",
                  fontsize=16, fontweight="bold", pad=15)

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(
        lines1 + lines2, labels1 + labels2,
        loc="upper right", facecolor=CARD_BG, edgecolor=GRID_COLOR,
        labelcolor=TEXT_COLOR,
    )

    fig.tight_layout()
    return _save_chart(fig, "brand_comparison.png")


def generate_review_distribution_chart() -> Optional[str]:
    """Generate a histogram of review count distribution."""
    df = _get_dataframe()
    if df is None:
        return None

    fig, ax = plt.subplots(figsize=(10, 6))

    reviews = df["reviews"].dropna()
    if reviews.empty:
        plt.close(fig)
        return None

    ax.hist(
        reviews, bins=15, color=ACCENT_COLORS[4], alpha=0.85,
        edgecolor=DARK_BG, linewidth=0.8,
    )
    ax.set_xlabel("Number of Reviews", fontsize=12, fontweight="500")
    ax.set_ylabel("Number of Products", fontsize=12, fontweight="500")
    ax.set_title(
        "Review Count Distribution",
        fontsize=16,
        fontweight="bold",
        pad=15)
    ax.grid(axis="y", alpha=0.3)

    return _save_chart(fig, "review_distribution.png")


def generate_price_vs_rating_scatter() -> Optional[str]:
    """Generate a scatter plot of price vs. rating, colored by category."""
    df = _get_dataframe()
    if df is None:
        return None

    df_valid = df.dropna(subset=["price", "rating"])
    if df_valid.empty:
        return None

    fig, ax = plt.subplots(figsize=(10, 6))

    categories = df_valid["category"].unique()
    for i, cat in enumerate(categories):
        cat_data = df_valid[df_valid["category"] == cat]
        ax.scatter(
            cat_data["rating"], cat_data["price"],
            label=cat, color=ACCENT_COLORS[i % len(ACCENT_COLORS)],
            alpha=0.7, s=60, edgecolors=DARK_BG, linewidth=0.5,
        )

    ax.set_xlabel("Rating (Stars)", fontsize=12, fontweight="500")
    ax.set_ylabel("Price (₹)", fontsize=12, fontweight="500")
    ax.set_title("Price vs. Rating", fontsize=16, fontweight="bold", pad=15)
    ax.legend(
        facecolor=CARD_BG, edgecolor=GRID_COLOR, labelcolor=TEXT_COLOR,
    )
    ax.grid(alpha=0.3)

    return _save_chart(fig, "price_vs_rating.png")


def generate_all_charts() -> dict[str, Optional[str]]:
    """
    Generate all analytics charts and return their file paths.

    Returns:
        A dict mapping chart names to their relative static file paths.
    """
    logger.info("Generating all analytics charts...")

    charts = {
        "price_distribution": generate_price_distribution_chart(),
        "category_price": generate_category_price_chart(),
        "rating_distribution": generate_rating_distribution_chart(),
        "brand_comparison": generate_brand_comparison_chart(),
        "review_distribution": generate_review_distribution_chart(),
        "price_vs_rating": generate_price_vs_rating_scatter(),
    }

    generated = sum(1 for v in charts.values() if v is not None)
    logger.info(f"Generated {generated}/{len(charts)} charts.")

    return charts
