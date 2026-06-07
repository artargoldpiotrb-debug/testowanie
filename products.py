"""
Lista 107 produktów z mapowaniem słów kluczowych do wyszukiwania na stronach mennic.
"""

PRODUCTS = [
    # ── Britannia ──────────────────────────────────────────────────────────
    {"id": 1,  "name": "Britannia 1oz 2025/2026",          "keywords": ["britannia", "1oz", "1 oz", "1 uncja"], "year_filter": "new",  "weight_oz": 1.0},
    {"id": 2,  "name": "Britannia 1oz Mix/starsze",        "keywords": ["britannia", "1oz", "1 oz", "1 uncja"], "year_filter": "old",  "weight_oz": 1.0},
    {"id": 3,  "name": "Britannia 1/2oz 2025/2026",        "keywords": ["britannia", "1/2", "0.5", "½"],        "year_filter": "new",  "weight_oz": 0.5},
    {"id": 4,  "name": "Britannia 1/2oz Mix/starsze",      "keywords": ["britannia", "1/2", "0.5", "½"],        "year_filter": "old",  "weight_oz": 0.5},
    {"id": 5,  "name": "Britannia 1/4oz 2025/2026",        "keywords": ["britannia", "1/4", "0.25", "¼"],       "year_filter": "new",  "weight_oz": 0.25},
    {"id": 6,  "name": "Britannia 1/4oz Mix/starsze",      "keywords": ["britannia", "1/4", "0.25", "¼"],       "year_filter": "old",  "weight_oz": 0.25},
    {"id": 7,  "name": "Britannia 1/10oz 2025/2026",       "keywords": ["britannia", "1/10", "0.1"],            "year_filter": "new",  "weight_oz": 0.1},
    {"id": 8,  "name": "Britannia 1/10oz Mix/starsze",     "keywords": ["britannia", "1/10", "0.1"],            "year_filter": "old",  "weight_oz": 0.1},

    # ── Kangur Australijski ────────────────────────────────────────────────
    {"id": 9,  "name": "Kangur Australijski 1oz 2025/2026",       "keywords": ["kangur", "kangaroo", "australian"],  "year_filter": "new",  "weight_oz": 1.0},
    {"id": 10, "name": "Kangur Australijski 1oz Mix/starsze",     "keywords": ["kangur", "kangaroo", "australian"],  "year_filter": "old",  "weight_oz": 1.0},
    {"id": 11, "name": "Kangur Australijski 1/2oz 2025/2026",     "keywords": ["kangur", "kangaroo"],                "year_filter": "new",  "weight_oz": 0.5},
    {"id": 12, "name": "Kangur Australijski 1/2oz Mix/starsze",   "keywords": ["kangur", "kangaroo"],                "year_filter": "old",  "weight_oz": 0.5},
    {"id": 13, "name": "Kangur Australijski 1/4oz 2025/2026",     "keywords": ["kangur", "kangaroo"],                "year_filter": "new",  "weight_oz": 0.25},
    {"id": 14, "name": "Kangur Australijski 1/4oz Mix/starsze",   "keywords": ["kangur", "kangaroo"],                "year_filter": "old",  "weight_oz": 0.25},
    {"id": 15, "name": "Kangur Australijski 1/10oz 2025/2026",    "keywords": ["kangur", "kangaroo"],                "year_filter": "new",  "weight_oz": 0.1},
    {"id": 16, "name": "Kangur Australijski 1/10oz Mix/starsze",  "keywords": ["kangur", "kangaroo"],                "year_filter": "old",  "weight_oz": 0.1},

    # ── Krugerrand ─────────────────────────────────────────────────────────
    {"id": 17, "name": "Krugerrand 1oz 2025/2026",        "keywords": ["krugerrand"],  "year_filter": "new",  "weight_oz": 1.0},
    {"id": 18, "name": "Krugerrand 1oz Mix/starsze",      "keywords": ["krugerrand"],  "year_filter": "old",  "weight_oz": 1.0},
    {"id": 19, "name": "Krugerrand 1/2oz 2025/2026",      "keywords": ["krugerrand"],  "year_filter": "new",  "weight_oz": 0.5},
    {"id": 20, "name": "Krugerrand 1/2oz Mix/starsze",    "keywords": ["krugerrand"],  "year_filter": "old",  "weight_oz": 0.5},
    {"id": 21, "name": "Krugerrand 1/4oz 2025/2026",      "keywords": ["krugerrand"],  "year_filter": "new",  "weight_oz": 0.25},
    {"id": 22, "name": "Krugerrand 1/4oz Mix/starsze",    "keywords": ["krugerrand"],  "year_filter": "old",  "weight_oz": 0.25},
    {"id": 23, "name": "Krugerrand 1/10oz 2025/2026",     "keywords": ["krugerrand"],  "year_filter": "new",  "weight_oz": 0.1},
    {"id": 24, "name": "Krugerrand 1/10oz Mix/starsze",   "keywords": ["krugerrand"],  "year_filter": "old",  "weight_oz": 0.1},

    # ── Wiedeńscy Filharmonicy ─────────────────────────────────────────────
    {"id": 25, "name": "Filharmonicy 1oz 2025/2026",       "keywords": ["filharmonik", "philharmonic", "wiedeński", "wien"],  "year_filter": "new",  "weight_oz": 1.0},
    {"id": 26, "name": "Filharmonicy 1oz Mix/starsze",     "keywords": ["filharmonik", "philharmonic", "wiedeński", "wien"],  "year_filter": "old",  "weight_oz": 1.0},
    {"id": 27, "name": "Filharmonicy 1/2oz 2025/2026",     "keywords": ["filharmonik", "philharmonic"],                       "year_filter": "new",  "weight_oz": 0.5},
    {"id": 28, "name": "Filharmonicy 1/2oz Mix/starsze",   "keywords": ["filharmonik", "philharmonic"],                       "year_filter": "old",  "weight_oz": 0.5},
    {"id": 29, "name": "Filharmonicy 1/4oz 2025/2026",     "keywords": ["filharmonik", "philharmonic"],                       "year_filter": "new",  "weight_oz": 0.25},
    {"id": 30, "name": "Filharmonicy 1/4oz Mix/starsze",   "keywords": ["filharmonik", "philharmonic"],                       "year_filter": "old",  "weight_oz": 0.25},
    {"id": 31, "name": "Filharmonicy 1/10oz 2025/2026",    "keywords": ["filharmonik", "philharmonic"],                       "year_filter": "new",  "weight_oz": 0.1},
    {"id": 32, "name": "Filharmonicy 1/10oz Mix/starsze",  "keywords": ["filharmonik", "philharmonic"],                       "year_filter": "old",  "weight_oz": 0.1},

    # ── Liść Klonowy ───────────────────────────────────────────────────────
    {"id": 33, "name": "Liść Klonowy 1oz 2025/2026",       "keywords": ["liść", "maple", "klonowy", "leaf"],  "year_filter": "new",  "weight_oz": 1.0},
    {"id": 34, "name": "Liść Klonowy 1oz Mix/starsze",     "keywords": ["liść", "maple", "klonowy", "leaf"],  "year_filter": "old",  "weight_oz": 1.0},
    {"id": 35, "name": "Liść Klonowy 1/2oz 2025/2026",     "keywords": ["liść", "maple", "klonowy"],          "year_filter": "new",  "weight_oz": 0.5},
    {"id": 36, "name": "Liść Klonowy 1/2oz Mix/starsze",   "keywords": ["liść", "maple", "klonowy"],          "year_filter": "old",  "weight_oz": 0.5},
    {"id": 37, "name": "Liść Klonowy 1/4oz 2025/2026",     "keywords": ["liść", "maple", "klonowy"],          "year_filter": "new",  "weight_oz": 0.25},
    {"id": 38, "name": "Liść Klonowy 1/4oz Mix/starsze",   "keywords": ["liść", "maple", "klonowy"],          "year_filter": "old",  "weight_oz": 0.25},
    {"id": 39, "name": "Liść Klonowy 1/10oz 2025/2026",    "keywords": ["liść", "maple", "klonowy"],          "year_filter": "new",  "weight_oz": 0.1},
    {"id": 40, "name": "Liść Klonowy 1/10oz Mix/starsze",  "keywords": ["liść", "maple", "klonowy"],          "year_filter": "old",  "weight_oz": 0.1},

    # ── Amerykański Orzeł ──────────────────────────────────────────────────
    {"id": 41, "name": "Amerykański Orzeł 1oz 2025/2026",      "keywords": ["orzeł", "eagle", "american", "gold eagle"],  "year_filter": "new",  "weight_oz": 1.0},
    {"id": 42, "name": "Amerykański Orzeł 1oz Mix/starsze",    "keywords": ["orzeł", "eagle", "american", "gold eagle"],  "year_filter": "old",  "weight_oz": 1.0},
    {"id": 43, "name": "Amerykański Orzeł 1/2oz 2025/2026",    "keywords": ["orzeł", "eagle", "american"],                "year_filter": "new",  "weight_oz": 0.5},
    {"id": 44, "name": "Amerykański Orzeł 1/2oz Mix/starsze",  "keywords": ["orzeł", "eagle", "american"],                "year_filter": "old",  "weight_oz": 0.5},
    {"id": 45, "name": "Amerykański Orzeł 1/4oz 2025/2026",    "keywords": ["orzeł", "eagle", "american"],                "year_filter": "new",  "weight_oz": 0.25},
    {"id": 46, "name": "Amerykański Orzeł 1/4oz Mix/starsze",  "keywords": ["orzeł", "eagle", "american"],                "year_filter": "old",  "weight_oz": 0.25},
    {"id": 47, "name": "Amerykański Orzeł 1/10oz 2025/2026",   "keywords": ["orzeł", "eagle", "american"],                "year_filter": "new",  "weight_oz": 0.1},
    {"id": 48, "name": "Amerykański Orzeł 1/10oz Mix/starsze", "keywords": ["orzeł", "eagle", "american"],                "year_filter": "old",  "weight_oz": 0.1},

    # ── Amerykański Bizon ──────────────────────────────────────────────────
    {"id": 49, "name": "Amerykański Bizon 1oz 2025/2026",    "keywords": ["bizon", "buffalo", "american buffalo"],  "year_filter": "new",  "weight_oz": 1.0},
    {"id": 50, "name": "Amerykański Bizon 1oz Mix/starsze",  "keywords": ["bizon", "buffalo", "american buffalo"],  "year_filter": "old",  "weight_oz": 1.0},

    # ── Lunar III ─────────────────────────────────────────────────────────
    {"id": 51, "name": "Lunar III Rok Konia 2026 1oz",    "keywords": ["lunar", "koń", "horse", "2026"],  "year_filter": "new",  "weight_oz": 1.0},
    {"id": 52, "name": "Lunar III Rok Konia 2026 1/2oz",  "keywords": ["lunar", "koń", "horse", "2026"],  "year_filter": "new",  "weight_oz": 0.5},
    {"id": 53, "name": "Lunar III Rok Konia 2026 1/4oz",  "keywords": ["lunar", "koń", "horse", "2026"],  "year_filter": "new",  "weight_oz": 0.25},
    {"id": 54, "name": "Lunar III Rok Konia 2026 1/10oz", "keywords": ["lunar", "koń", "horse", "2026"],  "year_filter": "new",  "weight_oz": 0.1},
    {"id": 55, "name": "Lunar III Rok Konia 2026 1/20oz", "keywords": ["lunar", "koń", "horse", "2026"],  "year_filter": "new",  "weight_oz": 0.05},

    # ── Inne monety ───────────────────────────────────────────────────────
    {"id": 56, "name": "Armillary A'coins Valcambi 1oz",  "keywords": ["armillary", "acoin", "a'coin"],  "year_filter": "any",  "weight_oz": 1.0},

    # ── Dukaty austriackie ────────────────────────────────────────────────
    {"id": 57, "name": "Dukat Austriacki Menniczy",    "keywords": ["dukat", "ducat", "menniczy", "restrike"],  "year_filter": "any",  "weight_g": 3.49},
    {"id": 58, "name": "Dukat Austriacki Obiegowy",    "keywords": ["dukat", "ducat", "obiegowy"],              "year_filter": "any",  "weight_g": 3.49},
    {"id": 59, "name": "4 Dukaty Austriackie Menniczy","keywords": ["4 dukat", "czworak", "4-dukat"],           "year_filter": "any",  "weight_g": 13.96},
    {"id": 60, "name": "5 Dukatów Austriackich Obiegowy","keywords": ["5 dukat", "czworak obieg"],              "year_filter": "any",  "weight_g": 17.45},

    # ── Monety historyczne USA ────────────────────────────────────────────
    {"id": 61, "name": "20 dolarów Saint-Gaudens 1907-1933",  "keywords": ["saint gaudens", "saint-gaudens", "20 dolar", "double eagle"],  "year_filter": "any",  "weight_g": 33.43},
    {"id": 62, "name": "20 dolarów Liberty Head 1850-1907",   "keywords": ["liberty head", "20 dolar", "liberty", "double eagle"],         "year_filter": "any",  "weight_g": 33.43},
    {"id": 63, "name": "10 dolarów Liberty Head 1838-1907",   "keywords": ["liberty head", "10 dolar", "liberty eagle"],                   "year_filter": "any",  "weight_g": 16.72},
    {"id": 64, "name": "10 dolarów Indian Head 1907-1933",    "keywords": ["indian head", "10 dolar", "indian eagle"],                     "year_filter": "any",  "weight_g": 16.72},

    # ── Monety historyczne Rosja ──────────────────────────────────────────
    {"id": 65, "name": "10 rubli Mikołaj II 1897-1911",  "keywords": ["rubel", "ruble", "mikołaj", "nikolai", "10 rubli"],  "year_filter": "any",  "weight_g": 8.60},
    {"id": 66, "name": "5 rubli Mikołaj II 1897-1911",   "keywords": ["rubel", "ruble", "mikołaj", "nikolai", "5 rubli"],   "year_filter": "any",  "weight_g": 4.30},

    # ── Sztabki Valcambi ──────────────────────────────────────────────────
    {"id": 67,  "name": "Valcambi 1g Nowa",       "keywords": ["valcambi", "1g", "1 g"],     "year_filter": "new",  "weight_g": 1.0},
    {"id": 68,  "name": "Valcambi 2,5g Nowa",     "keywords": ["valcambi", "2.5", "2,5"],    "year_filter": "new",  "weight_g": 2.5},
    {"id": 69,  "name": "Valcambi 5g Nowa",       "keywords": ["valcambi", "5g", "5 g"],     "year_filter": "new",  "weight_g": 5.0},
    {"id": 70,  "name": "Valcambi 10g Nowa",      "keywords": ["valcambi", "10g", "10 g"],   "year_filter": "new",  "weight_g": 10.0},
    {"id": 71,  "name": "Valcambi 20g Nowa",      "keywords": ["valcambi", "20g", "20 g"],   "year_filter": "new",  "weight_g": 20.0},
    {"id": 72,  "name": "Valcambi 1oz 31,1g Nowa","keywords": ["valcambi", "1oz", "31"],     "year_filter": "new",  "weight_g": 31.1},
    {"id": 73,  "name": "Valcambi 50g Nowa",      "keywords": ["valcambi", "50g", "50 g"],   "year_filter": "new",  "weight_g": 50.0},
    {"id": 74,  "name": "Valcambi 100g Nowa",     "keywords": ["valcambi", "100g", "100 g"], "year_filter": "new",  "weight_g": 100.0},
    {"id": 75,  "name": "Valcambi 250g Nowa",     "keywords": ["valcambi", "250g"],          "year_filter": "new",  "weight_g": 250.0},
    {"id": 76,  "name": "Valcambi 500g Nowa",     "keywords": ["valcambi", "500g"],          "year_filter": "new",  "weight_g": 500.0},
    {"id": 77,  "name": "Valcambi 1000g Nowa",    "keywords": ["valcambi", "1000g", "1 kg"], "year_filter": "new",  "weight_g": 1000.0},
    {"id": 78,  "name": "Valcambi CombiBar 20g",  "keywords": ["valcambi", "combi", "20g"],  "year_filter": "new",  "weight_g": 20.0},
    {"id": 79,  "name": "Valcambi CombiBar 50g",  "keywords": ["valcambi", "combi", "50g"],  "year_filter": "new",  "weight_g": 50.0},
    {"id": 80,  "name": "Valcambi CombiBar 100g", "keywords": ["valcambi", "combi", "100g"], "year_filter": "new",  "weight_g": 100.0},

    # ── Sztabki C.Hafner ──────────────────────────────────────────────────
    {"id": 81,  "name": "C.Hafner 1g Nowa",          "keywords": ["hafner", "c.hafner", "c hafner", "1g"],      "year_filter": "new",  "weight_g": 1.0},
    {"id": 82,  "name": "C.Hafner 2g Nowa",          "keywords": ["hafner", "c.hafner", "2g"],                  "year_filter": "new",  "weight_g": 2.0},
    {"id": 83,  "name": "C.Hafner 5g Nowa",          "keywords": ["hafner", "c.hafner", "5g"],                  "year_filter": "new",  "weight_g": 5.0},
    {"id": 84,  "name": "C.Hafner 10g Nowa",         "keywords": ["hafner", "c.hafner", "10g"],                 "year_filter": "new",  "weight_g": 10.0},
    {"id": 85,  "name": "C.Hafner 20g Nowa",         "keywords": ["hafner", "c.hafner", "20g"],                 "year_filter": "new",  "weight_g": 20.0},
    {"id": 86,  "name": "C.Hafner 1oz 31,1g Nowa",   "keywords": ["hafner", "c.hafner", "1oz", "31"],           "year_filter": "new",  "weight_g": 31.1},
    {"id": 87,  "name": "C.Hafner 50g Nowa",         "keywords": ["hafner", "c.hafner", "50g"],                 "year_filter": "new",  "weight_g": 50.0},
    {"id": 88,  "name": "C.Hafner 100g Nowa",        "keywords": ["hafner", "c.hafner", "100g"],                "year_filter": "new",  "weight_g": 100.0},
    {"id": 89,  "name": "C.Hafner 250g Nowa",        "keywords": ["hafner", "c.hafner", "250g"],                "year_filter": "new",  "weight_g": 250.0},
    {"id": 90,  "name": "C.Hafner 500g Nowa",        "keywords": ["hafner", "c.hafner", "500g"],                "year_filter": "new",  "weight_g": 500.0},
    {"id": 91,  "name": "C.Hafner 1000g Nowa",       "keywords": ["hafner", "c.hafner", "1000g", "1 kg"],       "year_filter": "new",  "weight_g": 1000.0},
    {"id": 92,  "name": "C.Hafner 1/2oz 15,55g Nowa","keywords": ["hafner", "c.hafner", "1/2oz", "15.55", "15,55"], "year_filter": "new",  "weight_g": 15.55},
    {"id": 93,  "name": "C.Hafner 1/4oz 7,78g Nowa", "keywords": ["hafner", "c.hafner", "1/4oz", "7.78", "7,78"],  "year_filter": "new",  "weight_g": 7.78},
    {"id": 94,  "name": "C.Hafner SmartPack 10x1g",  "keywords": ["hafner", "smartpack", "10x1", "10x1g"],       "year_filter": "new",  "weight_g": 10.0},
    {"id": 95,  "name": "C.Hafner SmartPack 20g",    "keywords": ["hafner", "smartpack", "20g"],                 "year_filter": "new",  "weight_g": 20.0},

    # ── Rynek wtórny / komisowe ───────────────────────────────────────────
    {"id": 96,  "name": "Rynek Wtórny 1g",     "keywords": ["wtórny", "komisow", "używan", "mixed", "1g"],    "year_filter": "old",  "weight_g": 1.0},
    {"id": 97,  "name": "Rynek Wtórny 2g",     "keywords": ["wtórny", "komisow", "używan", "mixed", "2g"],    "year_filter": "old",  "weight_g": 2.0},
    {"id": 98,  "name": "Rynek Wtórny 2,5g",   "keywords": ["wtórny", "komisow", "używan", "mixed", "2.5"],   "year_filter": "old",  "weight_g": 2.5},
    {"id": 99,  "name": "Rynek Wtórny 5g",     "keywords": ["wtórny", "komisow", "używan", "mixed", "5g"],    "year_filter": "old",  "weight_g": 5.0},
    {"id": 100, "name": "Rynek Wtórny 10g",    "keywords": ["wtórny", "komisow", "używan", "mixed", "10g"],   "year_filter": "old",  "weight_g": 10.0},
    {"id": 101, "name": "Rynek Wtórny 20g",    "keywords": ["wtórny", "komisow", "używan", "mixed", "20g"],   "year_filter": "old",  "weight_g": 20.0},
    {"id": 102, "name": "Rynek Wtórny 31,1g",  "keywords": ["wtórny", "komisow", "używan", "mixed", "31"],    "year_filter": "old",  "weight_g": 31.1},
    {"id": 103, "name": "Rynek Wtórny 50g",    "keywords": ["wtórny", "komisow", "używan", "mixed", "50g"],   "year_filter": "old",  "weight_g": 50.0},
    {"id": 104, "name": "Rynek Wtórny 100g",   "keywords": ["wtórny", "komisow", "używan", "mixed", "100g"],  "year_filter": "old",  "weight_g": 100.0},
    {"id": 105, "name": "Rynek Wtórny 250g",   "keywords": ["wtórny", "komisow", "używan", "mixed", "250g"],  "year_filter": "old",  "weight_g": 250.0},
    {"id": 106, "name": "Rynek Wtórny 500g",   "keywords": ["wtórny", "komisow", "używan", "mixed", "500g"],  "year_filter": "old",  "weight_g": 500.0},
    {"id": 107, "name": "Rynek Wtórny 1000g",  "keywords": ["wtórny", "komisow", "używan", "mixed", "1000g"], "year_filter": "old",  "weight_g": 1000.0},
]

MINTS = [
    {"id": "ARTAR",     "name": "ARTAR",            "url": "https://www.artar.com.pl"},
    {"id": "TAVEX",     "name": "TAVEX",             "url": "https://tavex.pl"},
    {"id": "KAPITALOWA","name": "KAPITAŁOWA",        "url": "https://mennicakapitalowa.pl"},
    {"id": "APART",     "name": "APART",             "url": "https://mennica.apart.pl"},
    {"id": "MAZOVIA",   "name": "MAZOVIA",           "url": "https://mennicamazovia.pl"},
    {"id": "SKARBOWA",  "name": "MENNICA SKARBOWA",  "url": "https://www.mennicaskarbowa.pl"},
    {"id": "ASCOIN",    "name": "ASCOIN",            "url": "https://ascoin.pl"},
]
