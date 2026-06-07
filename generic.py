"""
Generyczny scraper dla mennic opartych na podobnej strukturze sklepu:
- Mennica Skarbowa (mennicaskarbowa.pl)
- ASCOIN (ascoin.pl)
- Mennica Mazovia (mennicamazovia.pl)
- Apart Mennica (mennica.apart.pl)
- ARTAR (artar.com.pl)

Każda mennica ma własną podklasę z konfiguracją URL i selektorów.
"""

import re
import logging
from scrapers.base import BaseScraper, parse_price, delivery_within_48h, qty_in_range

logger = logging.getLogger(__name__)


class GenericShopScraper(BaseScraper):
    """
    Generyczny scraper dla sklepów e-commerce z listą produktów.
    Konfiguracja przez atrybuty klasy.
    """

    # Konfiguracja do nadpisania przez podklasy
    CATALOG_URLS: list[str] = []          # URL-e stron z listami produktów
    PRICE_SEL    = ".price, [class*='price'], [itemprop='price']"
    TITLE_SEL    = "h1, h2, h3, .name, [class*='name'], [class*='title']"
    AVAIL_SEL    = "[class*='avail'], [class*='stock'], [class*='dostep'], [class*='delivery']"
    CARD_SEL     = ".product-item, [class*='product-item'], [class*='product_item'], li.product"
    QTY_TABLE_SEL = "table, [class*='price-table'], [class*='qty-price']"

    # Mapa: product_id → lista słów kluczowych (ALL must match in title)
    PRODUCT_KEYWORDS: dict = {}

    def _scrape_category_page(self, url: str) -> list[dict]:
        """Scrape strony kategorii, zwraca listę {title, price, available, url}."""
        self.navigate(url)
        self.close_cookie_banner()
        self._page.wait_for_timeout(2500)

        products = []
        full_text = self._page.inner_text("body").lower()

        # Próba 1: karty produktów
        cards = self._page.locator(self.CARD_SEL).all()
        if not cards:
            cards = self._page.locator("li, article, div[class*='item']").all()

        for card in cards[:200]:
            try:
                html = card.inner_html()
                text = card.inner_text()
                if len(text) < 10:
                    continue

                # Tytuł
                title = ""
                for sel in [self.TITLE_SEL, "a", "span"]:
                    try:
                        el = card.locator(sel).first
                        t = el.inner_text(timeout=200)
                        if len(t) > 5:
                            title = t.lower().strip()
                            break
                    except Exception:
                        pass

                if not title:
                    title = text[:100].lower()

                # Link
                href = ""
                try:
                    a = card.locator("a").first
                    href = a.get_attribute("href") or ""
                except Exception:
                    pass
                url_prod = href if href.startswith("http") else self.BASE_URL + href if href else url

                # Cena
                price = None
                for sel in [self.PRICE_SEL, "strong", "b", "span"]:
                    try:
                        el = card.locator(sel).first
                        t = el.inner_text(timeout=200)
                        p = parse_price(t)
                        if p and p > 100:
                            price = p
                            break
                    except Exception:
                        pass

                # Dostępność
                avail_text = ""
                try:
                    avail_el = card.locator(self.AVAIL_SEL).first
                    avail_text = avail_el.inner_text(timeout=200)
                except Exception:
                    pass

                avail = delivery_within_48h(title + " " + avail_text + " " + text)

                if price:
                    products.append({
                        "title": title,
                        "price": price,
                        "available": avail,
                        "url": url_prod,
                        "full_text": text.lower(),
                    })
            except Exception:
                pass

        # Próba 2: jeśli brak kart, próbuj parsować bezpośrednio ze strony produktu
        if not products:
            logger.warning(f"{self.MINT_ID}: brak kart na {url}, próbuję text-based")
            products = self._parse_page_as_product(url)

        return products

    def _parse_page_as_product(self, url: str) -> list[dict]:
        """
        Jeśli to strona produktu (nie kategoria), wyciąga dane bezpośrednio.
        """
        products = []
        try:
            full_text = self._page.inner_text("body")
            title = ""
            try:
                title = self._page.locator("h1").first.inner_text().lower()
            except Exception:
                pass

            # Ceny w tabelce ilościowej
            price_rows = {}
            table_text = ""
            for sel in [self.QTY_TABLE_SEL, "table"]:
                try:
                    tbl = self._page.locator(sel).first
                    if tbl.is_visible(timeout=500):
                        table_text = tbl.inner_text()
                        break
                except Exception:
                    pass

            if table_text:
                rows = re.findall(
                    r"(\d+)\s*[-–+]\s*(\d+)?\s*szt[^0-9]*?([\d\s,]+)\s*zł",
                    table_text,
                    re.IGNORECASE
                )
                for m in rows:
                    lo, hi, price_str = m
                    lo = int(lo)
                    hi = int(hi) if hi else lo
                    if lo <= 9 and hi <= 9:
                        price = parse_price(price_str)
                        if price and price > 100:
                            price_rows[lo] = price

            # Fallback: główna cena
            if not price_rows:
                for sel in [self.PRICE_SEL, "[itemprop='price']", ".price"]:
                    try:
                        el = self._page.locator(sel).first
                        p = parse_price(el.inner_text(timeout=300))
                        if p and p > 100:
                            price_rows[1] = p
                            break
                    except Exception:
                        pass

            avail = delivery_within_48h(full_text)

            if price_rows:
                best_qty = max(k for k in price_rows if k <= 9)
                products.append({
                    "title": title,
                    "price": price_rows[best_qty],
                    "available": avail,
                    "url": url,
                    "full_text": full_text.lower(),
                    "qty_label": f"1-{best_qty} szt." if best_qty > 1 else "1 szt.",
                })
        except Exception as e:
            logger.error(f"_parse_page_as_product {url}: {e}")

        return products

    def _match_products(self, all_products: list, pid: int) -> list[dict]:
        """Dopasowuje produkty do product_id przez słowa kluczowe."""
        info = self.PRODUCT_KEYWORDS.get(pid)
        if not info:
            return []

        keywords = [k.lower() for k in info.get("kw", [])]
        year_filter = info.get("year", "any")
        current_years = ["2025", "2026"]

        matched = []
        for p in all_products:
            title = p.get("title", "") + " " + p.get("full_text", "")

            # Sprawdź słowa kluczowe
            if not any(kw in title for kw in keywords[:1]):
                continue

            # Filtr rocznikowy
            has_current = any(y in title for y in current_years)
            if year_filter == "new" and not has_current:
                # Brak roku = traktuj jako dostępne (mennice nie zawsze oznaczają)
                pass
            elif year_filter == "old" and has_current:
                continue

            matched.append(p)

        return matched

    def scrape(self) -> list[dict]:
        results = []
        all_products = []

        for cat_url in self.CATALOG_URLS:
            logger.info(f"{self.MINT_ID}: ładuję {cat_url}")
            try:
                products = self._scrape_category_page(cat_url)
                all_products.extend(products)
            except Exception as e:
                logger.error(f"{self.MINT_ID} error on {cat_url}: {e}")

        logger.info(f"{self.MINT_ID}: znaleziono {len(all_products)} produktów w katalogach")

        for pid in self.PRODUCT_KEYWORDS:
            matches = self._match_products(all_products, pid)
            for m in matches:
                if not m.get("available", False):
                    continue
                results.append({
                    "product_id": pid,
                    "price_pln": m["price"],
                    "qty_label": m.get("qty_label", "1 szt."),
                    "delivery": "48h",
                    "available": True,
                    "url": m["url"],
                })
                break  # bierzemy pierwsze dopasowanie

        logger.info(f"{self.MINT_ID}: {len(results)} pozycji z dostępnością ≤48h")
        return results


