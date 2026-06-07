"""
Scraper dla Mennicy Kapitałowej (mennicakapitalowa.pl).

Struktura:
- Produkty oznaczone (48h) lub (24h) w tytule
- Cena widoczna w .price lub [itemprop=price]
- Progowe ceny w tabelce lub liście .product-price-group
"""

import re
import logging
from scrapers.base import BaseScraper, parse_price, delivery_within_48h

logger = logging.getLogger(__name__)

# Mapowanie product_id → fragment URL lub wyszukiwana fraza
KAPITALOWA_PRODUCT_URLS = {
    1:  "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE_Britannia-123.html",
    9:  "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE_Australijski-Kangur-122.html",
    17: "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE_Krugerrand-120.html",
    25: "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE_Wiedenscy-Filharmonicy-118.html",
    33: "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE_Kanadyjski-lisc-klonowy-124.html",
    41: "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE_Amerykanski-Orzel-125.html",
    49: "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE_Amerykanski-Bizon-126.html",
    67: "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-SZTABKI_ZLOTE-SZTABKI-CERTICARD_Valcambi-129.html",
    81: "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-SZTABKI_ZLOTE-SZTABKI-CERTICARD_C-Hafner-130.html",
}

# Mapowanie product_id → słowa kluczowe do filtrowania na stronie kategorii
PRODUCT_KEYWORDS = {
    # Britannia
    1:  {"kw": ["britannia", "1 oz", "1oz"], "year": "new"},
    2:  {"kw": ["britannia", "1 oz", "1oz"], "year": "old"},
    3:  {"kw": ["britannia", "1/2"], "year": "new"},
    4:  {"kw": ["britannia", "1/2"], "year": "old"},
    5:  {"kw": ["britannia", "1/4"], "year": "new"},
    6:  {"kw": ["britannia", "1/4"], "year": "old"},
    7:  {"kw": ["britannia", "1/10"], "year": "new"},
    8:  {"kw": ["britannia", "1/10"], "year": "old"},
    # Kangur
    9:  {"kw": ["kangur", "1 oz"], "year": "new"},
    10: {"kw": ["kangur", "1 oz"], "year": "old"},
    11: {"kw": ["kangur", "1/2"], "year": "new"},
    12: {"kw": ["kangur", "1/2"], "year": "old"},
    13: {"kw": ["kangur", "1/4"], "year": "new"},
    14: {"kw": ["kangur", "1/4"], "year": "old"},
    15: {"kw": ["kangur", "1/10"], "year": "new"},
    16: {"kw": ["kangur", "1/10"], "year": "old"},
    # Krugerrand
    17: {"kw": ["krugerrand", "1 oz"], "year": "new"},
    18: {"kw": ["krugerrand", "1 oz"], "year": "old"},
    19: {"kw": ["krugerrand", "1/2"], "year": "new"},
    20: {"kw": ["krugerrand", "1/2"], "year": "old"},
    21: {"kw": ["krugerrand", "1/4"], "year": "new"},
    22: {"kw": ["krugerrand", "1/4"], "year": "old"},
    23: {"kw": ["krugerrand", "1/10"], "year": "new"},
    24: {"kw": ["krugerrand", "1/10"], "year": "old"},
    # Filharmonicy
    25: {"kw": ["filharmonik", "1 oz"], "year": "new"},
    26: {"kw": ["filharmonik", "1 oz"], "year": "old"},
    27: {"kw": ["filharmonik", "1/2"], "year": "new"},
    28: {"kw": ["filharmonik", "1/2"], "year": "old"},
    29: {"kw": ["filharmonik", "1/4"], "year": "new"},
    30: {"kw": ["filharmonik", "1/4"], "year": "old"},
    31: {"kw": ["filharmonik", "1/10"], "year": "new"},
    32: {"kw": ["filharmonik", "1/10"], "year": "old"},
    # Liść Klonowy
    33: {"kw": ["liść", "klonowy", "1 oz"], "year": "new"},
    34: {"kw": ["liść", "klonowy", "1 oz"], "year": "old"},
    35: {"kw": ["liść", "klonowy", "1/2"], "year": "new"},
    36: {"kw": ["liść", "klonowy", "1/2"], "year": "old"},
    37: {"kw": ["liść", "klonowy", "1/4"], "year": "new"},
    38: {"kw": ["liść", "klonowy", "1/4"], "year": "old"},
    39: {"kw": ["liść", "klonowy", "1/10"], "year": "new"},
    40: {"kw": ["liść", "klonowy", "1/10"], "year": "old"},
    # Orzeł
    41: {"kw": ["orzeł", "eagle", "1 oz"], "year": "new"},
    42: {"kw": ["orzeł", "eagle", "1 oz"], "year": "old"},
    43: {"kw": ["orzeł", "eagle", "1/2"], "year": "new"},
    44: {"kw": ["orzeł", "eagle", "1/2"], "year": "old"},
    45: {"kw": ["orzeł", "eagle", "1/4"], "year": "new"},
    46: {"kw": ["orzeł", "eagle", "1/4"], "year": "old"},
    47: {"kw": ["orzeł", "eagle", "1/10"], "year": "new"},
    48: {"kw": ["orzeł", "eagle", "1/10"], "year": "old"},
    # Bizon
    49: {"kw": ["bizon", "buffalo"], "year": "new"},
    50: {"kw": ["bizon", "buffalo"], "year": "old"},
    # Valcambi
    67: {"kw": ["valcambi", "1g", "1 g"], "year": "new"},
    68: {"kw": ["valcambi", "2,5", "2.5"], "year": "new"},
    69: {"kw": ["valcambi", "5g", "5 g"], "year": "new"},
    70: {"kw": ["valcambi", "10g", "10 g"], "year": "new"},
    71: {"kw": ["valcambi", "20g", "20 g"], "year": "new"},
    72: {"kw": ["valcambi", "1 oz", "31"], "year": "new"},
    73: {"kw": ["valcambi", "50g", "50 g"], "year": "new"},
    74: {"kw": ["valcambi", "100g", "100 g"], "year": "new"},
    75: {"kw": ["valcambi", "250g"], "year": "new"},
    76: {"kw": ["valcambi", "500g"], "year": "new"},
    77: {"kw": ["valcambi", "1000g", "1 kg"], "year": "new"},
    78: {"kw": ["valcambi", "combi", "20g"], "year": "new"},
    79: {"kw": ["valcambi", "combi", "50g"], "year": "new"},
    80: {"kw": ["valcambi", "combi", "100g"], "year": "new"},
    # C.Hafner
    81: {"kw": ["hafner", "1g", "1 g"], "year": "new"},
    82: {"kw": ["hafner", "2g"], "year": "new"},
    83: {"kw": ["hafner", "5g"], "year": "new"},
    84: {"kw": ["hafner", "10g"], "year": "new"},
    85: {"kw": ["hafner", "20g"], "year": "new"},
    86: {"kw": ["hafner", "1 oz", "31"], "year": "new"},
    87: {"kw": ["hafner", "50g"], "year": "new"},
    88: {"kw": ["hafner", "100g"], "year": "new"},
    89: {"kw": ["hafner", "250g"], "year": "new"},
    90: {"kw": ["hafner", "500g"], "year": "new"},
    91: {"kw": ["hafner", "1000g", "1 kg"], "year": "new"},
    92: {"kw": ["hafner", "1/2oz", "15"], "year": "new"},
    93: {"kw": ["hafner", "1/4oz", "7,78"], "year": "new"},
    94: {"kw": ["hafner", "smartpack", "10x1"], "year": "new"},
    95: {"kw": ["hafner", "smartpack", "20g"], "year": "new"},
}


