#!/usr/bin/env python3
"""Generuje produkt: kalendarz adwentowy do druku "Adwent razem" (PDF, A4).

Uzycie: python generuj_pdf.py   ->  adwent_razem.pdf  (+ okladka.png do sklepu)
Wymaga: Node + playwright (Chromium) - PDF renderuje przegladarka.
"""
import base64
import json
import subprocess
from pathlib import Path

K = Path(__file__).resolve().parent
F = K / "fonty"

ZADANIA = [
    "Zróbcie razem łańcuch z kolorowego papieru na choinkę. Policzcie ogniwa!",
    "Napisz albo narysuj list do Świętego Mikołaja.",
    "Upieczcie lub udekorujcie pierniczki. Kto zrobi najśmieszniejszą buzię?",
    "Wieczór z latarką: czytajcie zimową bajkę schowani pod kocem.",
    "Zróbcie karmnik dla ptaków i powieście go za oknem.",
    "Mikołajki! Poszukaj w domu małej niespodzianki. Ciepło… zimno… gorąco!",
    "Zatańczcie razem do trzech ulubionych piosenek.",
    "Narysuj kartkę świąteczną dla babci albo dziadka.",
    "Zbudujcie bazę z koców i poduszek. Dziś tam jemy podwieczorek!",
    "Spacer w poszukiwaniu najpiękniej udekorowanego okna w okolicy.",
    "Wytnijcie papierowe płatki śniegu i przyklejcie je na szybę.",
    "Wieczór gier planszowych. Przegrany parzy wszystkim herbatę!",
    "Zróbcie razem kakao i wymyślcie dla niego zabawną nazwę.",
    "Zrób dobry uczynek: pomóż komuś, zanim poprosi.",
    "Nagrajcie krótkie wideo z życzeniami dla rodziny.",
    "Kalambury o zimie i świętach: pokaż bałwana bez słów!",
    "Zróbcie ozdobę z szyszek, makaronu albo guzików.",
    "Wybierz zabawkę, którą chcesz podarować dziecku, które jej potrzebuje.",
    "Kino domowe: świąteczna bajka, koc i miska popcornu.",
    "Sprzątanie pokoju na wyścigi, z głośną muzyką!",
    "Najkrótszy dzień roku. Zjedzcie kolację przy świecach.",
    "Wypiszcie 10 rzeczy, za które jesteście wdzięczni w tym roku.",
    "Pomóż przy wigilijnych potrawach: ulep pierogi albo uszka.",
    "Wigilia! Wypatruj pierwszej gwiazdki i złóż komuś życzenia.",
]
KOLORY = ["#c8323c", "#1f6b4f", "#d99a1e", "#2b4a8b"]


def font_face(rodzina, plik_baza, waga):
    out = []
    for subset, zakres in (("latin", "U+0000-00FF,U+2000-206F,U+20AC"), ("latin-ext", "U+0100-024F,U+1E00-1EFF")):
        b64 = base64.b64encode((F / f"{plik_baza}-{subset}-{waga}-normal.woff2").read_bytes()).decode()
        out.append(f"@font-face{{font-family:'{rodzina}';font-weight:{waga};"
                   f"src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:{zakres}}}")
    return "\n".join(out)


FONTY = "\n".join(font_face("Fredoka", "fredoka", w) for w in (400, 600, 700)) + "\n" + \
        "\n".join(font_face("Nunito", "nunito", w) for w in (400, 700))