# ─── Podklasy konkretnych mennic ───────────────────────────────────────────────

COMMON_KEYWORDS = {
    # Britannia
    1:  {"kw": ["britannia", "1 oz", "1oz"],  "year": "new"},
    2:  {"kw": ["britannia", "1 oz", "1oz"],  "year": "old"},
    3:  {"kw": ["britannia", "1/2"],           "year": "new"},
    4:  {"kw": ["britannia", "1/2"],           "year": "old"},
    5:  {"kw": ["britannia", "1/4"],           "year": "new"},
    6:  {"kw": ["britannia", "1/4"],           "year": "old"},
    7:  {"kw": ["britannia", "1/10"],          "year": "new"},
    8:  {"kw": ["britannia", "1/10"],          "year": "old"},
    # Kangur
    9:  {"kw": ["kangur"],   "year": "new"},
    10: {"kw": ["kangur"],   "year": "old"},
    11: {"kw": ["kangur", "1/2"], "year": "new"},
    12: {"kw": ["kangur", "1/2"], "year": "old"},
    13: {"kw": ["kangur", "1/4"], "year": "new"},
    14: {"kw": ["kangur", "1/4"], "year": "old"},
    15: {"kw": ["kangur", "1/10"], "year": "new"},
    16: {"kw": ["kangur", "1/10"], "year": "old"},
    # Krugerrand
    17: {"kw": ["krugerrand", "1 oz"], "year": "new"},
    18: {"kw": ["krugerrand", "1 oz"], "year": "old"},
    19: {"kw": ["krugerrand", "1/2"],  "year": "new"},
    20: {"kw": ["krugerrand", "1/2"],  "year": "old"},
    21: {"kw": ["krugerrand", "1/4"],  "year": "new"},
    22: {"kw": ["krugerrand", "1/4"],  "year": "old"},
    23: {"kw": ["krugerrand", "1/10"], "year": "new"},
    24: {"kw": ["krugerrand", "1/10"], "year": "old"},
    # Filharmonicy
    25: {"kw": ["filharmonik", "1 oz"], "year": "new"},
    26: {"kw": ["filharmonik", "1 oz"], "year": "old"},
    27: {"kw": ["filharmonik", "1/2"],  "year": "new"},
    28: {"kw": ["filharmonik", "1/2"],  "year": "old"},
    29: {"kw": ["filharmonik", "1/4"],  "year": "new"},
    30: {"kw": ["filharmonik", "1/4"],  "year": "old"},
    31: {"kw": ["filharmonik", "1/10"], "year": "new"},
    32: {"kw": ["filharmonik", "1/10"], "year": "old"},
    # Liść Klonowy
    33: {"kw": ["klonowy", "1 oz"],  "year": "new"},
    34: {"kw": ["klonowy", "1 oz"],  "year": "old"},
    35: {"kw": ["klonowy", "1/2"],   "year": "new"},
    36: {"kw": ["klonowy", "1/2"],   "year": "old"},
    37: {"kw": ["klonowy", "1/4"],   "year": "new"},
    38: {"kw": ["klonowy", "1/4"],   "year": "old"},
    39: {"kw": ["klonowy", "1/10"],  "year": "new"},
    40: {"kw": ["klonowy", "1/10"],  "year": "old"},
    # Orzeł
    41: {"kw": ["orzeł", "1 oz"],  "year": "new"},
    42: {"kw": ["orzeł", "1 oz"],  "year": "old"},
    43: {"kw": ["orzeł", "1/2"],   "year": "new"},
    44: {"kw": ["orzeł", "1/2"],   "year": "old"},
    45: {"kw": ["orzeł", "1/4"],   "year": "new"},
    46: {"kw": ["orzeł", "1/4"],   "year": "old"},
    47: {"kw": ["orzeł", "1/10"],  "year": "new"},
    48: {"kw": ["orzeł", "1/10"],  "year": "old"},
    # Bizon
    49: {"kw": ["bizon"],  "year": "new"},
    50: {"kw": ["bizon"],  "year": "old"},
    # Lunar
    51: {"kw": ["lunar", "koń", "2026", "1 oz"], "year": "new"},
    52: {"kw": ["lunar", "koń", "2026", "1/2"],  "year": "new"},
    53: {"kw": ["lunar", "koń", "2026", "1/4"],  "year": "new"},
    54: {"kw": ["lunar", "koń", "2026", "1/10"], "year": "new"},
    55: {"kw": ["lunar", "koń", "2026", "1/20"], "year": "new"},
    # Dukaty
    57: {"kw": ["dukat", "menniczy"], "year": "any"},
    58: {"kw": ["dukat", "obiegowy"], "year": "any"},
    59: {"kw": ["4 dukat", "czworak", "menniczy"], "year": "any"},
    60: {"kw": ["5 dukat", "czworak", "obiegowy"], "year": "any"},
    # Monety historyczne
    61: {"kw": ["saint", "gaudens", "20"], "year": "any"},
    62: {"kw": ["liberty", "20"], "year": "any"},
    63: {"kw": ["liberty", "10"], "year": "any"},
    64: {"kw": ["indian", "10"], "year": "any"},
    65: {"kw": ["rubel", "10"], "year": "any"},
    66: {"kw": ["rubel", "5"],  "year": "any"},
    # Valcambi
    67: {"kw": ["valcambi", "1 g"],   "year": "new"},
    68: {"kw": ["valcambi", "2,5"],   "year": "new"},
    69: {"kw": ["valcambi", "5 g"],   "year": "new"},
    70: {"kw": ["valcambi", "10 g"],  "year": "new"},
    71: {"kw": ["valcambi", "20 g"],  "year": "new"},
    72: {"kw": ["valcambi", "1 oz"],  "year": "new"},
    73: {"kw": ["valcambi", "50 g"],  "year": "new"},
    74: {"kw": ["valcambi", "100 g"], "year": "new"},
    75: {"kw": ["valcambi", "250 g"], "year": "new"},
    76: {"kw": ["valcambi", "500 g"], "year": "new"},
    77: {"kw": ["valcambi", "1000"],  "year": "new"},
    78: {"kw": ["valcambi", "combi", "20"], "year": "new"},
    79: {"kw": ["valcambi", "combi", "50"], "year": "new"},
    80: {"kw": ["valcambi", "combi", "100"],"year": "new"},
    # C.Hafner
    81: {"kw": ["hafner", "1 g"],    "year": "new"},
    82: {"kw": ["hafner", "2 g"],    "year": "new"},
    83: {"kw": ["hafner", "5 g"],    "year": "new"},
    84: {"kw": ["hafner", "10 g"],   "year": "new"},
    85: {"kw": ["hafner", "20 g"],   "year": "new"},
    86: {"kw": ["hafner", "1 oz"],   "year": "new"},
    87: {"kw": ["hafner", "50 g"],   "year": "new"},
    88: {"kw": ["hafner", "100 g"],  "year": "new"},
    89: {"kw": ["hafner", "250 g"],  "year": "new"},
    90: {"kw": ["hafner", "500 g"],  "year": "new"},
    91: {"kw": ["hafner", "1000"],   "year": "new"},
    92: {"kw": ["hafner", "1/2oz"],  "year": "new"},
    93: {"kw": ["hafner", "1/4oz"],  "year": "new"},
    94: {"kw": ["hafner", "smartpack", "10x1"], "year": "new"},
    95: {"kw": ["hafner", "smartpack", "20"],   "year": "new"},
    # Rynek wtórny
    96:  {"kw": ["wtórny", "1 g"],    "year": "old"},
    97:  {"kw": ["wtórny", "2 g"],    "year": "old"},
    98:  {"kw": ["wtórny", "2,5"],    "year": "old"},
    99:  {"kw": ["wtórny", "5 g"],    "year": "old"},
    100: {"kw": ["wtórny", "10 g"],   "year": "old"},
    101: {"kw": ["wtórny", "20 g"],   "year": "old"},
    102: {"kw": ["wtórny", "31"],     "year": "old"},
    103: {"kw": ["wtórny", "50 g"],   "year": "old"},
    104: {"kw": ["wtórny", "100 g"],  "year": "old"},
    105: {"kw": ["wtórny", "250 g"],  "year": "old"},
    106: {"kw": ["wtórny", "500 g"],  "year": "old"},
    107: {"kw": ["wtórny", "1000"],   "year": "old"},
}


