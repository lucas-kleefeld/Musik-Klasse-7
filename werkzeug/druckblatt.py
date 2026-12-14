"""Druckfassung der Aufgabenseiten: ein gestaltetes Arbeitsblatt auf genau einer A4-Seite.

Wird am Ende von bauen.py aufgerufen (druckblatt.alle()). Für jede Seite in einem Ordner
„aufgaben“ wird ergänzt:
  * ein Kopf nur für den Druck (Fach, Reihe, Titel, Symbol, Name/Klasse/Datum)
  * ein Kasten „Das Wichtigste“ mit dem Merksatz aus dem passenden Lerntext bzw. Kapitel
    und den wichtigsten Fachbegriffen
  * assets/druckblatt.js, das vor dem Drucken die Größe so anpasst, dass alles auf eine Seite passt
Auf dem Bildschirm ändert sich nichts.
"""
import glob
import html
import os
import re

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKE = "<!--druckblatt-->"


def _div_ab(text, start):
    """Gibt den vollständigen <div …>…</div>-Block ab Position start zurück."""
    tiefe, i = 0, start
    for m in re.finditer(r"<div\b|</div>", text[start:]):
        if m.group(0) == "</div>":
            tiefe -= 1
            if tiefe == 0:
                return text[start:start + m.end()]
        else:
            tiefe += 1
    return ""


def _merke(quelle):
    m = re.search(r'<div class="merke[^"]*">', quelle)
    if not m:
        return ""
    block = _div_ab(quelle, m.start())
    innen = re.sub(r'^<div[^>]*>', "", block)[:-6].strip()
    innen = re.sub(r"^<strong>[^<]*</strong>\s*", "", innen)          # Überschrift „Merke“ entfernen
    innen = re.sub(r"<(svg|figure)\b.*?</\1>", "", innen, flags=re.S)
    return innen.strip()


def _begriffe(quelle, anzahl=10):
    gesehen = []
    for b in re.findall(r'<span class="fachwort">(.*?)</span>', quelle, flags=re.S):
        b = re.sub(r"<[^>]+>", "", b).strip()
        b = b[:1].upper() + b[1:]
        if b and b.lower() not in [g.lower() for g in gesehen] and len(b) < 40:
            gesehen.append(b)
    return gesehen[:anzahl]


def _text(muster, quelle, standard=""):
    m = re.search(muster, quelle, flags=re.S)
    return re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else standard


def blatt(pfad):
    seite = open(pfad, encoding="utf-8").read()
    if MARKE in seite:
        return False
    ordner = os.path.dirname(pfad)
    name = os.path.basename(pfad)
    quelle = ""
    for unter in ("lerntexte", "kapitel"):
        q = os.path.join(os.path.dirname(ordner), unter, name)
        if os.path.exists(q):
            quelle = open(q, encoding="utf-8").read()
            break

    fach = _text(r'<a class="marke"[^>]*>(.*?)</a>', seite)
    krumen = re.findall(r'<ol class="pfad">(.*?)</ol>', seite, flags=re.S)
    reihe = ""
    if krumen:
        teile = [re.sub(r"<[^>]+>", "", t).strip() for t in re.findall(r"<li[^>]*>(.*?)</li>", krumen[0], flags=re.S)]
        reihe = teile[0] if teile else ""
    titel = _text(r"<h1>(.*?)</h1>", seite)
    titel = re.sub(r"^Aufgaben:\s*", "", titel)
    symbol = ""
    m = re.search(r'<div class="uebung-kopf">\s*(<svg.*?</svg>)', seite, flags=re.S)
    if m:
        symbol = m.group(1)

    merke = _merke(quelle)
    begriffe = _begriffe(quelle)
    wissen = ""
    if merke or begriffe:
        b_html = ""
        if begriffe:
            b_html = ('<div class="db-begriffe"><strong>Fachbegriffe</strong><ul>'
                      + "".join(f"<li>{html.escape(b)}</li>" for b in begriffe) + "</ul></div>")
        m_html = f'<div class="db-merke"><strong>Das Wichtigste</strong>{merke}</div>' if merke else ""
        wissen = f'<section class="db-wissen db-nur-druck{" mit-begriffe" if begriffe else ""}">{m_html}{b_html}</section>'

    kopf = f"""{MARKE}
<header class="db-kopf db-nur-druck">
  <div class="db-symbol">{symbol}</div>
  <div class="db-titel"><span class="db-reihe">{html.escape(fach)}{" · " + html.escape(reihe) if reihe else ""} · Arbeitsblatt</span>
  <span class="db-h">{html.escape(titel)}</span></div>
  <div class="db-name"><span>Name: <i></i></span><span>Klasse: <i class="kurz"></i> Datum: <i class="kurz"></i></span></div>
</header>
{wissen}
<p class="db-auftrag db-nur-druck">Bearbeite die Aufgaben. Nutze den Lerntext und den Kasten „Das Wichtigste“.</p>"""
    if "../kapitel/" in seite:
        kopf = kopf.replace("Nutze den Lerntext", "Nutze das Kapitel")

    seite = re.sub(r'<article class="([^"]*)">', lambda m: f'<article class="{m.group(1)} druckblatt">' + kopf, seite, count=1)
    seite = seite.replace('onclick="window.print()"', 'onclick="window.druckblattDrucken ? druckblattDrucken() : window.print()"')
    tiefe = os.path.relpath(pfad, WURZEL).count(os.sep)
    seite = seite.replace("</body>", f'<script src="{"../" * tiefe}assets/druckblatt.js" defer></script>\n</body>', 1)
    open(pfad, "w", encoding="utf-8").write(seite)
    return True


def alle():
    n = 0
    for pfad in glob.glob(os.path.join(WURZEL, "**", "aufgaben", "*.html"), recursive=True):
        if blatt(pfad):
            n += 1
    return n


if __name__ == "__main__":
    print(alle(), "Arbeitsblätter vorbereitet")