class KapitalowaScaper(BaseScraper):
    MINT_ID   = "KAPITALOWA"
    MINT_NAME = "KAPITAŁOWA"
    BASE_URL  = "https://mennicakapitalowa.pl"

    def _get_products_from_category(self, category_url: str) -> list[dict]:
        """Pobiera listę produktów z URL kategorii."""
        self.navigate(category_url)
        self.close_cookie_banner()
        self._page.wait_for_timeout(2000)

        products = []
        # Karty produktów
        product_cards = self._page.locator(".product-item, .product_item, [class*='product']").all()

        for card in product_cards:
            try:
                title_el = card.locator("h3, h2, .name, [class*='name']").first
                price_el = card.locator("[class*='price'], .price").first
                link_el  = card.locator("a").first
                avail_el = card.locator("[class*='avail'], [class*='stock'], [class*='dostep']").first

                title = title_el.inner_text() if title_el.is_visible(timeout=200) else ""
                price_text = price_el.inner_text() if price_el.is_visible(timeout=200) else ""
                href  = link_el.get_attribute("href") if link_el.is_visible(timeout=200) else ""
                avail_text = avail_el.inner_text() if avail_el.is_visible(timeout=200) else ""

                if not href:
                    continue

                url = href if href.startswith("http") else self.BASE_URL + href
                price = parse_price(price_text)
                avail = delivery_within_48h(title + " " + avail_text)

                if price and price > 10:
                    products.append({
                        "title": title.lower(),
                        "price": price,
                        "available": avail,
                        "url": url,
                    })
            except Exception:
                pass

        return products

    def _match_product(self, products: list, pid: int) -> dict | None:
        """Dopasowuje produkt z listy do product_id."""
        info = PRODUCT_KEYWORDS.get(pid)
        if not info:
            return None

        kw_list = [k.lower() for k in info["kw"]]
        year_filter = info["year"]
        current_years = ["2025", "2026"]

        best = None
        for p in products:
            title = p["title"]

            # Sprawdź słowa kluczowe
            if not all(kw in title for kw in kw_list[:2]):  # przynajmniej 2 pierwsze
                if not any(kw in title for kw in kw_list):
                    continue

            # Filtr rocznikowy
            has_current = any(y in title for y in current_years)
            if year_filter == "new" and not has_current:
                # Szukamy nowych, ale jeśli nie ma oznaczenia roku, dopuszczamy
                pass
            elif year_filter == "old" and has_current:
                continue  # Pomiń nowe roczniki

            # Sprawdź oznaczenie 48h w tytule
            if "(48h)" in title or "(24h)" in title or "48h" in title:
                p_copy = p.copy()
                p_copy["available"] = True
                best = p_copy
                break
            elif best is None:
                best = p

        return best

    def scrape(self) -> list[dict]:
        results = []
        scraped_categories = {}

        for pid, info in PRODUCT_KEYWORDS.items():
            # Znajdź kategorię URL
            cat_url = None
            for base_pid, cat in KAPITALOWA_PRODUCT_URLS.items():
                if pid >= base_pid and pid < base_pid + 10:
                    cat_url = cat
                    break

            # Domyślne kategorie jeśli nie znaleziono
            if not cat_url:
                if pid <= 50:
                    cat_url = "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-MONETY-BULIONOWE-108.html"
                elif pid <= 80:
                    cat_url = "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-SZTABKI-101.html"
                elif pid <= 95:
                    cat_url = "https://mennicakapitalowa.pl/pol_m_Zloto-inwestycyjne_ZLOTE-SZTABKI-101.html"
                else:
                    continue

            # Pobierz kategorię (cache)
            if cat_url not in scraped_categories:
                logger.info(f"KAPITAŁOWA: ładuję kategorię {cat_url}")
                scraped_categories[cat_url] = self._get_products_from_category(cat_url)

            products = scraped_categories[cat_url]
            match = self._match_product(products, pid)

            if match and match.get("available", False):
                results.append({
                    "product_id": pid,
                    "price_pln": match["price"],
                    "qty_label": "1 szt.",
                    "delivery": "48h",
                    "available": True,
                    "url": match["url"],
                })

        logger.info(f"KAPITAŁOWA: znaleziono {len(results)} wyników")
        return results
