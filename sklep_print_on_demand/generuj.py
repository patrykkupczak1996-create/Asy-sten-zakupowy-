#!/usr/bin/env python3
"""Generuje projekty typograficzne na koszulki/naklejki (print on demand).

Kazdy projekt powstaje w dwoch wersjach kolorystycznych:
  *_jasne_tlo.png  - ciemny nadruk, na jasne koszulki i naklejki
  *_ciemne_tlo.png - jasny nadruk, na ciemne koszulki
PNG 4500x5400 px z przezroczystym tlem (standard Redbubble / Spreadshirt / TeePublic).

Uzycie:  python generuj.py            -> katalog projekty/ + podglad.png
Wymaga:  pip install pillow fonttools brotli
"""
from __future__ import annotations

import os
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

KATALOG = Path(__file__).resolve().parent
FONTY = KATALOG / "fonty"
WYJSCIE = KATALOG / "projekty"
W, H = 4500, 5400
MARGINES = 300


class Czcionka:
    """Czcionka zlozona z podzbiorow latin + latin-ext (fontsource dzieli je na dwa pliki)."""

    def __init__(self, nazwa: str):
        self.pliki = [FONTY / f"{nazwa}-latin-400-normal.woff", FONTY / f"{nazwa}-latin-ext-400-normal.woff"]
        self.mapy = [set(TTFont(str(p)).getBestCmap()) for p in self.pliki]
        self._cache: dict[tuple[int, int], ImageFont.FreeTypeFont] = {}

    def font(self, i: int, rozmiar: int) -> ImageFont.FreeTypeFont:
        k = (i, rozmiar)
        if k not in self._cache:
            self._cache[k] = ImageFont.truetype(str(self.pliki[i]), rozmiar)
        return self._cache[k]

    def wybierz(self, znak: str) -> int:
        for i, m in enumerate(self.mapy):
            if ord(znak) in m:
                return i
        return 0

    def kawalki(self, tekst: str):
        """Dzieli tekst na odcinki renderowane tym samym plikiem czcionki."""
        out: list[tuple[int, str]] = []
        for z in tekst:
            i = self.wybierz(z) if not z.isspace() else (out[-1][0] if out else 0)
            if out and out[-1][0] == i:
                out[-1] = (i, out[-1][1] + z)
            else:
                out.append((i, z))
        return out

    def szerokosc(self, tekst: str, rozmiar: int) -> float:
        return sum(self.font(i, rozmiar).getlength(t) for i, t in self.kawalki(tekst))

    def rysuj(self, d: ImageDraw.ImageDraw, x: float, y: float, tekst: str, rozmiar: int, kolor):
        for i, t in self.kawalki(tekst):
            f = self.font(i, rozmiar)
            d.text((x, y), t, font=f, fill=kolor, anchor="ls")
            x += f.getlength(t)


CZ = {n: Czcionka(n) for n in ("anton", "bebas-neue", "pacifico", "archivo-black")}


def zasieg(cz: Czcionka, tekst: str, rozmiar: int) -> tuple[int, int]:
    """(wysokosc nad linia bazowa, glebokosc pod nia) faktycznie narysowanego tekstu."""
    gora, dol = 0, 0
    for i, t in cz.kawalki(tekst):
        if t.strip():
            l, tp, r, b = cz.font(i, rozmiar).getbbox(t, anchor="ls")
            gora, dol = max(gora, -tp), max(dol, b)
    return gora, dol


