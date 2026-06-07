"""
Pobieranie kursu spot złota w PLN — bez opłat, live.
Kolejność źródeł: metals.live → gold-api.com → fallback NBP (dzienny).
"""

import requests
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# ─── Stałe ────────────────────────────────────────────────────────────────────

XAU_TROY_OZ_G = 31.1035          # gramów w uncji trojańskiej
GOLD_PURITY   = 0.9999           # złoto 999,9


def _get_eur_pln() -> float:
    """Kurs EUR/PLN z Frankfurter (ECB), bezpłatny."""
    try:
        r = requests.get(
            "https://api.frankfurter.app/latest",
            params={"from": "EUR", "to": "PLN"},
            timeout=10
        )
        r.raise_for_status()
        rate = r.json()["rates"]["PLN"]
        logger.info(f"EUR/PLN = {rate} (Frankfurter)")
        return float(rate)
    except Exception as e:
        logger.warning(f"Frankfurter EUR/PLN failed: {e}")
        return None


def _get_usd_pln() -> float:
    """Kurs USD/PLN z Frankfurter."""
    try:
        r = requests.get(
            "https://api.frankfurter.app/latest",
            params={"from": "USD", "to": "PLN"},
            timeout=10
        )
        r.raise_for_status()
        rate = r.json()["rates"]["PLN"]
        logger.info(f"USD/PLN = {rate} (Frankfurter)")
        return float(rate)
    except Exception as e:
        logger.warning(f"Frankfurter USD/PLN failed: {e}")
        return None


def _spot_via_metals_live() -> float | None:
    """
    metals.live — darmowe API, XAU w USD/oz.
    Endpoint: https://metals.live/api/spot
    """
    try:
        r = requests.get("https://metals.live/api/spot", timeout=10)
        r.raise_for_status()
        data = r.json()
        # Szukamy złota
        for item in data:
            if item.get("gold") is not None:
                xau_usd = float(item["gold"])
                usd_pln = _get_usd_pln()
                if usd_pln:
                    spot_pln_oz = xau_usd * usd_pln
                    spot_pln_g  = spot_pln_oz / XAU_TROY_OZ_G
                    logger.info(f"Spot XAU: {xau_usd} USD/oz → {spot_pln_oz:.2f} PLN/oz | {spot_pln_g:.2f} PLN/g (metals.live)")
                    return spot_pln_oz
        return None
    except Exception as e:
        logger.warning(f"metals.live failed: {e}")
        return None


def _spot_via_gold_api() -> float | None:
    """
    gold-api.com — bezpłatny tier (100 req/dzień), XAU w USD/oz.
    """
    try:
        r = requests.get(
            "https://www.goldapi.io/api/XAU/USD",
            headers={"x-access-token": "goldapi-free"},
            timeout=10
        )
        r.raise_for_status()
        data = r.json()
        xau_usd = float(data["price"])
        usd_pln = _get_usd_pln()
        if usd_pln:
            spot_pln_oz = xau_usd * usd_pln
            logger.info(f"Spot XAU: {xau_usd} USD/oz → {spot_pln_oz:.2f} PLN/oz (gold-api.com)")
            return spot_pln_oz
        return None
    except Exception as e:
        logger.warning(f"gold-api.com failed: {e}")
        return None


def _spot_via_nbp() -> float | None:
    """
    NBP — fallback dzienny (kurs z rana), tylko gdy wszystko inne zawiedzie.
    Zwraca XAU w PLN/oz przeliczone przez kurs NBP.
    """
    try:
        # XAU/USD z coinbase-like public feed
        r = requests.get(
            "https://api.nbp.pl/api/exchangerates/rates/a/usd/?format=json",
            timeout=10
        )
        r.raise_for_status()
        usd_pln = float(r.json()["rates"][0]["mid"])

        # XAU w USD z publicznego Yahoo Finance-like scrape (metalsapi)
        r2 = requests.get("https://forex-data-feed.swissquote.com/public-quotes/bboquotes/instrument/XAU/USD", timeout=10)
        r2.raise_for_status()
        data2 = r2.json()
        xau_usd = float(data2[0]["spreadProfilePrices"][0]["ask"])
        spot_pln_oz = xau_usd * usd_pln
        logger.info(f"Spot XAU: {xau_usd} USD/oz → {spot_pln_oz:.2f} PLN/oz (NBP fallback)")
        return spot_pln_oz
    except Exception as e:
        logger.warning(f"NBP fallback failed: {e}")
        return None


def get_spot_pln_per_oz() -> dict:
    """
    Główna funkcja — zwraca słownik:
    {
        "price_pln_oz": float,     # PLN za uncję
        "price_pln_g":  float,     # PLN za gram
        "source":       str,
        "timestamp":    str,
    }
    Rzuca RuntimeError jeśli żadne źródło nie zadziała.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    for fn, source_name in [
        (_spot_via_metals_live, "metals.live"),
        (_spot_via_gold_api,    "gold-api.com"),
        (_spot_via_nbp,         "NBP (fallback)"),
    ]:
        price = fn()
        if price and price > 0:
            return {
                "price_pln_oz": round(price, 2),
                "price_pln_g":  round(price / XAU_TROY_OZ_G, 4),
                "source":       source_name,
                "timestamp":    timestamp,
            }

    raise RuntimeError("Nie udało się pobrać kursu spot złota z żadnego źródła!")


def oz_to_pln(weight_oz: float, spot: dict) -> float:
    """Przelicza wagę w uncjach na PLN wg spot."""
    return round(weight_oz * spot["price_pln_oz"], 2)


def g_to_pln(weight_g: float, spot: dict) -> float:
    """Przelicza wagę w gramach na PLN wg spot."""
    return round(weight_g * spot["price_pln_g"], 2)


def margin_pct(price: float, spot_value: float) -> float:
    """
    Marża procentowa powyżej ceny spot.
    margin = (price - spot_value) / spot_value * 100
    """
    if spot_value <= 0:
        return 0.0
    return round((price - spot_value) / spot_value * 100, 2)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    spot = get_spot_pln_per_oz()
    print(f"\n{'='*50}")
    print(f"  KURS SPOT ZŁOTA — {spot['timestamp']}")
    print(f"{'='*50}")
    print(f"  Źródło  : {spot['source']}")
    print(f"  PLN/oz  : {spot['price_pln_oz']:,.2f} PLN")
    print(f"  PLN/g   : {spot['price_pln_g']:,.4f} PLN")
    print(f"{'='*50}\n")