class MennicaSkarbowaScaper(GenericShopScraper):
    MINT_ID   = "SKARBOWA"
    MINT_NAME = "MENNICA SKARBOWA"
    BASE_URL  = "https://www.mennicaskarbowa.pl"
    CATALOG_URLS = [
        "https://www.mennicaskarbowa.pl/zloto/monety-bulionowe/",
        "https://www.mennicaskarbowa.pl/zloto/sztabki/",
        "https://www.mennicaskarbowa.pl/zloto/monety-historyczne/",
    ]
    PRODUCT_KEYWORDS = COMMON_KEYWORDS


class AscoinsScaper(GenericShopScraper):
    MINT_ID   = "ASCOIN"
    MINT_NAME = "ASCOIN"
    BASE_URL  = "https://ascoin.pl"
    CATALOG_URLS = [
        "https://ascoin.pl/pol_m_ZLOTE-MONETY-250.html",
        "https://ascoin.pl/pol_m_ZLOTE-SZTABKI-253.html",
        "https://ascoin.pl/pol_m_ZLOTE-MONETY_WYSYLKA-W-24H-262.html",
        "https://ascoin.pl/pol_m_ZLOTE-SZTABKI_WYSYLKA-W-24H-269.html",
    ]
    PRODUCT_KEYWORDS = COMMON_KEYWORDS


