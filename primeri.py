from logic import napravi_stanje, P1, P2

POCETAK_BOJE = (
    "0115244302",
    "6657400575",
    "6622330252",
    "2527655572",
    "6737475775",
    "7735247446",
    "4375150310",
    "0431243306",
    "0055230111",
    "0005422206",
)
POCETAK_VLASNICI = (
    "1.........",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    ".........2",
)
TOK_BOJE = (
    "7777744302",
    "6677400575",
    "6677330252",
    "2577655572",
    "6737475775",
    "7735247446",
    "4375150220",
    "0431242206",
    "0055230222",
    "0005422202"
)
TOK_VLASNICI = (
    "11111.....",
    "..11......",
    "..11......",
    "..11......",
    "...1......",
    "..........",
    ".......22.",
    "......22..",
    ".......222",
    ".....222.2",
)
UNOS_BOJE = (
    "7777744302",
    "6677400575",
    "6677330252",
    "2577655572",
    "6737475775",
    "7735247446",
    "4375150110",
    "0431241106",
    "0055230111",
    "0005422201",
)
UNOS_VLASNICI = (
    "11111.....",
    "..11......",
    "..11......",
    "..11......",
    "...1......",
    "..........",
    ".......22.",
    "......22..",
    ".......222",
    ".........2",
)
KRAJ_BOJE = (
    "2222222302",
    "2222222575",
    "2222222252",
    "2522255522",
    "6222225225",
    "2225222222",
    "2325152222",
    "0431222222",
    "0055222222",
    "0005222222",
)
KRAJ_VLASNICI = (
    "1111111...",
    "1111111...",
    "11111111.1",
    "1.111...11",
    ".11111.11.",
    "111.111111",
    "1.1...1111",
    "....111111",
    "....111111",
    "....111111",
)

def iz_teksta(boje, vlasnici, k, na_potezu):
    vlasnik = {".":0, "1": P1, "2": P2}
    tabla = tuple(map(lambda redovi: tuple(map(lambda bv: (int(bv[0]), vlasnik[bv[1]]),
                                                           zip(redovi[0], redovi[1]))),
                                                           zip(boje, vlasnici)))
    return napravi_stanje(tabla, k, na_potezu)

def primer_pocetak():
    return iz_teksta(POCETAK_BOJE, POCETAK_VLASNICI, 8, P1)

def primer_tok():
    return iz_teksta(TOK_BOJE, TOK_VLASNICI, 8, P1)

def primer_unos():
    return iz_teksta(UNOS_BOJE, UNOS_VLASNICI, 8, P2)

def primer_kraj():
    return iz_teksta(KRAJ_BOJE, KRAJ_VLASNICI, 8, P2)

PRIMERI = (
    ("Pocetno stanje (slajd)", primer_pocetak),
    ("Stanje u toku igre (slajd)", primer_tok),
    ("Unos poteza, na potezu P2 (slajd)", primer_unos),
    ("Kraj igre, pobeda P1 (slajd)", primer_kraj),
)
