#!/usr/bin/env python3
"""
CENNIK ZŁOTA — główny skrypt uruchomieniowy
Uruchamia scraping wszystkich mennic, pobiera kurs spot i generuje Excel.

Użycie:
    python main.py                    # normalny tryb
    python main.py --test             # tryb testowy (1 mennica, bez Excela)
    python main.py --mint TAVEX       # tylko jedna mennica
    python main.py --output /sciezka  # niestandardowy katalog wyjściowy
"""

import sys
import os
import logging
import argparse
import json
from datetime import datetime
from pathlib import Path

# Dodaj katalog projektu do ścieżki
sys.path.insert(0, str(Path(__file__).parent))

from spot import get_spot_pln_per_oz
from excel_generator import generate_excel
from scrapers.tavex    import TavexScraper
from scrapers.kapitalowa import KapitalowaScaper
from scrapers.generic  import (
    MennicaSkarbowaScaper,
    AscoinsScaper,
    MazoviaScaper,
    ApartScaper,
    ArtarScaper,
)

# ─── Konfiguracja logowania ───────────────────────────────────────────────────
LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

log_file = LOG_DIR / f"cennik_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ]
)
logger = logging.getLogger("main")

# ─── Mapowanie scraperów ──────────────────────────────────────────────────────
SCRAPERS = {
    "TAVEX":     TavexScraper,
    "KAPITALOWA": KapitalowaScaper,
    "SKARBOWA":  MennicaSkarbowaScaper,
    "ASCOIN":    AscoinsScaper,
    "MAZOVIA":   MazoviaScaper,
    "APART":     ApartScaper,
    "ARTAR":     ArtarScaper,
}


def run_scraper(mint_id: str, scraper_class) -> dict:
    """
    Uruchamia scraper dla jednej mennicy.
    Zwraca {product_id: {price_pln, qty_label, available, url}}
    """
    logger.info(f"▶  Scraping: {mint_id}")
    result = {}

    try:
        with scraper_class() as scraper:
            items = scraper.scrape()

        for item in items:
            pid = item.get("product_id")
            if not pid:
                continue
            # Zachowaj tylko dostępne (≤48h) i lepszą cenę jeśli duplikat
            if pid not in result or item.get("price_pln", 9e9) < result[pid]["price_pln"]:
                result[pid] = {
                    "price_pln": item["price_pln"],
                    "qty_label": item.get("qty_label", "1 szt."),
                    "delivery":  item.get("delivery", "48h"),
                    "available": item.get("available", True),
                    "url":       item.get("url", ""),
                }

        logger.info(f"✓  {mint_id}: {len(result)} produktów z ceną")
    except Exception as e:
        logger.error(f"✗  {mint_id}: błąd scrapowania — {e}", exc_info=True)

    return result


def save_raw_json(results: dict, spot: dict, output_dir: str):
    """Zapisuje surowe dane do JSON (przydatne do debugowania)."""
    data = {
        "generated_at": spot["timestamp"],
        "spot": spot,
        "results": {
            mint_id: {
                str(pid): entry
                for pid, entry in mint_data.items()
            }
            for mint_id, mint_data in results.items()
        }
    }
    json_path = os.path.join(output_dir, f"raw_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info(f"Zapisano JSON: {json_path}")
    return json_path


def main():
    parser = argparse.ArgumentParser(description="Cennik złota inwestycyjnego")
    parser.add_argument("--test",   action="store_true", help="Tryb testowy")
    parser.add_argument("--mint",   type=str,            help="Tylko wybrana mennica")
    parser.add_argument("--output", type=str, default="./output", help="Katalog wyjściowy")
    parser.add_argument("--no-excel", action="store_true", help="Nie generuj Excela")
    args = parser.parse_args()

    output_dir = args.output
    os.makedirs(output_dir, exist_ok=True)

    logger.info("=" * 60)
    logger.info("  CENNIK ZŁOTA — START")
    logger.info(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)

    # ── Pobierz kurs spot ──────────────────────────────────────────────────
    logger.info("Pobieranie kursu spot złota...")
    try:
        spot = get_spot_pln_per_oz()
        logger.info(f"Spot: {spot['price_pln_oz']:,.2f} PLN/oz ({spot['source']})")
    except Exception as e:
        logger.error(f"Nie udało się pobrać kursu spot: {e}")
        sys.exit(1)

    # ── Wybór scraperów ────────────────────────────────────────────────────
    scrapers_to_run = {}
    if args.mint:
        mid = args.mint.upper()
        if mid not in SCRAPERS:
            logger.error(f"Nieznana mennica: {mid}. Dostępne: {list(SCRAPERS.keys())}")
            sys.exit(1)
        scrapers_to_run[mid] = SCRAPERS[mid]
    elif args.test:
        # Test tylko Tavex
        scrapers_to_run["TAVEX"] = TavexScraper
    else:
        scrapers_to_run = SCRAPERS

    # ── Uruchom scrapery ───────────────────────────────────────────────────
    all_results = {}
    failed = []

    for mint_id, scraper_class in scrapers_to_run.items():
        result = run_scraper(mint_id, scraper_class)
        all_results[mint_id] = result
        if not result:
            failed.append(mint_id)

    # ── Statystyki ─────────────────────────────────────────────────────────
    total_prices = sum(len(v) for v in all_results.values())
    logger.info(f"\nŁącznie cen: {total_prices}")
    for mid, data in all_results.items():
        status = "✓" if data else "✗"
        logger.info(f"  {status} {mid}: {len(data)} produktów")

    if failed:
        logger.warning(f"Mennicy bez danych: {failed}")

    # ── Zapisz surowe dane ─────────────────────────────────────────────────
    json_path = save_raw_json(all_results, spot, output_dir)

    # ── Generuj Excel ──────────────────────────────────────────────────────
    if not args.no_excel:
        logger.info("Generowanie pliku Excel...")
        try:
            excel_path = generate_excel(all_results, spot, output_dir)
            logger.info(f"✓ Excel zapisany: {excel_path}")
            print(f"\n{'='*50}")
            print(f"  ✅ CENNIK GOTOWY")
            print(f"  📊 {excel_path}")
            print(f"  ⏱️  {spot['timestamp']}")
            print(f"  💰 Spot: {spot['price_pln_oz']:,.2f} PLN/oz")
            print(f"{'='*50}\n")
        except Exception as e:
            logger.error(f"Błąd generowania Excela: {e}", exc_info=True)
    else:
        logger.info(f"Excel pominięty (--no-excel). Dane w: {json_path}")

    logger.info("Zakończono.")


if __name__ == "__main__":
    main()
