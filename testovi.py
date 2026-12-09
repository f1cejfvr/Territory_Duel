"""Testovi za II fazu (pokretanje: python testovi.py)."""
import os
import tempfile

import logic as L
from primeri import primer_unos, primer_tok, iz_teksta


def test_potez_sa_slajda():
    # Slajd "unos poteza": P2 bira zelenu boju (indeks 2) i osvaja 3 nova polja
    s = primer_unos()
    pre = L.velicina_regiona(s, L.P2)
    novo, poruka = L.odigraj_potez(s, 2)
    assert novo is not None, poruka
    assert L.velicina_regiona(novo, L.P2) == pre + 3
    assert all(map(lambda p: L.polje(novo, p).boja == 2, L.region(novo, L.P2)))
    assert novo.na_potezu == L.P1
    assert L.region(novo, L.P1) == L.region(s, L.P1)


def test_nedozvoljen_potez_ne_menja_stanje():
    s = primer_tok()
    zabranjena = next(filter(lambda b: b not in L.dozvoljeni_potezi(s), range(s.k)))
    novo, poruka = L.odigraj_potez(s, zabranjena)
    assert novo is None and "nije dozvoljena" in poruka
    novo, poruka = L.odigraj_potez(s, 99)
    assert novo is None


def test_preuzimanje_protivnickog_regiona():
    # Regioni se dodiruju, P1 bira boju P2 (1) i preuzima ceo region -> pobeda P1
    s = iz_teksta(("0111", "2311", "3333", "3331"),
                  ("1222", "..22", "....", "...."), 4, L.P1)
    assert L.dozvoljeni_potezi(s) == (1, 2)
    novo, _ = L.odigraj_potez(s, 1)
    assert L.velicina_regiona(novo, L.P2) == 0
    assert L.proveri_kraj(novo)[:2] == (True, L.P1)


def test_sva_naredna_stanja():
    s = L.napravi_pocetno_stanje(10, 6, seed=7)
    naredna = L.sva_naredna_stanja(s)
    assert tuple(map(lambda bs: bs[0], naredna)) == L.dozvoljeni_potezi(s)
    assert all(map(lambda bs: L.velicina_regiona(bs[1], L.P1) > 1, naredna))
    assert all(map(lambda bs: bs[1].na_potezu == L.P2, naredna))


def test_cela_partija_se_zavrsava():
    s = L.napravi_pocetno_stanje(12, 5, seed=3)
    potezi = 0
    while not L.proveri_kraj(s)[0]:
        s = L.primeni_potez(s, L.dozvoljeni_potezi(s)[0])
        potezi += 1
        assert potezi < 400
    assert L.proveri_kraj(s)[0]
    assert L.sva_naredna_stanja(s) == ()


def test_json_cuvanje_i_ucitavanje():
    s = L.primeni_potez(L.napravi_pocetno_stanje(8, 4, seed=1), 0)
    putanja = os.path.join(tempfile.mkdtemp(), "stanje.json")
    assert L.sacuvaj_stanje(s, putanja) is None
    ucitano, greska = L.ucitaj_stanje(putanja)
    assert greska is None, greska
    assert ucitano.tabla == s.tabla and ucitano.na_potezu == s.na_potezu and ucitano.k == s.k


def test_json_primer_iz_zadatka():
    podaci = {"palette": {"0": "#E96F50", "1": "#F4CA58", "2": "#A7D36A", "3": "#9671C4"},
              "board": [[[1, 1], [2, 0], [3, 0]],
                        [[2, 0], [3, 0], [2, 2]],
                        [[1, 0], [0, 0], [2, 2]]],
              "current_player": 1}
    s, greska = L.stanje_iz_recnika(podaci)
    assert greska is None, greska
    assert s.n == 3 and s.k == 4 and s.na_potezu == L.P1
    assert L.stanje_iz_recnika(L.stanje_u_recnik(s))[0] == s


def test_json_neispravni_podaci():
    dobar = {"palette": {"0": "#E96F50", "1": "#F4CA58"},
             "board": [[[0, 1], [1, 0]], [[1, 0], [0, 2]]], "current_player": 2}
    assert L.stanje_iz_recnika(dobar)[1] is None
    losi = (
        {**dobar, "current_player": 3},
        {**dobar, "palette": {"0": "crvena", "1": "#F4CA58"}},
        {**dobar, "palette": {"0": "#E96F50"}},
        {**dobar, "board": [[[0, 1], [1, 0]], [[1, 0]]]},
        {**dobar, "board": [[[0, 1], [5, 0]], [[1, 0], [0, 2]]]},
        {**dobar, "board": [[[0, 1], [1, 1]], [[1, 0], [0, 2]]]},   # region P1 nije iste boje
        {**dobar, "board": [[[0, 0], [1, 1]], [[1, 0], [0, 2]]]},   # P1 bez pocetnog polja
        {k: v for k, v in dobar.items() if k != "board"},
        [1, 2, 3],
    )
    assert all(map(lambda d: L.stanje_iz_recnika(d)[0] is None, losi))
    putanja = os.path.join(tempfile.mkdtemp(), "lose.json")
    with open(putanja, "w") as f:
        f.write("{nije json")
    assert L.ucitaj_stanje(putanja)[1] == "Datoteka nije ispravan JSON"
    assert L.ucitaj_stanje(putanja + "x")[0] is None


if __name__ == "__main__":
    testovi = tuple(filter(lambda kv: kv[0].startswith("test_"), dict(globals()).items()))
    list(map(lambda kv: kv[1](), testovi))
    print(f"Svi testovi su prosli ({len(testovi)})")
