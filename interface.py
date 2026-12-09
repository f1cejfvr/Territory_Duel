import tkinter as tk
from tkinter import ttk

import logic as L
from primeri import PRIMERI

POZADINA = "#F5F7F9"
POZADINA_TABLE = "#E3E9EF"
TEKST = "#1F2933"
SIVI_TEKST = "#52606D"
CRNA = "#14171A"
BELA = "#FFFFFF"
GRESKA = "#C0392B"
USPEH = "#1E8449"
INFO = "#2D5AA0"
FONT = "Helvetica"
SIRINA_PANELA = 330

def primeni(funkcija, elementi):
    list(map(funkcija,elementi))

def zaobljeni_pravougaonik(platno, x1, y1, x2, y2, r, **opcije):
    t = (x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
         x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
         x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 +r,
         x1, y1 + r, x1, y1)
    return platno.create_polygon(t, smooth = True, **opcije)

def polja_teksta(x):
    return f"{x} polje" if x % 10 == 1 and x % 100 != 11 else f"{x} polja"

def ime_igraca(igrac):
    return f"P{igrac} ({'crni' if igrac == L.P1 else 'beli'})"



class Aplikacija(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Territory Duel")
        self.configure(bg=POZADINA)
        self.resizable(False, False)
        self.okvir = None
        self.podesi_stil()
        self.prikazi_podesavanja()

    def podesi_stil(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=POZADINA, foreground=TEKST, font=(FONT, 11))
        s.configure("TFrame", background=POZADINA)
        s.configure("TLabel", background=POZADINA)
        s.configure("TRadiobutton", background=POZADINA)
        s.configure("Naslov.TLabel", font=(FONT, 18, "bold"))
        s.configure("Podnaslov.TLabel", font=(FONT, 11), foreground=SIVI_TEKST)
        s.configure("Jako.TLabel", font=(FONT, 11, "bold"))
        s.configure("Sitno.TLabel", font=(FONT, 10), foreground=SIVI_TEKST)
        s.configure("TButton", padding=(12, 5))

    def zameni_okvir(self, novi):
        if self.okvir is not None:
            self.okvir.destroy()
        self.okvir = novi
        novi.pack(padx=24, pady=20)

    def prikazi_podesavanja(self):
        self.zameni_okvir(EkranPodesavanja(self))

    def prikazi_igru(self, stanje, igraci):
        self.zameni_okvir(EkranIgre(self, stanje, igraci))




class EkranPodesavanja(ttk.Frame):
    def __init__(self, app):
        super().__init__(app)
        self.app = app
        self.n = tk.StringVar(value="10")
        self.k = tk.StringVar(value="8")
        self.prvi_igrac = tk.IntVar(value=L.P1)
        self.prvi_igra = tk.StringVar(value=L.COVEK)
        self.protiv_racunara = tk.BooleanVar(value=False)
        self.greska = tk.StringVar()

        ttk.Label(self, text="Territory Duel", style="Naslov.TLabel").grid(
            row=0, column=0, columnspan=3, sticky="w")
        ttk.Label(self, text="Territory Duel - podesavanja", style="Podnaslov.TLabel").grid(
                    row=1, column=0, columnspan=3, sticky="w", pady=(0, 16))

        ttk.Label(self, text=f"Dimenzija table N ({L.MIN_N}-{L.MAX_N}):").grid(
            row=2, column=0, sticky="w", pady=4)
        ttk.Spinbox(self, from_=L.MIN_N, to=L.MAX_N, textvariable=self.n, width=6).grid(
            row=2, column=1, sticky="w", padx=(12, 0))
        ttk.Label(self, text=f"Broj boja K ({L.MIN_K}-{L.MAX_K}):").grid(
            row=3, column=0, sticky="w", pady=4)
        ttk.Spinbox(self, from_=L.MIN_K, to=L.MAX_K, textvariable=self.k, width=6).grid(
            row=3, column=1, sticky="w", padx=(12, 0))

        ttk.Label(self, text="Koji igrac igra prvi:").grid(row=4, column=0, sticky="w", pady=(12, 4))
        ttk.Radiobutton(self, text="P1 (crni, gore-levo)", variable=self.prvi_igrac, value=L.P1).grid(
            row=4, column=1, sticky="w", padx=(12, 0), pady=(12, 4))
        ttk.Radiobutton(self, text="P2 (beli, dole-desno)", variable=self.prvi_igrac, value=L.P2).grid(
            row=4, column=2, sticky="w", padx=(12, 0), pady=(12, 4))

        ttk.Label(self, text="Nacin igre:").grid(row=5, column=0, sticky="w", pady=4)
        ttk.Radiobutton(self, text="Covek - covek", variable=self.protiv_racunara, value=False,
                        command=self.osvezi_izbor).grid(row=5, column=1, sticky="w", padx=(12, 0))
        ttk.Radiobutton(self, text="Covek - racunar", variable=self.protiv_racunara, value=True,
                        command=self.osvezi_izbor).grid(row=5, column=2, sticky="w", padx=(12, 0))

        ttk.Label(self, text="Ko igra prvi:").grid(row=6, column=0, sticky="w", pady=4)
        self.rb_covek = ttk.Radiobutton(self, text="Covek", variable=self.prvi_igra, value=L.COVEK)
        self.rb_covek.grid(row=6, column=1, sticky="w", padx=(12, 0))
        self.rb_racunar = ttk.Radiobutton(self, text="Racunar", variable=self.prvi_igra, value=L.RACUNAR)
        self.rb_racunar.grid(row=6, column=2, sticky="w", padx=(12, 0))
        self.osvezi_izbor()

        ttk.Button(self, text="Zapocni igru", command=self.zapocni).grid(row=7, column=0, sticky="w", pady=(18, 4))
        ttk.Label(self, textvariable=self.greska, foreground=GRESKA, wraplength=480).grid(
            row=8, column=0, columnspan=3, sticky="w")

        ttk.Separator(self).grid(row=9, column=0, columnspan=3, sticky="ew", pady=14)
        ttk.Label(self, text="Prikaz primera:", style="Jako.TLabel").grid(
            row=10, column=0, columnspan=3, sticky="w", pady=(0, 6))
        primeni(lambda ip: ttk.Button(self, text=ip[1][0],
                                      command=lambda: self.primer(ip[1][1])).grid(
            row=11 + ip[0], column=0, columnspan=3, sticky="w", pady=2), enumerate(PRIMERI))

    def osvezi_izbor(self):
        # "Ko igra prvi" ima smisla samo kad se igra protiv racunara
        stanje = "normal" if self.protiv_racunara.get() else "disabled"
        self.rb_covek.config(state=stanje)
        self.rb_racunar.config(state=stanje)


    def zapocni(self):
        n, k, greska = L.parametri_iz_unosa(self.n.get(), self.k.get())
        if greska:
            self.greska.set(greska)
            return
        prvi = self.prvi_igrac.get()
        stanje = L.napravi_pocetno_stanje(n, k, prvi)
        if self.protiv_racunara.get():
            igraci = L.podesi_igrace(prvi, self.prvi_igra.get())
        else:
            igraci = {L.P1: L.COVEK, L.P2: L.COVEK}
        self.app.prikazi_igru(stanje, igraci)

    def primer(self, napravi):
        self.app.prikazi_igru(napravi(), {L.P1: L.COVEK, L.P2: L.COVEK})




class EkranIgre(ttk.Frame):
    def __init__(self, app, stanje, igraci):
        super().__init__(app)
        self.app, self.stanje, self.igraci = app, stanje, igraci
        self.izabrana = None
        self.dozvoljene = ()
        self.kraj = False
        n, k = stanje.n, stanje.k
        self.c = max(16, min(52, 500 // n))
        self.g = max(2, self.c // 14)
        self.m = 12
        self.ps, self.pg = 34, 10
        self.tabla_px = n * self.c + (n - 1) * self.g + 2 * self.m
        paleta_px = k * self.ps + (k - 1) * self.pg
        sirina = max(self.tabla_px, paleta_px)
        self.tabla_x = (sirina - self.tabla_px) // 2
        self.paleta_x = (sirina - paleta_px) // 2
        self.paleta_y = self.tabla_px + 20
        visina = self.paleta_y + self.ps + 24

        self.platno = tk.Canvas(self, width=sirina, height=visina, bg=POZADINA, highlightthickness=0)
        self.platno.grid(row=0, column=0, sticky="n")
        self.panel = ttk.Frame(self, width=SIRINA_PANELA)
        self.panel.grid(row=0, column=1, sticky="n", padx=(28, 0))
        self.napravi_panel()
        self.osvezi()

    def napravi_panel(self):
        p = self.panel
        w = SIRINA_PANELA
        ttk.Label(p, text="Territory Duel", style="Naslov.TLabel").pack(anchor="w")
        ttk.Label(p, text=f"Tabla {self.stanje.n}x{self.stanje.n}, {self.stanje.k} boja",
                  style="Podnaslov.TLabel").pack(anchor="w", pady=(0, 14))
        self.lbl_potez = ttk.Label(p, style="Jako.TLabel")
        self.lbl_potez.pack(anchor="w")
        self.lbl_igraci = ttk.Label(p, style="Sitno.TLabel")
        self.lbl_igraci.pack(anchor="w", pady=(2, 10))
        self.lbl_p1 = ttk.Label(p)
        self.lbl_p1.pack(anchor="w")
        self.lbl_p2 = ttk.Label(p)
        self.lbl_p2.pack(anchor="w")
        self.lbl_dozvoljene = ttk.Label(p, wraplength=w, justify="left")
        self.lbl_dozvoljene.pack(anchor="w", pady=(10, 0))

        ttk.Separator(p).pack(fill="x", pady=14)
        ttk.Label(p, text="Unos poteza", style="Jako.TLabel").pack(anchor="w")
        ttk.Label(p, text="Kliknite boju u paleti", wraplength=w, justify="left", style="Sitno.TLabel").pack(anchor="w", pady=(2, 6))
        red = ttk.Frame(p)
        red.pack(anchor="w")
        self.unos = ttk.Entry(red, width=18)
        self.unos.pack(side="left")
        self.unos.bind("<Return>", lambda _: self.unos_iz_polja())
        self.dugme = ttk.Button(red, text="Izaberi", command=self.unos_iz_polja)
        self.dugme.pack(side="left", padx=(8, 0))
        self.lbl_poruka = ttk.Label(p, wraplength=w, justify="left")
        self.lbl_poruka.pack(anchor="w", pady=(8, 0))

        ttk.Separator(p).pack(fill="x", pady=14)
        self.lbl_kraj = ttk.Label(p, wraplength=w, justify="left", style="Jako.TLabel")
        self.lbl_kraj.pack(anchor="w")
        ttk.Button(p, text="Nova igra", command=self.app.prikazi_podesavanja).pack(anchor="w", pady=(14, 0))

    def opis_regiona(self, igrac):
        vel = L.velicina_regiona(self.stanje, igrac)
        if vel == 0:
            return f"Region {ime_igraca(igrac)}: nema polja"
        boja = L.naziv_boje(L.boja_regiona(self.stanje, igrac))
        return f"Region {ime_igraca(igrac)}: {polja_teksta(vel)}, boja {boja}"

    def prikazi_poruku(self, tekst, boja):
        self.lbl_poruka.config(text=tekst, foreground=boja)

    def osvezi(self):
        s = self.stanje
        self.dozvoljene = L.dozvoljeni_potezi(s)
        kraj, pobednik, opis = L.proveri_kraj(s)
        self.kraj = kraj
        self.crtaj()

        self.lbl_potez.config(text=f"Na potezu: {ime_igraca(s.na_potezu)} - {self.igraci[s.na_potezu]}")
        self.lbl_igraci.config(text=f"P1: {self.igraci[L.P1]}, P2: {self.igraci[L.P2]}")
        self.lbl_p1.config(text=self.opis_regiona(L.P1))
        self.lbl_p2.config(text=self.opis_regiona(L.P2))
        nazivi = ", ".join(map(lambda b: f"{b+1}. {L.naziv_boje(b)}", self.dozvoljene))
        self.lbl_dozvoljene.config(text=f"Dozvoljene boje: {nazivi or 'nema'}")

        if kraj:
            naslov = "Nereseno" if pobednik == L.NERESENO else f"Kraj igre - pobednik je P{pobednik}"
            self.lbl_kraj.config(text=f"{naslov}\n{opis}", foreground=USPEH)
        else:
            self.lbl_kraj.config(text="Igra je u toku", foreground=TEKST)

        aktivan = not kraj and self.igraci[s.na_potezu] == L.COVEK
        self.unos.config(state="normal" if aktivan else "disabled")
        self.dugme.config(state="normal" if aktivan else "disabled")
        if kraj:
            self.prikazi_poruku("Igra je zavrsena, unos nije moguc", INFO)
        elif not aktivan:
            self.prikazi_poruku("Na potezu je racunar. Izbor poteza racunara", INFO)
        else:
            self.prikazi_poruku("", TEKST)


    def kordinate(self, poz):
        i, j = poz
        x1 = self.tabla_x + self.m + j * (self.c + self.g)
        y1 = self.m + i * (self.c + self.g)
        return x1, y1, x1 + self.c, y1 + self.c

    def crtaj(self):
        self.platno.delete("all")
        x0 = self.tabla_x
        zaobljeni_pravougaonik(self.platno, x0, 0, x0 + self.tabla_px, self.tabla_px, 12, fill=POZADINA_TABLE, outline="")
        primeni(self.crtaj_polje, L.sva_polja(self.stanje.n))
        primeni(self.crtaj_oznaku_pocetka, (L.P1, L.P2))
        if self.izabrana is not None:
            primeni(self.oznaci_polje, L.polja_koja_osvaja(self.stanje, self.izabrana))
        primeni(self.crtaj_boju_palete, range(self.stanje.k))

    def crtaj_polje(self, poz):
        p = L.polje(self.stanje, poz)
        x1, y1, x2, y2 = self.kordinate(poz)
        zaobljeni_pravougaonik(self.platno, x1, y1, x2, y2, max(2, self.c // 8),
                               fill=L.hex_boje(p.boja), outline="")
        pocetna = poz in (L.pocetna_pozicija(L.P1, self.stanje.n),
                          L.pocetna_pozicija(L.P2, self.stanje.n))
        if p.vlasnik != L.NEUTRALNO and not pocetna:
            r = max(2.5, self.c * 0.1)
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            ispuna, ivica = (CRNA, BELA) if p.vlasnik == L.P1 else (BELA, "#3A3F44")
            self.platno.create_oval(cx - r, cy - r, cx + r, cy + r, fill=ispuna, outline=ivica, width=1)

    def crtaj_oznaku_pocetka(self, igrac):
        x1, y1, x2, y2 = self.kordinate(L.pocetna_pozicija(igrac, self.stanje.n))
        cx, cy = (x1 + x2) /2, (y1 + y2) /2
        r = self.c * (0.36 if self.c >= 30 else 0.5)
        ispuna, ivica, tekst = (CRNA, BELA, BELA) if igrac == L.P1 else (BELA, CRNA, CRNA)
        self.platno.create_oval(cx - r, cy - r, cx + r, cy + r, fill=ispuna, outline=ivica,
                                width=max(1, self.c // 26))
        self.platno.create_text(cx, cy, text=f"P{igrac}", fill=tekst, font=(FONT, max(7, int(self.c * 0.22)), "bold"))

    def oznaci_polje(self, poz):
        x1, y1, x2, y2 = self.kordinate(poz)
        self.platno.create_rectangle(x1 + 1, y1 + 1, x2 - 1, y2 - 1, outline=CRNA, width=2, dash=(4, 2))

    def crtaj_boju_palete(self, boja):
        x1 = self.paleta_x + boja * (self.ps + self.pg)
        y1 = self.paleta_y
        x2, y2 = x1 + self.ps, y1 + self.ps
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        oznaka = f"boja{boja}"
        izabrana = boja == self.izabrana
        zaobljeni_pravougaonik(self.platno, x1, y1, x2, y2, 5, fill=L.hex_boje(boja),
                               outline=CRNA if izabrana else "", width=3 if izabrana else 1, tags=(oznaka,))
        if boja not in self.dozvoljene:
            d = self.ps * 0.16
            self.platno.create_line(cx - d, cy - d, cx + d, cy + d, fill="#3A3F44", width=2, tags=(oznaka,))
            self.platno.create_line(cx - d, cy + d, cx + d, cy - d, fill="#3A3F44", width=2, tags=(oznaka,))
        self.platno.create_text(cx, y2 + 11, text=str(boja+1), font=(FONT, 9), fill=SIVI_TEKST, tags=(oznaka,))
        self.platno.tag_bind(oznaka, "<Button-1>", lambda _: self.unesi_potez(boja))
        self.platno.tag_bind(oznaka, "<Enter>", lambda _: self.platno.config(cursor="hand2"))
        self.platno.tag_bind(oznaka, "<Leave>", lambda _: self.platno.config(cursor=""))

    def unos_blokiran(self):
        if self.kraj:
            self.prikazi_poruku("Igra je zavrsena", INFO)
            return True
        if self.igraci[self.stanje.na_potezu] == L.RACUNAR:
            self.prikazi_poruku("Sada je na potezu racunar", INFO)
            return True
        return False

    def unos_iz_polja(self):
        if self.unos_blokiran():
            return
        boja, greska = L.boja_iz_unosa(self.unos.get(), self.stanje.k)
        if greska:
            self.izabrana = None
            self.prikazi_poruku(greska, GRESKA)
            self.crtaj()
            self.unesi_potez(boja)
            return


    def unesi_potez(self, boja):
        if self.unos_blokiran():
            return

        novo_stanje, poruka = L.odigraj_potez(self.stanje, boja)

        if novo_stanje is None:
            self.prikazi_poruku(f"Neispravan potez: {poruka}", GRESKA)
            return


        self.stanje = novo_stanje
        self.izabrana = None
        self.unos.delete(0, "end")
        self.osvezi()
        self.prikazi_poruku(poruka, USPEH)