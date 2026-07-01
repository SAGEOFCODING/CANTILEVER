"""
Configuration module for the E-Commerce Product Intelligence Platform.

Centralizes all application settings including database, scraper,
analytics, and Flask configurations.
"""

import os
from pathlib import Path


# ─── Base Directory ─────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent


class Config:
    """Application configuration with sensible defaults."""

    # ── Flask Settings ────────────────────────────────────────────────────
    SECRET_KEY: str = os.environ.get(
        "SECRET_KEY", "ecommerce-intel-platform-dev-key-2024")
    DEBUG: bool = os.environ.get("FLASK_DEBUG", "True").lower() == "true"

    # ── Database Settings ─────────────────────────────────────────────────
    DATABASE_DIR: Path = BASE_DIR / "data"
    DATABASE_NAME: str = "products.db"
    DATABASE_URI: str = os.environ.get(
        "DATABASE_URI",
        f"sqlite:///{DATABASE_DIR / DATABASE_NAME}"
    )

    # ── Scraper Settings ──────────────────────────────────────────────────
    SCRAPER_BASE_URL: str = "https://webscraper.io"
    SCRAPER_CATEGORIES: dict[str, str] = {
        "Laptops": "/test-sites/e-commerce/static/computers/laptops",
        "Tablets": "/test-sites/e-commerce/static/computers/tablets",
        "Phones": "/test-sites/e-commerce/static/phones/touch",
    }
    SCRAPER_USER_AGENTS: list[str] = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    ]
    SCRAPER_REQUEST_DELAY: tuple[float, float] = (
        1.0, 3.0)  # Random delay range in seconds
    SCRAPER_MAX_RETRIES: int = 3
    SCRAPER_TIMEOUT: int = 15  # Request timeout in seconds

    # ── Currency Settings ─────────────────────────────────────────────────
    USD_TO_INR_RATE: float = 83.0  # Fixed conversion rate
    CURRENCY_SYMBOL: str = "₹"

    # ── Pagination Settings ───────────────────────────────────────────────
    PRODUCTS_PER_PAGE: int = 12

    # ── Directory Settings ────────────────────────────────────────────────
    STATIC_DIR: Path = BASE_DIR / "static"
    CHARTS_DIR: Path = STATIC_DIR / "charts"
    EXPORTS_DIR: Path = BASE_DIR / "exports"
    LOGS_DIR: Path = BASE_DIR / "logs"
    TEMPLATES_DIR: Path = BASE_DIR / "templates"

    # ── Logging Settings ──────────────────────────────────────────────────
    LOG_FILE: str = "app.log"
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"

    @classmethod
    def init_directories(cls) -> None:
        """Create required directories if they don't exist."""
        directories = [
            cls.DATABASE_DIR,
            cls.CHARTS_DIR,
            cls.EXPORTS_DIR,
            cls.LOGS_DIR,
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)


class DevelopmentConfig(Config):
    """Development-specific settings."""
    DEBUG = True


class ProductionConfig(Config):
    """Production-specific settings."""
    DEBUG = False
    LOG_LEVEL = "WARNING"


# ─── Config Map ──────────────────────────────────────────────────────────────
config_map: dict[str, type[Config]] = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
