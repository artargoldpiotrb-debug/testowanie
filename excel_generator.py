"""
Generator pliku Excel z cennikiem porównawczym mennic złota.
"""

import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import (
    PatternFill, Font, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter
from openpyxl.styles.numbers import FORMAT_NUMBER_COMMA_SEP1

from products import PRODUCTS, MINTS

# ─── Kolory ───────────────────────────────────────────────────────────────────
COLOR_HEADER_MINT  = "1A3A5C"   # Ciemny granatowy — nagłówki mennic
COLOR_HEADER_INFO  = "2C6B2F"   # Ciemna zieleń — nagłówki informacyjne
COLOR_BEST_PRICE   = "FFF176"   # Żółty — najniższa cena w wierszu
COLOR_ROW_ODD      = "F7F9FC"   # Jasny błękit — co drugi wiersz
COLOR_ROW_EVEN     = "FFFFFF"   # Biały
COLOR_GROUP_HEADER = "D0E4F7"   # Jasny niebieski — nagłówki grup produktów
COLOR_SPOT_ROW     = "E8F5E9"   # Jasna zieleń — wiersz z kursem spot
COLOR_FONT_WHITE   = "FFFFFF"
COLOR_FONT_DARK    = "1A1A1A"
COLOR_BEST_BORDER  = "F9A825"   # Pomarańczowy obramowanie najlepszej ceny

# Grupy produktów
PRODUCT_GROUPS = [
    (range(1, 9),    "🇬🇧 BRITANNIA"),
    (range(9, 17),   "🇦🇺 KANGUR AUSTRALIJSKI"),
    (range(17, 25),  "🇿🇦 KRUGERRAND"),
    (range(25, 33),  "🇦🇹 WIEDEŃSCY FILHARMONICY"),
    (range(33, 41),  "🇨🇦 LIŚĆ KLONOWY"),
    (range(41, 49),  "🇺🇸 AMERYKAŃSKI ORZEŁ"),
    (range(49, 51),  "🇺🇸 AMERYKAŃSKI BIZON"),
    (range(51, 56),  "🇦🇺 LUNAR III — ROK KONIA 2026"),
    (range(56, 57),  "ARMILLARY A'COINS"),
    (range(57, 61),  "🇦🇹 DUKATY AUSTRIACKIE"),
    (range(61, 67),  "MONETY HISTORYCZNE"),
    (range(67, 81),  "📦 SZTABKI VALCAMBI"),
    (range(81, 96),  "📦 SZTABKI C.HAFNER"),
    (range(96, 108), "♻️ RYNEK WTÓRNY"),
]


def _fill(color: str) -> PatternFill:
    return PatternFill("solid", fgColor=color)


def _font(bold=False, color=COLOR_FONT_DARK, size=9, name="Arial"):
    return Font(bold=bold, color=color, size=size, name=name)


def _border_thin():
    s = Side(style="thin", color="CCCCCC")
    return Border(left=s, right=s, top=s, bottom=s)


def _border_medium():
    s = Side(style="medium", color="888888")
    return Border(left=s, right=s, top=s, bottom=s)


def _border_best():
    s = Side(style="medium", color=COLOR_BEST_BORDER)
    return Border(left=s, right=s, top=s, bottom=s)


def generate_excel(
    results: dict,       # {mint_id: {product_id: {price, qty_label, url}}}
    spot: dict,          # {price_pln_oz, price_pln_g, source, timestamp}
    output_dir: str = "./output"
) -> str:
    """
    Generuje plik Excel z cennikiem.
    Zwraca ścieżkę do pliku.
    """
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = os.path.join(output_dir, f"cennik_zlota_{ts}.xlsx")

    wb = Workbook()
    ws = wb.active
    ws.title = "Cennik"

    # ── Wymrożenie nagłówków ──────────────────────────────────────────────────
    n_mints = len(MINTS)

    # ── Wiersz 1: Nagłówek główny ─────────────────────────────────────────────
    ws.merge_cells(f"A1:{get_column_letter(2 + n_mints * 2)}1")
    cell = ws["A1"]
    cell.value = (
        f"CENNIK ZŁOTA INWESTYCYJNEGO  |  "
        f"Kurs spot: {spot['price_pln_oz']:,.2f} PLN/oz  |  "
        f"Źródło: {spot['source']}  |  "
        f"Wygenerowano: {spot['timestamp']}"
    )
    cell.fill = _fill(COLOR_HEADER_MINT)
    cell.font = Font(bold=True, color=COLOR_FONT_WHITE, size=11, name="Arial")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 22

    # ── Wiersz 2: Nagłówki kolumn ─────────────────────────────────────────────
    ws["A2"] = "#"
    ws["B2"] = "PRODUKT"

    col = 3
    for mint in MINTS:
        ws.cell(row=2, column=col).value = mint["name"]
        ws.merge_cells(
            start_row=2, start_column=col,
            end_row=2,   end_column=col + 1
        )
        ws.cell(row=2, column=col).fill  = _fill(COLOR_HEADER_MINT)
        ws.cell(row=2, column=col).font  = Font(bold=True, color=COLOR_FONT_WHITE, size=9, name="Arial")
        ws.cell(row=2, column=col).alignment = Alignment(horizontal="center", vertical="center")
        col += 2

    ws.row_dimensions[2].height = 18

    # ── Wiersz 3: Podnagłówki (Cena / Marża%) ─────────────────────────────────
    ws["A3"] = ""
    ws["B3"] = ""
    col = 3
    for mint in MINTS:
        c1 = ws.cell(row=3, column=col)
        c2 = ws.cell(row=3, column=col + 1)
        c1.value = "Cena PLN"
        c2.value = "Marża %"
        for c in [c1, c2]:
            c.fill = _fill(COLOR_HEADER_INFO)
            c.font = Font(bold=True, color=COLOR_FONT_WHITE, size=8, name="Arial")
            c.alignment = Alignment(horizontal="center", vertical="center")
        col += 2

    ws.row_dimensions[3].height = 16

    # ── Styl kolumny A i B ────────────────────────────────────────────────────
    ws["A2"].fill = _fill(COLOR_HEADER_MINT)
    ws["A2"].font = Font(bold=True, color=COLOR_FONT_WHITE, size=9, name="Arial")
    ws["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws["B2"].fill = _fill(COLOR_HEADER_MINT)
    ws["B2"].font = Font(bold=True, color=COLOR_FONT_WHITE, size=9, name="Arial")
    ws["A3"].fill = _fill(COLOR_HEADER_MINT)
    ws["B3"].fill = _fill(COLOR_HEADER_MINT)

    # ── Dane produktów ────────────────────────────────────────────────────────
    current_row = 4
    product_lookup = {p["id"]: p for p in PRODUCTS}

    # Grupowanie
    group_ranges = {}
    for rng, label in PRODUCT_GROUPS:
        for pid in rng:
            group_ranges[pid] = label

    last_group = None

    for idx, product in enumerate(PRODUCTS, 1):
        pid = product["id"]
        group = group_ranges.get(pid, "INNE")

        # ── Wiersz nagłówka grupy ─────────────────────────────────────────────
        if group != last_group:
            ws.merge_cells(
                start_row=current_row,
                start_column=1,
                end_row=current_row,
                end_column=2 + n_mints * 2
            )
            gc = ws.cell(row=current_row, column=1)
            gc.value = group
            gc.fill = _fill(COLOR_GROUP_HEADER)
            gc.font = Font(bold=True, color=COLOR_FONT_DARK, size=9, name="Arial")
            gc.alignment = Alignment(horizontal="left", vertical="center", indent=1)
            ws.row_dimensions[current_row].height = 14
            current_row += 1
            last_group = group

        # ── Wiersz danych ─────────────────────────────────────────────────────
        row_fill = _fill(COLOR_ROW_ODD if idx % 2 else COLOR_ROW_EVEN)

        # Oblicz wartość spot dla tego produktu
        if "weight_oz" in product:
            spot_value = product["weight_oz"] * spot["price_pln_oz"]
        elif "weight_g" in product:
            spot_value = product["weight_g"] * spot["price_pln_g"]
        else:
            spot_value = None

        # # kolumna
        c_id = ws.cell(row=current_row, column=1)
        c_id.value = pid
        c_id.fill = row_fill
        c_id.font = _font(size=8)
        c_id.alignment = Alignment(horizontal="center", vertical="center")

        # Nazwa produktu
        c_name = ws.cell(row=current_row, column=2)
        c_name.value = product["name"]
        c_name.fill = row_fill
        c_name.font = _font(size=8)
        c_name.alignment = Alignment(horizontal="left", vertical="center", indent=1)

        # Zbierz ceny dla wszystkich mennic
        prices_in_row = []
        col = 3
        mint_data_cols = {}

        for mint in MINTS:
            mid = mint["id"]
            data = results.get(mid, {}).get(pid)

            if data and data.get("available"):
                price = data["price_pln"]
                prices_in_row.append((price, col))
                margin = None
                if spot_value and spot_value > 0:
                    from spot import margin_pct
                    margin = margin_pct(price, spot_value)
            else:
                price = None
                margin = None

            mint_data_cols[col] = (price, margin)
            col += 2

        # Najniższa cena w wierszu
        best_price = min(prices_in_row, key=lambda x: x[0])[0] if prices_in_row else None

        # Zapisz komórki mennic
        col = 3
        for mint in MINTS:
            price, margin = mint_data_cols[col]

            c_price  = ws.cell(row=current_row, column=col)
            c_margin = ws.cell(row=current_row, column=col + 1)

            is_best = (best_price is not None and price == best_price)

            if price is not None:
                c_price.value = price
                c_price.number_format = '#,##0.00'

                if margin is not None:
                    c_margin.value = margin / 100   # jako ułamek → format procentowy
                    c_margin.number_format = '+0.00%;-0.00%;0.00%'

                if is_best:
                    for c in [c_price, c_margin]:
                        c.fill = _fill(COLOR_BEST_PRICE)
                        c.font = Font(bold=True, color=COLOR_FONT_DARK, size=8, name="Arial")
                        c.border = _border_best()
                else:
                    for c in [c_price, c_margin]:
                        c.fill = row_fill
                        c.font = _font(size=8)
                        c.border = _border_thin()
            else:
                # Puste
                for c in [c_price, c_margin]:
                    c.value = ""
                    c.fill = row_fill
                    c.border = _border_thin()

            for c in [c_price, c_margin]:
                c.alignment = Alignment(horizontal="right", vertical="center")

            col += 2

        # Obramowanie nazwy i ID
        for c in [c_id, c_name]:
            c.border = _border_thin()

        ws.row_dimensions[current_row].height = 14
        current_row += 1

    # ── Wymiary kolumn ────────────────────────────────────────────────────────
    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 38

    col = 3
    for mint in MINTS:
        ws.column_dimensions[get_column_letter(col)].width = 13
        ws.column_dimensions[get_column_letter(col + 1)].width = 9
        col += 2

    # ── Zablokuj wiersze nagłówkowe ───────────────────────────────────────────
    ws.freeze_panes = "C4"

    # ── Autofiltr ─────────────────────────────────────────────────────────────
    ws.auto_filter.ref = f"A3:{get_column_letter(2 + n_mints * 2)}{current_row - 1}"

    # ── Legenda ───────────────────────────────────────────────────────────────
    legend_row = current_row + 1
    ws.merge_cells(f"A{legend_row}:D{legend_row}")
    lc = ws.cell(row=legend_row, column=1)
    lc.value = "🟡 Najniższa cena w wierszu (dostępne ≤48h, ilość 1-9 szt.)    |    Puste = brak produktu lub dostawa >48h"
    lc.font = Font(italic=True, color="555555", size=8, name="Arial")
    lc.alignment = Alignment(horizontal="left", vertical="center")

    wb.save(filename)
    return filename


if __name__ == "__main__":
    # Test z przykładowymi danymi
    from spot import get_spot_pln_per_oz
    spot = get_spot_pln_per_oz()

    fake_results = {
        "TAVEX":     {1: {"price_pln": 16800, "qty_label": "1-9 szt.", "available": True, "url": "https://tavex.pl"}},
        "KAPITALOWA":{1: {"price_pln": 16750, "qty_label": "1 szt.",   "available": True, "url": "https://mennicakapitalowa.pl"}},
    }

    path = generate_excel(fake_results, spot)
    print(f"Zapisano: {path}")
