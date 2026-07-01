"""
WebScraper.io e-commerce test site scraper.

Parses product listing pages from webscraper.io/test-sites/e-commerce/static,
extracting product data from the structured HTML (Schema.org markup).

Site structure:
    /computers/laptops  — 117 items, paginated (?page=1..N)
    /computers/tablets  — items, paginated
    /phones/touch       — items, paginated

Each product card contains: title, price (USD), description, rating,
review count, image URL, and product detail link.
"""

import logging
import re
from typing import Any, Optional
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from config import Config
from scraper.base_scraper import BaseScraper
from scraper.validators import clean_product_data, validate_product

logger = logging.getLogger(__name__)

# ─── Known Brands ───────────────────────────────────────────────────────
# Used to extract brand from product titles when it's the first word.
KNOWN_BRANDS = {
    "Acer", "Apple", "Asus", "Dell", "Fujitsu", "Gateway", "HP", "Huawei",
    "Lenovo", "LG", "Microsoft", "Nokia", "Packard", "Samsung", "Sony",
    "ThinkPad", "Toshiba", "ProBook", "Aspire", "IdeaPad", "Inspiron",
    "Galaxy", "iPhone", "iPad", "iMac", "MacBook",
}


class WebScraperIOScraper(BaseScraper):
    """
    Scraper for webscraper.io's e-commerce test site.

    Inherits HTTP fetching, retry logic, and pagination from BaseScraper.
    Implements site-specific parsing using BeautifulSoup with lxml.
    """

    def __init__(self) -> None:
        super().__init__()
        self.categories: dict[str, str] = Config.SCRAPER_CATEGORIES
        self.usd_to_inr: float = Config.USD_TO_INR_RATE

    # ─── Category URLs ────────────────────────────────────────────────────

    def get_category_url(self, category_name: str) -> str:
        """Build the full URL for a category listing page."""
        path = self.categories.get(category_name, "")
        return urljoin(self.base_url, path)

    def get_available_categories(self) -> list[str]:
        """Return the list of configured category names."""
        return list(self.categories.keys())

    # ─── Parsing ──────────────────────────────────────────────────────────

    def parse_products(self, html: str) -> list[dict[str, Any]]:
        """
        Parse product cards from a category listing page.

        Uses Schema.org Product markup for reliable extraction:
            - Title from a.title[title] attribute
            - Price from span[itemprop="price"]
            - Description from p[itemprop="description"]
            - Rating from p[data-rating] attribute
            - Review count from span[itemprop="reviewCount"]
            - Image from img[itemprop="image"][src]
            - Product URL from a.title[href]
        """
        soup = BeautifulSoup(html, "lxml")
        product_cards = soup.select("div.card.thumbnail")
        products: list[dict[str, Any]] = []

        for card in product_cards:
            try:
                product = self._parse_single_card(card)
                if product:
                    products.append(product)
            except Exception as e:
                logger.warning(f"Failed to parse product card: {e}")
                continue

        return products

    def _parse_single_card(self, card) -> Optional[dict[str, Any]]:
        """Parse a single product card element into a validated dict."""

        # ── Title ─────────────────────────────────────────────────────
        title_link = card.select_one("a.title")
        if not title_link:
            return None
        title = title_link.get(
            "title",
            "").strip() or title_link.get_text(
            strip=True)

        # ── Price (USD → INR) ─────────────────────────────────────────
        price_elem = card.select_one("span[itemprop='price']")
        price_usd = 0.0
        if price_elem:
            price_text = price_elem.get_text(strip=True)
            price_match = re.search(r"[\d.]+", price_text)
            if price_match:
                price_usd = float(price_match.group())

        price_inr = round(price_usd * self.usd_to_inr, 2)

        # ── Description ───────────────────────────────────────────────
        desc_elem = card.select_one("p.description, p[itemprop='description']")
        description = desc_elem.get_text(strip=True) if desc_elem else None

        # ── Rating ────────────────────────────────────────────────────
        rating_elem = card.select_one("p[data-rating]")
        rating = None
        if rating_elem:
            try:
                rating = float(rating_elem.get("data-rating", 0))
            except (ValueError, TypeError):
                rating = None

        # ── Review Count ──────────────────────────────────────────────
        review_elem = card.select_one("span[itemprop='reviewCount']")
        reviews = 0
        if review_elem:
            try:
                reviews = int(review_elem.get_text(strip=True))
            except (ValueError, TypeError):
                reviews = 0

        # ── Image URL ─────────────────────────────────────────────────
        img_elem = card.select_one("img[itemprop='image'], img.image")
        image_url = None
        if img_elem:
            image_src = img_elem.get("src", "")
            image_url = urljoin(self.base_url, image_src)

        # ── Product URL ───────────────────────────────────────────────
        product_href = title_link.get("href", "")
        product_url = urljoin(self.base_url,
                              product_href) if product_href else None

        # ── Brand (extracted from title) ──────────────────────────────
        brand = self._extract_brand(title)

        # ── Category (derived from URL path) ──────────────────────────
        self._extract_category_from_url(product_url)

        # ── Build & Validate ──────────────────────────────────────────
        raw_data = {
            "title": title,
            "price": price_inr,
            "original_price_usd": price_usd,
            "rating": rating,
            "reviews": reviews,
            "description": description,
            "category": "Other",  # Will be overwritten by scrape_selected_categories
            "brand": brand,
            "image_url": image_url,
            "product_url": product_url,
            "availability": "In Stock",
        }

        cleaned = clean_product_data(raw_data)
        is_valid, errors = validate_product(cleaned)

        if not is_valid:
            logger.warning(f"Skipping invalid product '{title}': {errors}")
            return None

        return cleaned

    def _extract_brand(self, title: str) -> str:
        """
        Extract the brand name from a product title.

        Strategy: check if the first word of the title matches a known brand.
        Fallback: use the first word as the brand.
        """
        if not title:
            return "Unknown"

        words = title.strip().split()
        if not words:
            return "Unknown"

        first_word = words[0]

        # Check against known brands (case-insensitive)
        for brand in KNOWN_BRANDS:
            if first_word.lower() == brand.lower():
                return brand

        # Use first word as brand name
        return first_word

    def _extract_category_from_url(self, url: Optional[str]) -> str:
        """
        Derive the product category from its URL path.

        Maps known URL patterns to clean category names.
        """
        if not url:
            return "Other"

        url_lower = url.lower()
        if "laptop" in url_lower or "computer" in url_lower:
            return "Laptops"
        elif "tablet" in url_lower:
            return "Tablets"
        elif "phone" in url_lower or "touch" in url_lower:
            return "Phones"

        return "Other"

    # ─── Pagination ───────────────────────────────────────────────────────

    def get_next_page_url(self, html: str, current_page: int) -> Optional[str]:
        """
        Find the URL of the next page from pagination links.

        Looks for an <a> element with class 'next' in the pagination nav.
        Returns None if no next page exists.
        """
        soup = BeautifulSoup(html, "lxml")

        # Look for the "next" pagination link
        next_link = soup.select_one("a.page-link.next")
        if next_link:
            href = next_link.get("href")
            if isinstance(href, list):
                href = href[0]
            if isinstance(href, str) and href:
                return urljoin(self.base_url, href)

        return None

    # ─── High-Level Scrape Methods ────────────────────────────────────────

    def scrape_all_categories(self) -> dict[str, list[dict[str, Any]]]:
        """
        Scrape all configured categories and return results grouped by category.

        Returns:
            {"Laptops": [...], "Tablets": [...], "Phones": [...]}
        """
        results: dict[str, list[dict[str, Any]]] = {}

        for category_name in self.categories:
            category_url = self.get_category_url(category_name)
            logger.info(f"═══ Scraping category: {category_name} ═══")

            products = self.scrape_category(category_url)

            # Ensure the correct category is set
            for product in products:
                product["category"] = category_name

            results[category_name] = products

            logger.info(
                f"═══ {category_name}: {len(products)} products scraped ═══"
            )

        total = sum(len(p) for p in results.values())
        logger.info(
            f"═══ All categories complete. Total: {total} products ═══")

        return results

    def scrape_selected_categories(
        self, category_names: list[str]
    ) -> dict[str, list[dict[str, Any]]]:
        """
        Scrape only the specified categories.

        Args:
            category_names: List of category names to scrape (e.g., ["Laptops", "Phones"])

        Returns:
            Products grouped by category name.
        """
        results: dict[str, list[dict[str, Any]]] = {}

        for name in category_names:
            if name not in self.categories:
                logger.warning(f"Unknown category: {name}. Skipping.")
                continue

            category_url = self.get_category_url(name)
            logger.info(f"═══ Scraping category: {name} ═══")

            products = self.scrape_category(category_url)

            # Ensure the correct category is set
            for product in products:
                product["category"] = name

            results[name] = products

        return results
