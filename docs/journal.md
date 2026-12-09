# Arbeitsjournal

Laufendes Protokoll für den Miro-Beitrag. Gepflegt vom Agent `doku-miro`.

## 2026-12-09 · Schnellstart
- Entstanden: Repository geklont, .gitignore, README (Problem), Commit «Projekt eingerichtet».
- Auftrag: Setup-Prompt mit Arbeitsregeln (jeden Befehl erklären, vor Push fragen, keine Secrets).
- + Agent prüft `git diff --staged` vor dem Commit: man sieht genau, was hochgeht.
- – Repository war auf GitHub bereits öffentlich angelegt (Skript empfiehlt privat); bewusst öffentlich belassen.

## 2026-12-09 · Agent-Setup
- Entstanden: AGENTS.md, CLAUDE.md (@AGENTS.md), Hilfs-Agents `reviewer` (nur lesen) und `doku-miro` (nur Journal/Miro).
- Entscheid: bewusst nur 2 Hilfs-Agents mit getrennten Rechten statt Multi-Agent-System (Skript Kap. 1: «Single Agent vor Multi-Agent»).
- – Miro-Connector hatte keinen Zugriff aufs Kursboard → Beitrag wird in eigenem Board gebaut und von Hand hinüberkopiert.

## 2026-12-09 · Kapitel 1–4 (Doku vor dem Build)
- Entstanden: docs/architecture.md, docs/build-brief.md, docs/risks.md, evals/golden-set.md (direkt auf main).
- Entscheid: Workflow mit einem KI-Schritt statt Agent; Schutz vor Injection und sensiblen Anfragen deterministisch vor dem KI-Schritt.
- Auftrag: «Halte vor dem Build Problem, Nutzer:innen, Kernablauf, 3 testbare Anforderungen, Definition of Done und Out of Scope fest.»
- + Given–When–Then machte aus vagen Wünschen 5 prüfbare Anforderungen, die direkt zu Golden-Set-Fällen wurden.
- Offene Frage: Wie zuverlässig ist eine Regel-Erkennung für sensible Anfragen im Vergleich zu einem Modell?
