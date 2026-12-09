import random
from collections import namedtuple
from selectors import SelectSelector

NEUTRALNO = 0
NERESENO = 0
P1 = 1
P2 = 2

COVEK = "covek"
RACUNAR = "racunar"

MIN_N, MAX_N = 2, 30
MIN_K, MAX_K = 2, 15

PALETA = (
("narandzasta", "#E96F50"),
("zuta", "#F4CA58"),
("zelena", "#A7D36A"),
("ljubicasta", "#9671C4"),
("crvena", "#E53935"),
("tirkizna", "#41B6C4"),
("plava", "#4F78C4"),
("roze", "#D86BA5"),
("braon", "#8D6E63"),
("siva", "#9AA5B1"),
("tamnozelena", "#2E8B57"),
("bordo", "#9B2C4F"),
("svetloplava", "#9AD7F5"),
("bez", "#E6CFA7"),
("tamnoplava", "#2D3A8C")
)

SMEROVI = ((-1,0), (1,0), (0,-1), (0,1))

Polje = namedtuple("Polje", ["boja", "vlasnik"])

Stanje = namedtuple("Stanje", ["n", "k", "tabla", "na_potezu"])

def protivnik(igrac):
    return P2 if igrac == P1 else P1

def pocetna_pozicija(igrac, n):
    return (0, 0) if igrac == P1 else (n-1, n-1)

def naziv_boje(boja):
    return PALETA[boja][0]

def hex_boje(boja):
    return PALETA[boja][1]

def paleta(k):
    return dict(map(lambda b: (str(b), hex_boje(b)), range(k)))

def sva_polja(n):
    return tuple(map(lambda x: divmod(x, n), range(n*n)))

def polje(stanje, poz):
    return stanje.tabla[poz[0]][poz[1]]

def unutar_table(poz, n):
    return 0 <= poz[0] < n and 0 <= poz[1] < n

def susedi(poz, n):
    return set(filter(lambda p: unutar_table(p, n),
                      map(lambda d: (poz[0] + d[0], poz[1] + d[1]), SMEROVI)))

def susedi_skupa(polja, n):
    return set().union(*map(lambda p: susedi(p, n), polja)) - set(polja)

def region(stanje, igrac) -> set[tuple[int, int]]:
    return set(filter(lambda p: polje(stanje, p).vlasnik == igrac,
                      sva_polja(stanje.n)))

def velicina_regiona(stanje, igrac):
    return len(region(stanje, igrac))

def boja_regiona(stanje, igrac):
    r = region(stanje, igrac)
    start = pocetna_pozicija(igrac, stanje.n)
    if not r:
        return None
    return polje(stanje, start if start in r else min(r)).boja

def regioni_se_dodiruju(stanje):
    granica = susedi_skupa(region(stanje, P1), stanje.n)
    return any(map(lambda p: polje(stanje, p).vlasnik == P2, granica))

def proveri_parametre(n, k):
    if not isinstance(n, int) or not MIN_N <= n <= MAX_N:
        return f"Dimenzija mora biti ceo broj od {MIN_N} do {MAX_N}"
    if not isinstance(k, int) or not MIN_K <= k <= MAX_K:
        return f"Broj boja K mora biti ceo broj od {MIN_K} do {MAX_K}"
    return None

def parametri_iz_unosa(tekst_n, tekst_k):
    tn, tk = str(tekst_n).strip(), str(tekst_k).strip()
    if not tn.lstrip("-").isdigit():
        return None, None, "Dimenzija table N mora biti ceo broj"
    if not tk.lstrip("-").isdigit():
        return None, None, "Broj boja K mora biti ceo broj"
    n, k = int(tn), int(tk)
    greska = proveri_parametre(n, k)
    return (None, None, greska) if greska else (n, k, None)

def pocetni_vlasnik(poz: tuple[int, int], n: int):
    if poz == pocetna_pozicija(P1, n):
        return P1
    if poz == pocetna_pozicija(P2, n):
        return P2
    return NEUTRALNO

def napravi_pocetno_stanje(n, k, prvi=P1, seed=None):
    greska = proveri_parametre(n, k)
    if greska:
        raise ValueError(greska)
    rng = random.Random(seed)
    tabla = tuple(map(lambda i: tuple(map(
        lambda j: Polje(rng.randrange(k), pocetni_vlasnik((i,j), n)), range(n)
    )),range(n)))
    return Stanje(n, k, tabla, prvi)

def napravi_stanje(tabla, k, na_potezu):
    t = tuple(map(lambda red: tuple(map(lambda p: Polje(int(p[0]), int(p[1])), red)),tabla))
    return Stanje(len(t), k, t, na_potezu)

def podesi_igrace(prvi_igrac, prvi_igra):
    drugi = RACUNAR if prvi_igra == COVEK else COVEK
    return {prvi_igrac: prvi_igra, protivnik(prvi_igrac): drugi}

