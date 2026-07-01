"""
Abstract base scraper with HTTP fetching, retry logic, and pagination.

Subclasses implement site-specific parsing by overriding `parse_products()`.
The base class handles the generic concerns: rate limiting, retries with
exponential backoff, user-agent rotation, and page traversal.
"""

import logging
import random
import time
from abc import ABC, abstractmethod
from typing import Any, Optional

import requests
from requests.exceptions import RequestException

from config import Config

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """
    Abstract base class for web scrapers.

    Provides:
        - HTTP GET with retry logic and exponential backoff
        - Randomized user-agent headers
        - Configurable rate limiting
        - Pagination support
        - Structured logging

    Subclasses must implement:
        - parse_products(html: str) -> list[dict]
        - get_next_page_url(html: str, current_page: int) -> Optional[str]
    """

    def __init__(self) -> None:
        self.session = requests.Session()
        self.base_url: str = Config.SCRAPER_BASE_URL
        self.max_retries: int = Config.SCRAPER_MAX_RETRIES
        self.timeout: int = Config.SCRAPER_TIMEOUT
        self.delay_range: tuple[float, float] = Config.SCRAPER_REQUEST_DELAY
        self.user_agents: list[str] = Config.SCRAPER_USER_AGENTS

    # ─── HTTP Fetching ────────────────────────────────────────────────────

    def _get_random_headers(self) -> dict[str, str]:
        """Generate request headers with a random user-agent."""
        return {
            "User-Agent": random.choice(self.user_agents),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }

    def _apply_rate_limit(self) -> None:
        """Sleep for a random duration to avoid overwhelming the server."""
        delay = random.uniform(*self.delay_range)
        logger.debug(f"Rate limiting: sleeping {delay:.1f}s")
        time.sleep(delay)

    def fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a page with retry logic and exponential backoff.

        Args:
            url: The full URL to fetch.

        Returns:
            The page HTML as a string, or None on failure.
        """
        for attempt in range(1, self.max_retries + 1):
            try:
                self._apply_rate_limit()

                response = self.session.get(
                    url,
                    headers=self._get_random_headers(),
                    timeout=self.timeout,
                )
                response.raise_for_status()

                logger.info(f"Fetched ({response.status_code}): {url}")
                return response.text

            except RequestException as e:
                wait_time = 2 ** attempt + random.uniform(0, 1)
                logger.warning(
                    f"Attempt {attempt}/{self.max_retries} failed for {url}: {e}. "
                    f"Retrying in {wait_time:.1f}s..."
                )
                if attempt < self.max_retries:
                    time.sleep(wait_time)

        logger.error(f"All {self.max_retries} attempts failed for: {url}")
        return None

    # ─── Abstract Methods ─────────────────────────────────────────────────

    @abstractmethod
    def parse_products(self, html: str) -> list[dict[str, Any]]:
        """
        Parse product data from a page's HTML.

        Must be implemented by subclasses for site-specific parsing.

        Returns:
            A list of product dicts with standardized keys.
        """
        ...

    @abstractmethod
    def get_next_page_url(self, html: str, current_page: int) -> Optional[str]:
        """
        Determine the URL of the next page, if one exists.

        Returns:
            The next page URL, or None if on the last page.
        """
        ...

    # ─── Pagination Handler ───────────────────────────────────────────────

    def scrape_category(
        self,
        category_url: str,
        max_pages: int = 50,
    ) -> list[dict[str, Any]]:
        """
        Scrape all pages of a category listing.

        Follows pagination links until no more pages exist
        or `max_pages` is reached.

        Args:
            category_url: The first page URL of the category.
            max_pages: Safety limit on the number of pages to scrape.

        Returns:
            A combined list of all product dicts from all pages.
        """
        all_products: list[dict[str, Any]] = []
        current_url: Optional[str] = category_url
        page_num = 1

        logger.info(f"Starting category scrape: {category_url}")

        while current_url and page_num <= max_pages:
            logger.info(f"Scraping page {page_num}: {current_url}")

            html = self.fetch_page(current_url)
            if not html:
                logger.error(f"Failed to fetch page {page_num}. Stopping.")
                break

            products = self.parse_products(html)
            if not products:
                logger.info(f"No products found on page {page_num}. Stopping.")
                break

            all_products.extend(products)
            logger.info(
                f"Page {page_num}: found {len(products)} products "
                f"(total: {len(all_products)})"
            )

            # Check for next page
            next_url = self.get_next_page_url(html, page_num)
            current_url = next_url
            page_num += 1

        logger.info(
            f"Category scrape complete. Total products: {len(all_products)}"
        )
        return all_products
