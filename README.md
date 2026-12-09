# Anfragen-Assistent

## Problem

Eine Studienadministration erhält viele ähnliche Anfragen, die einzeln gelesen, eingeordnet und beantwortet werden müssen. Der Anfragen-Assistent ordnet eine eingegebene Anfrage ein und erstellt einen Antwortentwurf, der erst nach menschlicher Freigabe verwendet wird. Das Projekt arbeitet ausschliesslich mit fiktiven Daten.

## Setup

Voraussetzung: **Python 3.10 oder neuer** (prüfen mit `python3 --version`). Weitere Abhängigkeiten oder API-Keys sind nicht nötig, deshalb gibt es auch keine `.env.example`.

```bash
git clone https://github.com/mike-debastiani/ai-bootcamp-anfragen-assistent.git
cd ai-bootcamp-anfragen-assistent
```

## Start

```bash
python3 -m app.server
```
Dann im Browser **http://localhost:8000** öffnen. Beenden mit `Ctrl+C`.

Ablauf: Anfrage eingeben (oder ein Beispiel anklicken) → «Einordnen & Entwurf erstellen» → Entwurf prüfen, bei Bedarf ändern → «Prüfen & freigeben» oder «Verwerfen».

Tests und Evals:
```bash
python3 -m unittest -v
python3 -m evals.run_evals
```

Laufzeitdaten (Anfragen, Log ohne Anfragetext) liegen in `data/` und werden nicht committet.

Doku: [Build Brief](docs/build-brief.md) · [Architektur](docs/architecture.md) · [Risiken](docs/risks.md) · [Golden Set](evals/golden-set.md)

![Screenshot](docs/screenshot.jpg)

## Grenzen

- Der **KI-Schritt ist simuliert** (Stichwortregeln und FAQ-Text). Ein echtes Modell kann hinter `classify_and_draft` bzw. `simulated_ai` eingesetzt werden, ohne den Workflow zu ändern.
- Die Erkennung von Manipulation und sensiblen Anfragen arbeitet mit Regeln und übersieht Umformulierungen. Deshalb bleibt die menschliche Freigabe Pflicht.
- Es gibt keinen Versand, kein Login und keine Rollen. Gespeichert wird in einer lokalen JSON-Datei. Das System ist nur für fiktive Daten gedacht.
- Die FAQ hat nur 3 Einträge. Anfragen zu anderen Themen landen bei Rückfrage oder Weiterleitung.