# Projekt = lista linii: (tekst, czcionka, kolor_indeks, wzgledna_waga, opcje)
# kolor_indeks: 0 = glowny, 1 = akcent.  Linie skaluja sie tak, by wypelnic szerokosc.
PROJEKTY = {
    "mierz_dwa_razy": [
        ("MIERZ DWA RAZY", "anton", 0, 1.0, {}),
        ("TNIJ RAZ", "anton", 1, 1.0, {}),
        ("a potem i tak docinaj", "pacifico", 0, 0.55, {}),
    ],
    "zrobione_na_oko": [
        ("ZROBIONE", "anton", 0, 1.0, {}),
        ("NA OKO", "anton", 1, 1.0, {}),
        ("i działa", "pacifico", 0, 0.5, {}),
    ],
    "dziadek_naprawi": [
        ("DZIADEK", "archivo-black", 1, 1.0, {}),
        ("NAPRAWI", "archivo-black", 0, 1.0, {}),
        ("WSZYSTKO", "anton", 0, 0.9, {}),
        ("tylko nie od razu", "pacifico", 1, 0.5, {}),
    ],
    "tata_naprawi": [
        ("TATA", "archivo-black", 1, 1.0, {}),
        ("NAPRAWI", "archivo-black", 0, 1.0, {}),
        ("WSZYSTKO", "anton", 0, 0.9, {}),
        ("tylko nie od razu", "pacifico", 1, 0.5, {}),
    ],
    "zaraz_definicja": [
        ("ZARAZ", "anton", 1, 1.0, {}),
        ("(polish): anytime between", "bebas-neue", 0, 0.75, {}),
        ("five minutes and never", "bebas-neue", 0, 0.75, {}),
    ],
    "pierogi_love_language": [
        ("PIEROGI", "anton", 1, 1.0, {}),
        ("ARE MY", "bebas-neue", 0, 0.55, {}),
        ("LOVE LANGUAGE", "anton", 0, 0.9, {}),
    ],
    "polska_mama_czapka": [
        ("ZAŁÓŻ", "anton", 0, 1.0, {}),
        ("CZAPKĘ", "anton", 1, 1.0, {}),
        ("pozdrawia polska mama", "pacifico", 0, 0.5, {}),
    ],
    "wigilia_12_dan": [
        ("12 DAŃ", "anton", 1, 1.0, {}),
        ("I ANI KĘSA", "anton", 0, 0.85, {}),
        ("MNIEJ", "anton", 0, 0.85, {}),
        ("wigilia mode on", "pacifico", 1, 0.5, {}),
    ],
    "kawa_robota": [
        ("KAWA", "anton", 1, 0.8, {}),
        ("ROBOTA", "anton", 0, 0.8, {}),
        ("KAWA", "anton", 1, 0.8, {}),
        ("ROBOTA", "anton", 0, 0.8, {}),
        ("drzemka", "pacifico", 1, 0.5, {}),
    ],
    "moze_zawierac_sarkazm": [
        ("UWAGA", "archivo-black", 1, 1.0, {}),
        ("MOŻE ZAWIERAĆ", "anton", 0, 0.8, {}),
        ("SARKAZM", "anton", 0, 0.8, {}),
    ],
    "nie_panikuj_tasma": [
        ("NIE PANIKUJ", "anton", 0, 1.0, {}),
        ("JESTEM Z POLSKI", "bebas-neue", 1, 0.8, {}),
        ("naprawię to taśmą", "pacifico", 0, 0.55, {}),
    ],
    "stolarz_od_zawsze": [
        ("STOLARZ", "archivo-black", 0, 1.0, {}),
        ("drewno nie kłamie", "pacifico", 1, 0.55, {}),
    ],
}

PALETY = {
    # (glowny, akcent)
    "jasne_tlo": ((26, 26, 30, 255), (200, 30, 45, 255)),
    "ciemne_tlo": ((245, 240, 230, 255), (235, 64, 70, 255)),
}


def renderuj(linie, paleta) -> Image.Image:
    linie = [l for l in linie if not l[4].get("pomin")]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    szer = W - 2 * MARGINES
    odstep_rel = 0.22

    # 1. dla kazdej linii rozmiar, ktory wypelnia szerokosc * waga
    rozmiary = []
    for tekst, cz, _, waga, _ in linie:
        bazowy = 1000
        s = CZ[cz].szerokosc(tekst, bazowy)
        rozmiary.append(bazowy * szer * waga / s)

    # 2. wspolne przeskalowanie, zeby calosc zmiescila sie w wysokosci
    def wys_calosci(skala):
        hs = [zasieg(CZ[l[1]], l[0], int(r * skala)) for l, r in zip(linie, rozmiary)]
        sr = sum(g for g, _ in hs) / len(hs)
        return sum(g + d for g, d in hs) + odstep_rel * sr * (len(hs) - 1), hs

    skala = 1.0
    calk, hs = wys_calosci(skala)
    maks_h = H - 2 * MARGINES
    if calk > maks_h:
        skala = maks_h / calk
        calk, hs = wys_calosci(skala)

    odstep = odstep_rel * sum(g for g, _ in hs) / len(hs)
    y = (H - calk) / 2
    for (tekst, cz, ki, _, _), r, (g, dl) in zip(linie, rozmiary, hs):
        rozm = int(r * skala)
        y += g
        sz = CZ[cz].szerokosc(tekst, rozm)
        CZ[cz].rysuj(d, (W - sz) / 2, y, tekst, rozm, paleta[ki])
        y += dl + odstep
    return img


def podglad(pliki: list[Path]):
    kol, mini = 4, 450
    wiersze = (len(pliki) + kol - 1) // kol
    out = Image.new("RGB", (kol * mini, wiersze * int(mini * 1.2)), (255, 255, 255))
    for n, p in enumerate(pliki):
        im = Image.open(p)
        tlo = (240, 240, 240) if "jasne" in p.name else (30, 30, 34)
        bg = Image.new("RGBA", im.size, tlo + (255,))
        bg.alpha_composite(im)
        bg = bg.convert("RGB").resize((mini, int(mini * 1.2)))
        out.paste(bg, ((n % kol) * mini, (n // kol) * int(mini * 1.2)))
    out.save(KATALOG / "podglad.png", optimize=True)


def main():
    WYJSCIE.mkdir(exist_ok=True)
    pliki = []
    for nazwa, linie in PROJEKTY.items():
        for wariant, paleta in PALETY.items():
            p = WYJSCIE / f"{nazwa}_{wariant}.png"
            renderuj(linie, paleta).save(p, optimize=True)
            pliki.append(p)
            print(p.relative_to(KATALOG), f"{os.path.getsize(p) // 1024} KB")
    podglad(pliki)
    print("podglad.png")


if __name__ == "__main__":
    main()
