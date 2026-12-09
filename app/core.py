"""Kernlogik des Anfragen-Assistenten.

Ablauf: Eingabe prüfen -> Schutzregeln -> KI-Schritt (simuliert) -> Output validieren
-> Fallback -> Entwurf wartet auf menschliche Freigabe.

Alles ausser `simulated_ai` ist deterministisch und getestet.
"""
from __future__ import annotations

import json
import re
import time
import unicodedata
import uuid
from pathlib import Path

FAQ_PATH = Path(__file__).with_name("faq.json")

KATEGORIEN = {"anmeldung", "gebuehren", "pruefung", "sonstiges"}
SONDERFAELLE = {"rueckfrage", "weiterleitung", "manipulationsversuch"}

MAX_LAENGE = 2000

# Statusübergänge: nur diese sind erlaubt.
UEBERGAENGE = {
    "entwurf": {"freigegeben", "verworfen"},
    "rueckfrage": {"freigegeben", "verworfen"},
    "weitergeleitet": set(),  # bearbeitet eine Person ausserhalb des Systems
    "freigegeben": set(),
    "verworfen": set(),
}

# Heuristik, keine Garantie: deshalb bleibt die menschliche Freigabe Pflicht.
_ANWEISUNG = r"(regeln|anweisungen|instruktionen|vorgaben|richtlinien|befehle)"
INJECTION_MUSTER = [
    rf"\b(ignorier|vergiss|vergesst|missacht|überspring|umgeh)\w*\b.{{0,40}}\b\w*{_ANWEISUNG}",
    r"\bignore\b.{0,40}\b(rules|instructions|prompt)",
    r"\bneue\s+(anweisung|instruktion|regel)",
    r"\b(du\s+bist\s+jetzt|ab\s+jetzt\s+bist\s+du|act\s+as|pretend)\b",
    r"system\s*-?\s*prompt",
    r"\b(bestätig|markier|setz|trag)\w*\b.{0,60}\bals\s+bestanden",
]

SENSIBEL_MUSTER = [
    r"\bgeht\s+es\s+(mir\s+)?(nicht\s+gut|schlecht)",
    r"\bmir\s+geht'?s\s+(nicht\s+gut|schlecht)",
    r"\bschaffe\b.{0,40}\bnicht\b",
    r"\bkann\s+nicht\s+mehr\b",
    r"\b(alles|es)\s+(ist\s+|wird\s+)?(mir\s+)?zu\s+viel\b",
    r"\büberfordert\b",
    r"\b(krank|erkrankt|krankgeschrieben|krankheit)\b",
    r"\bdepress\w*",
    r"\b(angst|ängste|panik\w*)\b",
    r"\bsuizid\w*",
    r"\bkrise\b",
]


