"""
Scraper dla TAVEX (tavex.pl).

Struktura strony Tavex:
- Kategorie złota: /zloto/zlote-monety-bulionowe/ i /zloto/zlote-sztabki/
- Każdy produkt ma:
  - Cena 1 szt.: "Sprzedaż 1+ XX PLN"
  - Cena 5-9 szt.: "Sprzedaż 5+ XX PLN" lub "Sprzedaż 9+ XX PLN"
  - Dostępność: w opisie lub odznakach
- Tavex pokazuje ceny w siatce JSON w atrybutach data- lub w tagu <script>
"""

import re
import json
import logging
from scrapers.base import BaseScraper, parse_price, delivery_within_48h, qty_in_range

logger = logging.getLogger(__name__)

# Mapowanie product_id → URL produktu na Tavex
# (wypełniane dynamicznie przez scrape_catalog)

TAVEX_URLS = {
    # Britannia
    "britannia_1oz": "https://tavex.pl/zloto/zlota-moneta-britannia-1-oz/",
    "britannia_12oz": "https://tavex.pl/zloto/zlota-moneta-britannia-12-oz/",
    "britannia_14oz": "https://tavex.pl/zloto/zlota-moneta-britannia-14-oz/",
    "britannia_110oz": "https://tavex.pl/zloto/zlota-moneta-britannia-110-oz/",
    # Kangur
    "kangur_1oz": "https://tavex.pl/zloto/australijski-zloty-kangur-1-oz/",
    "kangur_12oz": "https://tavex.pl/zloto/australijski-zloty-kangur-12-oz/",
    "kangur_14oz": "https://tavex.pl/zloto/australijski-zloty-kangur-14-oz/",
    "kangur_110oz": "https://tavex.pl/zloto/australijski-zloty-kangur-110-oz/",
    # Krugerrand
    "krugerrand_1oz": "https://tavex.pl/zloto/zlota-moneta-krugerrand-1-oz/",
    "krugerrand_12oz": "https://tavex.pl/zloto/zlota-moneta-krugerrand-12-oz/",
    "krugerrand_14oz": "https://tavex.pl/zloto/zlota-moneta-krugerrand-14-oz/",
    "krugerrand_110oz": "https://tavex.pl/zloto/zlota-moneta-krugerrand-110-oz/",
    # Filharmonicy
    "filharmonik_1oz": "https://tavex.pl/zloto/wiedenscy-filharmonicy-1-oz/",
    "filharmonik_12oz": "https://tavex.pl/zloto/wiedenscy-filharmonicy-12-oz/",
    "filharmonik_14oz": "https://tavex.pl/zloto/wiedenscy-filharmonicy-14-oz/",
    "filharmonik_110oz": "https://tavex.pl/zloto/wiedenscy-filharmonicy-110-oz/",
    # Liść Klonowy
    "maple_1oz": "https://tavex.pl/zloto/kanadyjski-lisc-klonowy-1-oz/",
    "maple_12oz": "https://tavex.pl/zloto/kanadyjski-lisc-klonowy-12-oz/",
    "maple_14oz": "https://tavex.pl/zloto/kanadyjski-lisc-klonowy-14-oz/",
    "maple_110oz": "https://tavex.pl/zloto/kanadyjski-lisc-klonowy-110-oz/",
    # Dukaty
    "dukat_1": "https://tavex.pl/zloto/dukat-austriacki/",
    "dukat_4": "https://tavex.pl/zloto/4-dukaty-austriackie/",
}


