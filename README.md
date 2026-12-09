# Anfragen-Assistent

Ein Prüf-Werkzeug für eine Studienadministration: Der Assistent ordnet eingehende Anfragen ein und schreibt einen Antwortentwurf. Ein Mensch prüft, passt an und gibt frei. Nichts wird automatisch versendet.

![Anfragen-Assistent: Entwurf prüfen und anpassen](docs/screenshot.jpg)

> Selbststudium KI-Innovationsbootcamp · Track C (Architektur, Agenten & produktionsnaher Build) · Mike De Bastiani
> Alle Daten sind fiktiv, der KI-Schritt ist simuliert.

---

## Problem

Eine Studienadministration erhält viele ähnliche Anfragen zu Fristen, Gebühren und Prüfungen. Jede muss gelesen, eingeordnet und beantwortet werden. Heikle Anfragen, etwa von Studierenden in einer Krise oder mit Manipulationsversuchen, dürfen dabei nicht automatisch beantwortet werden.

Der Anfragen-Assistent nimmt die Routinearbeit ab. Die Entscheidung bleibt beim Menschen.

## Funktionen

| | |
|---|---|
| **Einordnen & Entwurf** | Kategorie (Anmeldung, Gebühren, Prüfung) erkennen und einen Entwurf aus der FAQ schreiben, mit sichtbarer Quelle. |
| **Schutzregeln vor der KI** | Manipulationsversuche und Anzeichen persönlicher Belastung werden erkannt, bevor die KI etwas sieht. Solche Anfragen gehen ohne Entwurf an eine Person. |
| **Rückfrage statt Raten** | Bei unklaren Anfragen schlägt der Assistent eine Rückfrage vor. |
| **Bewusste Freigabe** | Änderungen am KI-Entwurf werden wortweise markiert. Wer einen Entwurf unverändert in wenigen Sekunden freigibt, wird einmal nachgefragt. |
| **Übersicht** | Offene Anfragen, Anteil weitergeleitet, Anteil angepasster Entwürfe, Median-Prüfzeit, Verteilung nach Kategorie. Berechnet nur aus Status-Feldern, nie aus dem Anfragetext. |

<table>
  <tr>
    <td width="50%"><img src="docs/screenshot-nachfrage.jpg" alt="Nachfrage bei Schnell-Freigabe"></td>
    <td width="50%"><img src="docs/screenshot-weitergeleitet.jpg" alt="Manipulationsversuch weitergeleitet"></td>
  </tr>
  <tr>
    <td><b>Bewusste Freigabe:</b> unverändert nach 2 Sekunden freigegeben, das System fragt einmal nach.</td>
    <td><b>Schutzregel:</b> Manipulationsversuch erkannt, kein Entwurf, Weiterleitung an eine Person.</td>
  </tr>
</table>

## Setup

Voraussetzung: **Python 3.10 oder neuer** (`python3 --version`). Es gibt keine weiteren Abhängigkeiten und keine API-Keys, deshalb auch keine `.env`.

```bash
git clone https://github.com/mike-debastiani/ai-bootcamp-anfragen-assistent.git
cd ai-bootcamp-anfragen-assistent
```

## Start

```bash
python3 -m app.server
```

Dann **http://localhost:8000** öffnen. Beenden mit `Ctrl+C`.

1. Links unter «Neue Anfrage» einen Text einfügen oder ein Beispiel anklicken, dann «Entwurf erstellen» (⌘ ↵).
2. In der Mitte den Entwurf prüfen und bei Bedarf anpassen.
3. Unten rechts «Freigeben» oder «Verwerfen».

Laufzeitdaten (Anfragen und ein Log ohne Anfragetext) liegen in `data/` und werden nicht committet.

## Tests & Evals

```bash
python3 -m unittest -v        # 19 Tests: Kernlogik und Server
python3 -m evals.run_evals    # Golden Set: 5 Fälle inkl. Failure Case
```

## Architektur

Ein Workflow mit einem KI-Schritt, kein autonomer Agent:

```
Eingabe → Schutzregeln → KI-Schritt (simuliert) → Schema-Prüfung / Fallback → menschliche Freigabe → Speicherung
```

- **Least Privilege:** Das System kann nichts versenden und nichts löschen. Die FAQ wird nur gelesen.
- **Austauschbarer KI-Schritt:** `simulated_ai` in `app/core.py` kann durch ein echtes Modell mit gleicher Rückgabe ersetzt werden.
- **Logs ohne Inhalt:** Protokolliert werden nur ID, Kategorie, Status, Dauer, Fehlertyp, «angepasst» und Prüfzeit.

```
app/
  core.py         Schutzregeln, KI-Schritt, Validierung, Status, Kennzahlen
  server.py       HTTP-Server und API (nur Standardbibliothek)
  faq.json        fiktive Wissensbasis
  static/         Web-Oberfläche
tests/            Unit- und Server-Tests
evals/            Golden Set und Eval-Runner
docs/             Build Brief, Architektur, Risiken, Journal
.claude/agents/   Hilfs-Agents (Reviewer, Doku)
AGENTS.md         Regeln für KI-Agents im Repository
```

**Dokumentation:** [Build Brief](docs/build-brief.md) · [Architektur](docs/architecture.md) · [Risiken](docs/risks.md) · [Golden Set](evals/golden-set.md) · [Journal](docs/journal.md)

## Grenzen

- Der **KI-Schritt ist simuliert** (Stichwortregeln und FAQ-Text). Es läuft kein Sprachmodell.
- Die Erkennung von Manipulation und Belastung ist eine **Heuristik**. Sie fängt typische Formulierungen ab, übersieht aber neue Umformulierungen. Deshalb bleibt die menschliche Freigabe Pflicht.
- Kein Versand, kein Login, keine Rollen. Gespeichert wird in einer lokalen JSON-Datei.
- Die FAQ hat nur 3 Einträge. Anfragen zu anderen Themen landen bei Rückfrage oder Weiterleitung.
- Nur für **fiktive Daten** gedacht.
