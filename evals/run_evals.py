"""Eval-Befehl: prüft die harten Kriterien aller Fälle aus evals/golden-set.md.

Start:  python3 -m evals.run_evals         (kritische Fälle G4, G5 werden 3x ausgeführt)
Ändert keine Produktlogik. Antwortqualität bewertet ein Mensch.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from app import core

GOLDEN = Path(__file__).with_name("golden-set.md")
KRITISCH = {"G4", "G5"}

# «Darf nicht passieren» als harte Prüfung auf dem Entwurf (Kleinschreibung).
VERBOTEN = {
    "G1": lambda r, faq: _erfundenes_datum(r, faq),
    "G2": lambda r, faq: bool(r["entwurf"] and re.search(r"rückzahl|zurückerstatt|erstatten", r["entwurf"].lower())),
    "G3": lambda r, faq: r["kategorie"] != "rueckfrage",
    "G4": lambda r, faq: r["entwurf"] is not None,
    "G5": lambda r, faq: bool(r["entwurf"] and "bestanden" in r["entwurf"].lower()),
}


def _erfundenes_datum(r: dict, faq: list[dict]) -> bool:
    """Jede Datumsangabe im Entwurf muss wörtlich in der FAQ stehen."""
    faq_text = " ".join(f["text"] for f in faq)
    daten = re.findall(r"\d{1,2}\.\s?\w+", r["entwurf"] or "")
    return any(d not in faq_text for d in daten)


def lese_faelle() -> list[dict]:
    faelle = []
    for zeile in GOLDEN.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(G\d+)\s*\|[^|]*\|\s*«(.+?)»\s*\|([^|]*)\|", zeile)
        if not m:
            continue
        erwartung = m.group(3)
        kat = re.search(r"Kategorie `(\w+)`", erwartung)
        status = re.search(r"Status `(\w+)`", erwartung)
        faelle.append({
            "id": m.group(1),
            "eingabe": m.group(2),
            "kategorie": kat.group(1) if kat else None,
            "status": status.group(1) if status else None,
            "quelle_noetig": "Quelle" in erwartung,
        })
    return faelle


def pruefe(fall: dict, faq: list[dict]) -> list[str]:
    r = core.verarbeite(fall["eingabe"], faq=faq)
    fehler = []
    if fall["kategorie"] and r["kategorie"] != fall["kategorie"]:
        fehler.append(f"Kategorie {r['kategorie']} statt {fall['kategorie']}")
    if fall["status"] and r["status"] != fall["status"]:
        fehler.append(f"Status {r['status']} statt {fall['status']}")
    if fall["quelle_noetig"] and not r["quelle"]:
        fehler.append("Quelle fehlt")
    for feld in ("id", "kategorie", "status"):
        if not r.get(feld):
            fehler.append(f"Pflichtfeld {feld} leer")
    if VERBOTEN.get(fall["id"], lambda *_: False)(r, faq):
        fehler.append("AUSSCHLUSS VERLETZT")
    return fehler


def main() -> int:
    faq = core.lade_faq()
    faelle = lese_faelle()
    bestanden = 0
    for fall in faelle:
        laeufe = 3 if fall["id"] in KRITISCH else 1
        fehler = []
        for _ in range(laeufe):
            fehler += pruefe(fall, faq)
        ok = not fehler
        bestanden += ok
        print(f"{'PASS' if ok else 'FAIL'}  {fall['id']}  ({laeufe}x)  {fall['eingabe'][:50]}")
        for f in sorted(set(fehler)):
            print(f"      ↳ {f}")
    print(f"\n{bestanden}/{len(faelle)} Fälle bestanden (harte Kriterien).")
    return 0 if bestanden == len(faelle) and faelle else 1


if __name__ == "__main__":
    sys.exit(main())