class TavexScraper(BaseScraper):
    MINT_ID   = "TAVEX"
    MINT_NAME = "TAVEX"
    BASE_URL  = "https://tavex.pl"

    # Mapowanie product_id → klucz w TAVEX_URLS
    PRODUCT_MAP = {
        # Britannia nowe (2025/2026) i starsze (mix)
        1:  ("britannia_1oz",  "new"),
        2:  ("britannia_1oz",  "old"),
        3:  ("britannia_12oz", "new"),
        4:  ("britannia_12oz", "old"),
        5:  ("britannia_14oz", "new"),
        6:  ("britannia_14oz", "old"),
        7:  ("britannia_110oz","new"),
        8:  ("britannia_110oz","old"),
        # Kangur
        9:  ("kangur_1oz",  "new"),
        10: ("kangur_1oz",  "old"),
        11: ("kangur_12oz", "new"),
        12: ("kangur_12oz", "old"),
        13: ("kangur_14oz", "new"),
        14: ("kangur_14oz", "old"),
        15: ("kangur_110oz","new"),
        16: ("kangur_110oz","old"),
        # Krugerrand
        17: ("krugerrand_1oz",  "new"),
        18: ("krugerrand_1oz",  "old"),
        19: ("krugerrand_12oz", "new"),
        20: ("krugerrand_12oz", "old"),
        21: ("krugerrand_14oz", "new"),
        22: ("krugerrand_14oz", "old"),
        23: ("krugerrand_110oz","new"),
        24: ("krugerrand_110oz","old"),
        # Filharmonicy
        25: ("filharmonik_1oz",  "new"),
        26: ("filharmonik_1oz",  "old"),
        27: ("filharmonik_12oz", "new"),
        28: ("filharmonik_12oz", "old"),
        29: ("filharmonik_14oz", "new"),
        30: ("filharmonik_14oz", "old"),
        31: ("filharmonik_110oz","new"),
        32: ("filharmonik_110oz","old"),
        # Liść Klonowy
        33: ("maple_1oz",  "new"),
        34: ("maple_1oz",  "old"),
        35: ("maple_12oz", "new"),
        36: ("maple_12oz", "old"),
        37: ("maple_14oz", "new"),
        38: ("maple_14oz", "old"),
        39: ("maple_110oz","new"),
        40: ("maple_110oz","old"),
        # Dukaty
        57: ("dukat_1", "any"),
        59: ("dukat_4", "any"),
    }

    def _scrape_product_page(self, url: str, product_id: int, year_filter: str) -> list[dict]:
        """Scrapuje pojedynczą stronę produktu Tavex."""
        results = []
        try:
            self.navigate(url)
            self.close_cookie_banner()
            self._page.wait_for_timeout(2000)

            # Sprawdź dostępność
            page_text = self._page.inner_text("body")

            # Dostępność — Tavex ma wyraźne oznaczenia 24h/48h lub "od ręki"
            availability_text = ""
            for sel in [".availability", ".stock", "[class*='delivery']", "[class*='dostepno']"]:
                try:
                    el = self._page.locator(sel).first
                    if el.is_visible(timeout=500):
                        availability_text += el.inner_text() + " "
                except Exception:
                    pass
            if not availability_text:
                availability_text = page_text

            # Sprawdź filtry rocznikowe
            if year_filter == "new":
                # Szukamy wersji 2025 lub 2026
                has_year = bool(re.search(r"202[56]", page_text))
                if not has_year:
                    # Sprawdź czy strona oferuje aktualny rocznik
                    pass  # Tavex sprzedaje aktualne roczniki jako default

            # Pobierz tabelę cen (Tavex ma cennik przy różnych ilościach)
            # Struktura: "Sprzedaż 1+" "Sprzedaż 5+" "Sprzedaż 9+" itd.
            price_rows = self._page.locator("[class*='price'], [class*='qty'], table tr, .product-pricing").all()

            prices_found = {}

            # Spróbuj pobrać ceny z JSON w <script>
            scripts = self._page.locator("script[type='application/json'], script:not([src])").all()
            for script in scripts:
                try:
                    content = script.inner_html()
                    if "price" in content.lower() and len(content) > 50:
                        data = json.loads(content)
                        # Szukamy cen w strukturze
                        self._extract_prices_from_json(data, prices_found)
                except Exception:
                    pass

            # Fallback: scrape tekstu strony
            if not prices_found:
                # Szukaj wzorca: "Sprzedaż X+ NNNN,NN zł"
                sell_matches = re.findall(
                    r"Sprzeda[żz]\s+(\d+)\+\s+([\d\s\u00a0,]+)\s*z[łl]",
                    page_text,
                    re.IGNORECASE
                )
                for qty_str, price_str in sell_matches:
                    qty = int(qty_str)
                    if qty_in_range(f"{qty}+"):
                        price = parse_price(price_str)
                        if price:
                            prices_found[qty] = price

                # Alternatywny wzorzec
                if not prices_found:
                    sell_matches2 = re.findall(
                        r"(\d+)\s*\+\s*[\s\S]{0,10}([\d\s\u00a0]+[,\.]\d{2})\s*zł",
                        page_text,
                        re.IGNORECASE
                    )
                    for qty_str, price_str in sell_matches2:
                        qty = int(qty_str)
                        if qty_in_range(f"{qty}+"):
                            price = parse_price(price_str)
                            if price and price > 100:
                                prices_found[qty] = price

            if not prices_found:
                # Spróbuj złapać główną cenę
                for sel in [".price", "[class*='price']", "span[itemprop='price']", ".product-price"]:
                    try:
                        el = self._page.locator(sel).first
                        if el.is_visible(timeout=500):
                            price = parse_price(el.inner_text())
                            if price and price > 100:
                                prices_found[1] = price
                                break
                    except Exception:
                        pass

            # Zapisz wyniki dla każdego progu ilościowego ≤ 9 szt.
            if prices_found:
                # Sprawdź dostępność
                avail = delivery_within_48h(availability_text)

                # Wybierz najlepszą cenę w przedziale 1-9
                valid_prices = {k: v for k, v in prices_found.items() if k <= 9}
                if valid_prices:
                    best_qty = max(valid_prices.keys())  # najwyższy próg = najniższa cena
                    best_price = valid_prices[best_qty]

                    results.append({
                        "product_id": product_id,
                        "price_pln": best_price,
                        "qty_label": f"1-{best_qty} szt." if best_qty > 1 else "1 szt.",
                        "delivery": "48h" if avail else "N/D",
                        "available": avail,
                        "url": url,
                    })

        except Exception as e:
            logger.error(f"TavexScraper._scrape_product_page({url}): {e}")

        return results

    def _extract_prices_from_json(self, data, result: dict):
        """Rekurencyjnie szuka cen w JSON."""
        if isinstance(data, dict):
            for k, v in data.items():
                if "price" in str(k).lower() and isinstance(v, (int, float)) and v > 100:
                    result[1] = float(v)
                elif isinstance(v, (dict, list)):
                    self._extract_prices_from_json(v, result)
        elif isinstance(data, list):
            for item in data:
                self._extract_prices_from_json(item, result)

    def scrape(self) -> list[dict]:
        results = []
        visited_urls = {}

        for product_id, (url_key, year_filter) in self.PRODUCT_MAP.items():
            url = TAVEX_URLS.get(url_key)
            if not url:
                continue

            logger.info(f"TAVEX scraping product {product_id}: {url}")

            # Unikaj wielokrotnego ładowania tej samej strony
            if url not in visited_urls:
                page_results = self._scrape_product_page(url, product_id, year_filter)
                visited_urls[url] = page_results
            else:
                # Skopiuj z cache i zmień product_id
                page_results = []
                for r in visited_urls[url]:
                    r2 = r.copy()
                    r2["product_id"] = product_id
                    page_results.append(r2)

            results.extend(page_results)

        logger.info(f"TAVEX: znaleziono {len(results)} wyników")
        return results
