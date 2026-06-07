"""
Bazowa klasa scrapera Playwright + helpery parsowania cen.
"""

import re
import logging
from typing import Optional
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext

logger = logging.getLogger(__name__)

# Regex do wyciągania liczb z ciągów tekstowych
PRICE_RE = re.compile(r"[\d\s\u00a0]+[,.]?\d*")


def parse_price(text: str) -> Optional[float]:
    """
    Parsuje cenę z polskiego/europejskiego formatu:
    '16 774,00 zł' → 16774.0
    '16.774,00'    → 16774.0
    '16774'        → 16774.0
    """
    if not text:
        return None
    # usuń symbole walut i nadmiarowe znaki
    t = re.sub(r"[złzPLNEUR€$\s\u00a0]", "", text.strip())
    # obsługa formatu: 16.774,00 (EU) lub 16,774.00 (US)
    if "," in t and "." in t:
        if t.rindex(",") > t.rindex("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif "," in t:
        # tylko przecinek: traktuj jako separator dziesiętny jeśli <= 2 cyfry po nim
        parts = t.split(",")
        if len(parts[-1]) <= 2:
            t = t.replace(",", ".")
        else:
            t = t.replace(",", "")
    try:
        return float(t)
    except ValueError:
        return None


def delivery_within_48h(text: str) -> bool:
    """
    Sprawdza czy tekst wskazuje na dostawę ≤ 48h.
    Akceptuje: '24h', '48h', 'od ręki', 'dostępny', 'natychmiastowa'.
    Odrzuca: '5 dni', '10 dni', '14 dni', '30 dni', '45 dni' itd.
    """
    text_lower = text.lower()

    # Szybka pozytywna lista
    immediate_patterns = [
        r"\b(24\s*h|48\s*h)\b",
        r"od\s+r[eę]ki",
        r"natychmiast",
        r"wysyłka\s+w\s+24",
        r"wysyłka\s+w\s+48",
        r"dostępn[ya]",       # dostępny/dostępna
        r"\bin\s+stock\b",
        r"available",
    ]
    for pat in immediate_patterns:
        if re.search(pat, text_lower):
            # Teraz sprawdzamy czy NIE ma dłuższego terminu
            long_delivery = re.search(
                r"\b(\d{1,2})\s*(dni|day|robocz)",
                text_lower
            )
            if long_delivery:
                days = int(long_delivery.group(1))
                if days > 2:
                    return False
            return True

    # Sprawdź czy wprost podano dni
    long_match = re.search(
        r"\b(\d{1,3})\s*(dni\s+robocz|dni|day|business\s+day)",
        text_lower
    )
    if long_match:
        days = int(long_match.group(1))
        return days <= 2

    # Brak informacji — domyślnie False (bezpieczniej)
    return False


def qty_in_range(qty_text: str) -> bool:
    """
    Sprawdza czy dany przedział ilościowy zawiera 9 sztuk
    i nie przekracza 9.
    Akceptuje: '1-9', '5-9', '3-9', '1+', '1 szt.'
    Odrzuca:   '10+', '10-99', '20+'
    """
    text = qty_text.lower().strip()

    # Szukamy zakresu X-Y
    range_match = re.search(r"(\d+)\s*[-–]\s*(\d+)", text)
    if range_match:
        lo, hi = int(range_match.group(1)), int(range_match.group(2))
        return lo <= 9 and hi <= 9

    # Szukamy X+
    plus_match = re.search(r"(\d+)\s*\+", text)
    if plus_match:
        lo = int(plus_match.group(1))
        return lo <= 9

    # Szukamy samej liczby
    num_match = re.search(r"(\d+)", text)
    if num_match:
        n = int(num_match.group(1))
        return n <= 9

    # Brak informacji — traktujemy jako 1 szt. (OK)
    return True


class BaseScraper:
    """Bazowy scraper Playwright dla wszystkich mennic."""

    MINT_ID   = ""
    MINT_NAME = ""
    BASE_URL  = ""

    def __init__(self):
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page:    Optional[Page] = None
        self._pw      = None

    def __enter__(self):
        self._pw = sync_playwright().start()
        self._browser = self._pw.chromium.launch(
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        self._context = self._browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            locale="pl-PL",
        )
        self._page = self._context.new_page()
        return self

    def __exit__(self, *args):
        try:
            if self._page:    self._page.close()
            if self._context: self._context.close()
            if self._browser: self._browser.close()
            if self._pw:      self._pw.stop()
        except Exception as e:
            logger.warning(f"Cleanup error: {e}")

    def navigate(self, url: str, wait: str = "networkidle", timeout: int = 30000):
        """Nawiguj do URL i poczekaj na załadowanie."""
        try:
            self._page.goto(url, wait_until=wait, timeout=timeout)
        except Exception as e:
            logger.warning(f"navigate {url}: {e}")
            # Spróbuj z domcontentloaded
            try:
                self._page.goto(url, wait_until="domcontentloaded", timeout=timeout)
            except Exception as e2:
                logger.error(f"navigate retry {url}: {e2}")

    def close_cookie_banner(self):
        """Zamknij typowe banery cookies."""
        selectors = [
            "button:has-text('Akceptuj')",
            "button:has-text('Zgadzam się')",
            "button:has-text('Akceptuję')",
            "button:has-text('Accept')",
            "button:has-text('OK')",
            "[id*='cookie'] button",
            "[class*='cookie'] button",
            ".btn-accept",
            "#accept-cookies",
        ]
        for sel in selectors:
            try:
                btn = self._page.locator(sel).first
                if btn.is_visible(timeout=1000):
                    btn.click()
                    self._page.wait_for_timeout(500)
                    return
            except Exception:
                pass

    def scrape(self) -> list[dict]:
        """
        Zwraca listę słowników:
        {
            "product_id": int,
            "price_pln":  float,
            "qty_label":  str,   # np. "1-9 szt."
            "delivery":   str,   # np. "48h"
            "url":        str,
        }
        """
        raise NotImplementedError