CSS = FONTY + """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Nunito,sans-serif;color:#2a2320}
.str{width:210mm;height:297mm;padding:14mm;page-break-after:always;position:relative;overflow:hidden;background:#fffaf3}
.str:last-child{page-break-after:auto}
h1,h2,h3{font-family:Fredoka,sans-serif;margin:0}
.snieg{position:absolute;inset:0;pointer-events:none;
 background-image:radial-gradient(circle,#e9dfd0 1.4mm,transparent 1.5mm),radial-gradient(circle,#efe6d8 0.9mm,transparent 1mm);
 background-size:38mm 41mm,23mm 27mm;background-position:5mm 7mm,17mm 19mm;opacity:.9}
/* okladka */
.okl{display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:8mm;background:#1f3d33;color:#fffaf3}
.okl .snieg{opacity:.12;filter:invert(1)}
.okl .nad{font-family:Fredoka;font-weight:600;letter-spacing:.3em;text-transform:uppercase;font-size:13pt;color:#f2c14e}
.okl h1{font-size:68pt;font-weight:700;line-height:.95}
.okl h1 span{color:#f2c14e}
.okl .pod{font-size:17pt;max-width:140mm;line-height:1.35}
.liczby{display:grid;grid-template-columns:repeat(8,15mm);gap:3mm;margin-top:6mm}
.liczby div{height:15mm;border-radius:50%;display:grid;place-items:center;font-family:Fredoka;font-weight:700;font-size:15pt;color:#1f3d33}
.okl .stopka{position:absolute;bottom:12mm;font-size:10pt;opacity:.75}
/* instrukcja */
.instr h2{font-size:30pt;color:#c8323c;margin-bottom:6mm}
.instr ol{font-size:13pt;line-height:1.55;padding-left:7mm;margin:0 0 8mm}
.instr li{margin-bottom:3mm}
.ramka{border:2px dashed #d99a1e;border-radius:6mm;padding:7mm;font-size:12pt;line-height:1.5;background:#fff}
.ramka h3{font-size:16pt;color:#1f6b4f;margin-bottom:3mm}
/* karty */
.karty{display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(3,1fr);height:100%;gap:0}
.karta{border:1px dashed #b9ab98;padding:7mm;display:flex;flex-direction:column;gap:4mm;position:relative;background:#fffaf3}
.karta .nr{width:24mm;height:24mm;border-radius:50%;color:#fff;display:grid;place-items:center;font-family:Fredoka;font-weight:700;font-size:30pt}
.karta .dz{font-family:Fredoka;font-weight:600;font-size:10pt;letter-spacing:.2em;text-transform:uppercase;color:#8a7a68}
.karta p{font-size:15pt;line-height:1.35;margin:0;font-weight:700}
.karta .ok{position:absolute;right:7mm;bottom:7mm;display:flex;align-items:center;gap:2mm;font-size:9pt;color:#8a7a68}
.karta .ok i{width:7mm;height:7mm;border:2px solid #b9ab98;border-radius:2mm;display:inline-block}
.nozyczki{position:absolute;top:4mm;right:14mm;font-size:9pt;color:#8a7a68}
/* mapa */
.mapa h2{font-size:30pt;color:#1f6b4f;margin-bottom:3mm}
.mapa .opis{font-size:12pt;margin:0 0 7mm}
.siatka{display:grid;grid-template-columns:repeat(6,1fr);gap:4mm}
.siatka div{aspect-ratio:1;border:2.5px solid currentColor;border-radius:5mm;display:grid;place-items:center;font-family:Fredoka;font-weight:700;font-size:26pt;background:#fff}
.linie{margin-top:9mm;font-size:13pt}
.linie div{border-bottom:1.5px solid #cbbda9;height:11mm}
/* list */
.list h2{font-size:34pt;color:#c8323c;text-align:center}
.list .lin div{border-bottom:1.5px solid #cbbda9;height:12mm}
.list .podpis{margin-top:8mm;display:flex;justify-content:space-between;font-size:12pt}
.puste .karta p{font-weight:400;color:#8a7a68;font-size:12pt}
.puste .karta .lin{flex:1;background:repeating-linear-gradient(transparent 0 9mm,#d8cbb8 9mm 9.4mm)}
"""


