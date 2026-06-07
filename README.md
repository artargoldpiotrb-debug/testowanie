# 📊 Cennik Złota Inwestycyjnego

Automatyczny system scrapowania cen złota z 7 mennic i generowania porównawczego
arkusza Excel — codziennie o 9:00.

---

## Struktura projektu

```
gold_pricer/
├── main.py               ← główny skrypt
├── spot.py               ← pobieranie kursu spot złota (live)
├── products.py           ← lista 107 produktów + 7 mennic
├── excel_generator.py    ← generowanie pliku .xlsx
├── scrapers/
│   ├── base.py           ← klasa bazowa + helpery parsowania
│   ├── tavex.py          ← scraper TAVEX
│   ├── kapitalowa.py     ← scraper Mennicy Kapitałowej
│   └── generic.py        ← scraper dla: Skarbowa, ASCOIN,
│                            Mazovia, Apart, ARTAR
├── install.sh            ← jednorazowa instalacja
├── run.sh                ← ręczne uruchomienie
├── requirements.txt
├── output/               ← wygenerowane pliki Excel + JSON
└── logs/                 ← logi z każdego uruchomienia
```

---

## Instalacja (jednorazowo)

```bash
cd /ścieżka/do/gold_pricer
bash install.sh
```

Skrypt automatycznie:
- tworzy wirtualne środowisko Python (`.venv`)
- instaluje zależności (`playwright`, `openpyxl`, `requests`)
- pobiera przeglądarkę Chromium do Playwright
- konfiguruje **scheduler macOS (launchd)** na godzinę **08:50**
- testuje połączenie z kursem spot

---

## Ręczne uruchomienie

```bash
# Wszystkie 7 mennic
bash run.sh

# Tylko jedna mennica (test)
bash run.sh --mint TAVEX
bash run.sh --mint KAPITALOWA
bash run.sh --mint SKARBOWA
bash run.sh --mint ASCOIN
bash run.sh --mint MAZOVIA
bash run.sh --mint APART
bash run.sh --mint ARTAR

# Tryb testowy (szybki, tylko TAVEX, bez Excela)
bash run.sh --test

# Bez generowania Excela (tylko JSON)
bash run.sh --no-excel
```

---

## Wyniki

- **Excel:** `output/cennik_zlota_YYYY-MM-DD_HH-MM.xlsx`
- **JSON (raw):** `output/raw_YYYY-MM-DD_HH-MM.json`
- **Logi:** `logs/cennik_YYYY-MM-DD_HH-MM.log`

---

## Struktura pliku Excel

| Kolumna | Zawartość |
|---|---|
| A | Numer produktu |
| B | Nazwa produktu |
| C, D | ARTAR — Cena PLN / Marża % |
| E, F | TAVEX — Cena PLN / Marża % |
| G, H | KAPITAŁOWA — Cena PLN / Marża % |
| I, J | APART — Cena PLN / Marża % |
| K, L | MAZOVIA — Cena PLN / Marża % |
| M, N | MENNICA SKARBOWA — Cena PLN / Marża % |
| O, P | ASCOIN — Cena PLN / Marża % |

**🟡 Żółte tło** = najniższa cena w wierszu spełniająca kryteria:
- dostępność ≤ 48h
- ilość 1–9 sztuk (nie wchodzimy w ceny hurtowe 10+)

**Puste pole** = brak produktu lub dostawa > 48h

---

## Kurs spot

Źródła w kolejności (pierwsze dostępne):
1. **metals.live** — darmowe API, live
2. **gold-api.com** — darmowy tier (100 req/dzień)
3. **NBP + Swissquote** — fallback dzienny

Kurs EUR/PLN i USD/PLN: Frankfurter (ECB), bezpłatny.

---

## Scheduler — zarządzanie

```bash
# Sprawdź status schedulera
launchctl list | grep cennikzlota

# Wyłącz automatyczne uruchamianie
launchctl unload ~/Library/LaunchAgents/pl.cennikzlota.daily.plist

# Włącz ponownie
launchctl load ~/Library/LaunchAgents/pl.cennikzlota.daily.plist

# Uruchom ręcznie przez launchd (jak o 08:50)
launchctl start pl.cennikzlota.daily
```

---

## Rozwiązywanie problemów

### "Pusta tabela dla mennicy X"
Strona mennicy mogła zmienić strukturę HTML. Sprawdź log:
```bash
cat logs/cennik_*.log | grep "MINT_ID"
```
Następnie zaktualizuj selektory CSS w `scrapers/generic.py` lub
`scrapers/tavex.py` odpowiednio do aktualnej struktury strony.

### "Nie udało się pobrać kursu spot"
Sprawdź połączenie z internetem i dostępność:
```bash
curl https://metals.live/api/spot
curl "https://api.frankfurter.app/latest?from=USD&to=PLN"
```

### Strona blokuje scraper
Niektóre strony wykrywają automatyczne pobieranie. W `scrapers/base.py`
możesz zmienić `user_agent` lub dodać losowe opóźnienia między zapytaniami.

---

## Uwagi techniczne

- **Playwright + Chromium headless** — renderuje strony JS, identycznie jak
  prawdziwy użytkownik. Żadne ceny nie są szacowane ani wyliczane matematycznie.
- Jeśli mennica nie pokazuje na stronie informacji o dostępności 48h —
  pozycja jest pomijana (bezpieczniejsze podejście: tylko potwierdzone dane).
- Skrypt nie loguje się na żadne konta, nie wymaga cookies sesji.
- Czas działania: ok. 5–15 minut zależnie od szybkości odpowiedzi stron.

---

## Wymagania systemowe

- macOS 11+ (Big Sur lub nowszy)
- Python 3.10+
- ok. 400 MB wolnego miejsca (Chromium)
- stałe połączenie z internetem podczas działania skryptu