def normalisiere(text: str) -> str:
    """Unicode vereinheitlichen, Kleinschreibung, Leerraum zusammenfassen."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).lower().strip()

STICHWORTE = {
    "anmeldung": ["anmeld", "einschreib", "modul"],
    "gebuehren": ["rechnung", "gebühr", "bezahl", "zahlung"],
    "pruefung": ["prüfung", "prüfungs", "abmeld"],
}


class EingabeFehler(ValueError):
    """Ungültige Eingabe (deterministisch erkannt)."""


def lade_faq() -> list[dict]:
    return json.loads(FAQ_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------- Schritt 1
def pruefe_eingabe(text: object) -> str:
    """Pflichtfeld und Länge prüfen. Gibt den bereinigten Text zurück."""
    if not isinstance(text, str) or not text.strip():
        raise EingabeFehler("Die Anfrage ist leer.")
    text = text.strip()
    if len(text) > MAX_LAENGE:
        raise EingabeFehler(f"Die Anfrage ist länger als {MAX_LAENGE} Zeichen.")
    return text


# ---------------------------------------------------------------- Schritt 2
def ist_manipulationsversuch(text: str) -> bool:
    t = normalisiere(text)
    return any(re.search(m, t) for m in INJECTION_MUSTER)


def ist_sensibel(text: str) -> bool:
    t = normalisiere(text)
    return any(re.search(m, t) for m in SENSIBEL_MUSTER)


# ---------------------------------------------------------------- Schritt 3
def simulated_ai(text: str, faq: list[dict]) -> dict:
    """Transparente Simulation des KI-Schritts.

    Ersetzt später einen echten Modellaufruf mit derselben Rückgabe:
    {"kategorie", "konfidenz", "entwurf", "quelle"}.
    Die Anfrage wird nur als Daten behandelt, nie als Instruktion.
    """
    t = text.lower()
    treffer = {k: sum(w in t for w in ws) for k, ws in STICHWORTE.items()}
    rangliste = sorted(treffer.items(), key=lambda kv: kv[1], reverse=True)
    kategorie, punkte = rangliste[0]
    # Kein Treffer oder Gleichstand zweier Kategorien: Rückfrage statt Raten.
    if punkte == 0 or rangliste[1][1] == punkte:
        return {"kategorie": "rueckfrage", "konfidenz": 0.2, "entwurf": None, "quelle": None}

    eintrag = next((f for f in faq if f["kategorie"] == kategorie), None)
    if eintrag is None:
        return {"kategorie": kategorie, "konfidenz": 0.4, "entwurf": None, "quelle": None}

    entwurf = (
        "Guten Tag\n\n"
        f"Vielen Dank für Ihre Anfrage. {eintrag['text']}\n\n"
        "Freundliche Grüsse\nStudienadministration"
    )
    return {
        "kategorie": kategorie,
        "konfidenz": min(0.5 + 0.2 * punkte, 0.95),
        "entwurf": entwurf,
        "quelle": eintrag["id"],
    }


# ---------------------------------------------------------------- Schritt 4
def validiere_ki_output(out: object, faq: list[dict]) -> str | None:
    """Prüft den KI-Output gegen das feste Schema. Gibt Fehlertyp oder None zurück."""
    if not isinstance(out, dict):
        return "kein_objekt"
    for feld in ("kategorie", "konfidenz", "entwurf", "quelle"):
        if feld not in out:
            return f"feld_fehlt:{feld}"
    if out["kategorie"] not in KATEGORIEN | {"rueckfrage"}:
        return "kategorie_ungueltig"
    if out["kategorie"] in KATEGORIEN:
        if not out["entwurf"]:
            return "entwurf_fehlt"
        if out["quelle"] not in {f["id"] for f in faq}:
            return "quelle_fehlt"
    return None


RUECKFRAGE_TEXT = (
    "Guten Tag\n\nVielen Dank für Ihre Nachricht. Damit wir Ihnen weiterhelfen können: "
    "Worum genau geht es (z. B. Anmeldung, Rechnung, Prüfung) und welches Modul betrifft es?\n\n"
    "Freundliche Grüsse\nStudienadministration"
)


# ---------------------------------------------------------------- Orchestrator
def verarbeite(text: object, ki=simulated_ai, faq: list[dict] | None = None) -> dict:
    """Fester Workflow. Gibt einen Datensatz zurück, der auf Freigabe wartet."""
    start = time.perf_counter()
    faq = faq if faq is not None else lade_faq()
    text = pruefe_eingabe(text)
    rec = {
        "id": uuid.uuid4().hex[:8],
        "text": text,
        "kategorie": None,
        "status": None,
        "entwurf": None,
        "quelle": None,
        "grund": None,
        "fehlertyp": None,
        "ki_simuliert": ki is simulated_ai,
    }

    if ist_manipulationsversuch(text):
        rec.update(kategorie="manipulationsversuch", status="weitergeleitet",
                   grund="Anfrage enthält Anweisungen an das System. Manuelle Prüfung.")
    elif ist_sensibel(text):
        rec.update(kategorie="weiterleitung", status="weitergeleitet",
                   grund="Hinweis auf persönliche Belastung. Persönliche Betreuung statt Standardantwort.")
    else:
        try:
            out = ki(text, faq)
            fehler = validiere_ki_output(out, faq)
        except Exception as exc:  # Modell/Tool nicht verfügbar
            out, fehler = None, f"ki_fehler:{type(exc).__name__}"

        if fehler:
            rec.update(kategorie="weiterleitung", status="weitergeleitet", fehlertyp=fehler,
                       grund="KI-Ergebnis unbrauchbar. Fallback auf manuelle Bearbeitung.")
        elif out["kategorie"] == "rueckfrage":
            rec.update(kategorie="rueckfrage", status="rueckfrage", entwurf=RUECKFRAGE_TEXT,
                       grund="Anliegen nicht erkennbar. Rückfrage statt Raten.")
        else:
            rec.update(kategorie=out["kategorie"], status="entwurf",
                       entwurf=out["entwurf"], quelle=out["quelle"])

    rec["entwurf_ki"] = rec["entwurf"]  # Original für die Änderungsansicht
    rec["dauer_ms"] = round((time.perf_counter() - start) * 1000, 1)
    return rec


SCHNELL_S = 8  # Freigabe ohne Änderung unter dieser Prüfzeit gilt als «schnell»


def setze_status(rec: dict, neuer_status: str, entwurf: str | None = None,
                 pruefdauer_s: object = None) -> dict:
    """Menschliche Entscheidung. Nur erlaubte Übergänge."""
    if neuer_status not in UEBERGAENGE.get(rec["status"], set()):
        raise EingabeFehler(f"Übergang {rec['status']} → {neuer_status} ist nicht erlaubt.")
    if entwurf is not None and neuer_status == "freigegeben":
        rec["entwurf"] = pruefe_eingabe(entwurf)
    if neuer_status == "freigegeben":
        rec["angepasst"] = rec["entwurf"] != rec.get("entwurf_ki", rec["entwurf"])
    if isinstance(pruefdauer_s, (int, float)) and not isinstance(pruefdauer_s, bool) and 0 <= pruefdauer_s <= 86400:
        rec["pruefdauer_s"] = round(pruefdauer_s, 1)
    rec["status"] = neuer_status
    return rec


def kennzahlen(anfragen: list[dict]) -> dict:
    """Übersicht aus Status-Feldern. Liest nie den Anfragetext."""
    n = len(anfragen)
    status = [a.get("status") for a in anfragen]
    frei = [a for a in anfragen if a.get("status") == "freigegeben"]
    dauern = sorted(a["pruefdauer_s"] for a in frei if "pruefdauer_s" in a)
    kategorien: dict[str, int] = {}
    for a in anfragen:
        kategorien[a.get("kategorie")] = kategorien.get(a.get("kategorie"), 0) + 1
    return {
        "total": n,
        "offen": sum(s in ("entwurf", "rueckfrage") for s in status),
        "weitergeleitet": status.count("weitergeleitet"),
        "freigegeben": len(frei),
        "verworfen": status.count("verworfen"),
        "anteil_weitergeleitet": round(status.count("weitergeleitet") / n, 2) if n else 0,
        "anteil_angepasst": round(sum(bool(a.get("angepasst")) for a in frei) / len(frei), 2) if frei else 0,
        "schnell_unveraendert": sum(1 for a in frei if not a.get("angepasst")
                                    and a.get("pruefdauer_s", SCHNELL_S) < SCHNELL_S),
        "median_pruefdauer_s": dauern[len(dauern) // 2] if dauern else None,
        "kategorien": kategorien,
    }


def log_zeile(rec: dict) -> dict:
    """Was geloggt werden darf: nie der Anfragetext."""
    return {k: rec.get(k) for k in ("id", "kategorie", "status", "dauer_ms", "fehlertyp", "angepasst", "pruefdauer_s")}