def html():
    s = []
    kol = lambda i: KOLORY[i % 4]
    liczby = "".join(f'<div style="background:{["#f2c14e","#fffaf3","#e98a8f","#9fd3b9"][i%4]}">{i+1}</div>' for i in range(24))
    s.append(f'''<section class="str okl"><div class="snieg"></div>
      <div class="nad">Kalendarz adwentowy do druku</div>
      <h1>Adwent<br><span>razem</span></h1>
      <div class="pod">24 dni wspólnych zabaw, które nie kosztują nic, a zostają w pamięci na lata</div>
      <div class="liczby">{liczby}</div>
      <div class="stopka">Dla dzieci 3–10 lat i ich dorosłych · do użytku domowego</div></section>''')
    s.append('''<section class="str instr"><div class="snieg"></div><div style="position:relative">
      <h2>Jak to działa?</h2>
      <ol>
        <li>Wydrukuj strony z kartami (zwykła drukarka, papier A4, najlepiej grubszy).</li>
        <li>Wytnij 24 karty po przerywanych liniach.</li>
        <li>Złóż każdą kartę na pół albo zwiń w rulonik i schowaj: do kopertek, woreczków, pudełka po zapałkach,
            skarpetek na sznurku albo pod numerkami w słoiku.</li>
        <li>Codziennie od 1 do 24 grudnia dziecko losuje kartę z danym numerem i robicie zadanie razem.</li>
        <li>Po każdym dniu pokoloruj pole na <b>Mapie Adwentu</b>.</li>
      </ol>
      <div class="ramka"><h3>Dla rodzica</h3>
        Zadania są ułożone pod grudzień: 6 grudnia to Mikołajki, 21 grudnia najkrótszy dzień roku, a 24 grudnia Wigilia.
        Większość zajmuje 15–30 minut i nie wymaga zakupów. Masz gorszy dzień? Zamień karty miejscami.
        Na końcu są puste karty na własne pomysły oraz szablon listu do Świętego Mikołaja.
      </div></div></section>''')
    for strona in range(4):
        karty = []
        for j in range(6):
            i = strona * 6 + j
            karty.append(f'''<div class="karta"><div class="nr" style="background:{kol(i)}">{i+1}</div>
              <div class="dz">{i+1} grudnia</div><p>{ZADANIA[i]}</p>
              <div class="ok"><i></i> zrobione!</div></div>''')
        s.append(f'<section class="str" style="padding:10mm"><div class="nozyczki">✂ wytnij po liniach</div>'
                 f'<div class="karty">{"".join(karty)}</div></section>')
    pola = "".join(f'<div style="color:{kol(i)}">{i+1}</div>' for i in range(24))
    s.append(f'''<section class="str mapa"><div class="snieg"></div><div style="position:relative">
      <h2>Mapa Adwentu</h2><p class="opis">Po każdym zadaniu pokoloruj pole. Ile uda się zebrać do Wigilii?</p>
      <div class="siatka">{pola}</div>
      <div class="linie"><b>Najfajniejszy dzień był…</b><div></div><div></div><b style="display:block;margin-top:6mm">Bo…</b><div></div><div></div></div>
      </div></section>''')
    puste = "".join('<div class="karta"><div class="nr" style="background:#cbbda9">?</div><p>Nasz własny pomysł:</p><div class="lin"></div></div>' for _ in range(6))
    s.append(f'<section class="str puste" style="padding:10mm"><div class="nozyczki">✂ karty na własne pomysły</div><div class="karty">{puste}</div></section>')
    s.append('''<section class="str list"><div class="snieg"></div><div style="position:relative">
      <h2>Kochany Święty Mikołaju!</h2>
      <p style="text-align:center;font-size:13pt">W tym roku byłem/byłam grzeczny/grzeczna, bo…</p>
      <div class="lin"><div></div><div></div><div></div></div>
      <p style="font-size:13pt;margin-top:8mm">Najbardziej marzę o…</p>
      <div class="lin"><div></div><div></div><div></div><div></div></div>
      <p style="font-size:13pt;margin-top:8mm">A dla kogoś bliskiego chciał(a)bym…</p>
      <div class="lin"><div></div><div></div></div>
      <div class="podpis"><span>Podpis: ______________________</span><span>Data: ___________</span></div>
      </div></section>''')
    return f"<!doctype html><html lang=pl><head><meta charset=utf-8><style>{CSS}</style></head><body>{''.join(s)}</body></html>"


def main():
    src = K / "_render.html"
    src.write_text(html(), encoding="utf-8")
    js = f"""
const {{chromium}} = require('playwright');
(async () => {{
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://{src}'); await p.evaluate(() => document.fonts.ready);
  await p.pdf({{path: '{K/"adwent_razem.pdf"}', format: 'A4', printBackground: true, preferCSSPageSize: true}});
  await p.setViewportSize({{width: 794, height: 1123}});
  for (const [n, y] of [['okladka', 0], ['podglad_karty', 1123*2], ['podglad_mapa', 1123*6]]) {{
    await p.screenshot({{path: '{K}/' + n + '.png', fullPage: true, clip: {{x: 0, y, width: 794, height: 1123}}}});
  }}
  await b.close();
}})();"""
    subprocess.run(["node", "-e", js], check=True)
    src.unlink()
    print("adwent_razem.pdf gotowy")


if __name__ == "__main__":
    main()