def dozvoljeni_potezi(stanje, igrac=None):
    igrac = stanje.na_potezu if igrac is None else igrac
    moj = region(stanje, igrac)
    if not moj:
        return ()
    granica = susedi_skupa(moj, stanje.n)
    neutralne = set(map(lambda p: polje(stanje, p).boja,
                        filter(lambda p: polje(stanje, p).vlasnik == NEUTRALNO, granica)))
    prot = protivnik(igrac)
    preuzimanje = set(map(lambda p: polje(stanje, p).boja,
                          filter(lambda p: polje(stanje, p).vlasnik == prot, granica)))
    return tuple(sorted(neutralne | preuzimanje))

def polja_koja_osvaja(stanje, boja: int, igrac=None):
    igrac = stanje.na_potezu if igrac is None else igrac
    n = stanje.n

    def neutralno_te_boje(p):
        x = polje(stanje, p)
        return x.vlasnik == NEUTRALNO and x.boja == boja

    osvojena = set()
    talas = set(filter(neutralno_te_boje, susedi_skupa(region(stanje, igrac), n)))
    while talas:
        osvojena |= talas
        talas = set(filter(neutralno_te_boje, susedi_skupa(talas, n))) - osvojena

    prot = protivnik(igrac)
    if regioni_se_dodiruju(stanje) and boja == boja_regiona(stanje, prot):
        osvojena |= region(stanje, prot)
    return osvojena

def proveri_kraj(stanje):
    v1, v2 = velicina_regiona(stanje, P1), velicina_regiona(stanje, P2)
    if v2 == 0 and v1 > 0:
        return True, P1, "P1 je preuzeo sva polja protivnickog regiona"
    if v1 == 0 and v2 > 0:
        return True, P2, "P2 je preuzeo sva polja protivnickog regiona"
    if not dozvoljeni_potezi(stanje):
        na_potezu = f"P{stanje.na_potezu} nema dozvoljen potez"
        if v1 == v2:
            return True, NERESENO, f"{na_potezu}, regioni su jednaki ({v1}:{v2})"
        pobednik = P1 if v1 > v2 else P2
        return True, pobednik, f"{na_potezu}; veci region ima P{pobednik} ({v1}:{v2})"
    return False, None, "Igra je u toku"

def boja_iz_unosa(tekst, k):
    t = str(tekst).strip().lower()
    if not t:
        return None, "Niste uneli boju"
    if t.lstrip("-").isdigit():
        b = int(t) - 1
        return (b, None) if 0 <= b < k else (None, f"Redni broj boje mora biti od 1 do {k}")
    nazivi = tuple(map(naziv_boje, range(k)))
    if t in nazivi:
        return nazivi.index(t), None
    return None, f"Nepoznata boja '{tekst.strip()}', unesite broj od 1 do {k} ili naziv boje"

def proveri_potez(stanje, boja):
    if not isinstance(boja, int) or not 0 <= boja < stanje.k:
        return False, "izabrana boja ne postoji"
    kraj, _, opis = proveri_kraj(stanje)
    if kraj:
        return False, f"Igra je zavrsena. {opis}"
    igrac, ime = stanje.na_potezu, naziv_boje(boja)
    if boja not in dozvoljeni_potezi(stanje):
        return False, (f"Boja '{ime}' nije dozvoljena za P{igrac} :"
                       f"njenim izborom region se ne povecava")
    osvaja = polja_koja_osvaja(stanje, boja)
    if boja == boja_regiona(stanje, protivnik(igrac)) and regioni_se_dodiruju(stanje):
        return True, f"P{igrac} bira '{ime}' i preuzima ceo region protivnika"
    return True, f"P{igrac} bira '{ime}' i osvaja {broj_polja(len(osvaja))}"

def broj_polja(x):
    if x % 10 == 1 and x % 100 != 11:
        return f"{x} novo polje"
    if 2 <= x % 10 <= 4 and not 12 <= x % 100 <= 14:
        return f"{x} nova polja"
    return f"{x} novih polja"

def tekstualni_prikaz(stanje):
    oznaka = {NEUTRALNO: " ", P1: "*", P2: "o"}
    red_u_tekst = lambda red: " ".join(map(lambda p: f"{p.boja+1:>2}{oznaka[p.vlasnik]}",red))
    return "\n".join(map(red_u_tekst, stanje.tabla))


def primeni_potez(stanje,boja):
    igrac=stanje.na_potezu
    noviRegion= region(stanje,igrac) | polja_koja_osvaja(stanje,boja)

    redovi=[]

    for i in range(0,stanje.n):
        red=[]
        for j in range(0,stanje.n):
            if(i,j) in noviRegion:
                red.append(Polje(boja,igrac))
            else:
                red.append(stanje.tabla[i][j])
        redovi.append(tuple(red))

    return stanje._replace(tabla=tuple(redovi),na_potezu=protivnik(igrac))

def odigraj_potez(stanje,boja):
    ispravan, poruka = proveri_potez(stanje,boja)
    if not ispravan:
        return None,poruka
    # osvoji polja
    return primeni_potez(stanje,boja), poruka

def sva_naredna_stanja(stanje):

    if proveri_kraj(stanje)[0]:
        return ()
    lista= dozvoljeni_potezi(stanje)
    stanja= []
    for boja in lista:
        stanja.append((boja,primeni_potez(stanje,boja)))
    return tuple(stanja)