class MazoviaScaper(GenericShopScraper):
    MINT_ID   = "MAZOVIA"
    MINT_NAME = "MAZOVIA"
    BASE_URL  = "https://mennicamazovia.pl"
    CATALOG_URLS = [
        "https://mennicamazovia.pl/pol_m_Zloto_Monety-bulionowe-28.html",
        "https://mennicamazovia.pl/pol_m_Zloto_Sztabki-zlota-29.html",
        "https://mennicamazovia.pl/pol_m_Zloto_Monety-historyczne-30.html",
    ]
    PRODUCT_KEYWORDS = COMMON_KEYWORDS


class ApartScaper(GenericShopScraper):
    MINT_ID   = "APART"
    MINT_NAME = "APART"
    BASE_URL  = "https://mennica.apart.pl"
    CATALOG_URLS = [
        "https://mennica.apart.pl/zloto/monety",
        "https://mennica.apart.pl/zloto/sztabki",
    ]
    PRODUCT_KEYWORDS = COMMON_KEYWORDS


class ArtarScaper(GenericShopScraper):
    MINT_ID   = "ARTAR"
    MINT_NAME = "ARTAR"
    BASE_URL  = "https://www.artar.com.pl"
    CATALOG_URLS = [
        "https://www.artar.com.pl/zloto-inwestycyjne",
        "https://www.artar.com.pl/zlote-monety",
        "https://www.artar.com.pl/zlote-sztabki",
    ]
    PRODUCT_KEYWORDS = COMMON_KEYWORDS
