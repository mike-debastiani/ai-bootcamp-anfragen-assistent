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

## 2026-12-09 · Build (Branch feature/mini-system)
- Entstanden: app/ (Workflow, simulierter KI-Schritt, Web-UI), tests/ (7 Unit-Tests), evals/run_evals.py, README Setup/Start/Grenzen.
- Auftrag: Masterbriefing aus Anhang C. Python-Standardbibliothek, KI-Schritt transparent simuliert, Fallback bei unklarer, sensibler oder ungültiger Antwort.
- Ergebnis: 7/7 Tests grün, Golden Set 5/5 (G4/G5 je 3x), E2E im Browser geprüft: Eingabe → Einordnung → Entwurf → Freigabe.
- + Schutzregeln *vor* dem KI-Schritt: Injection und sensible Anfragen erreichen die KI gar nicht erst.
- + Der Eval-Befehl liest die Fälle direkt aus golden-set.md, die Doku bleibt so die Source of Truth.
- – Die Regel-Erkennung ist leicht zu umgehen (andere Formulierung). Das steht als Grenze im README.
- Offene Frage: Wie bewerte ich Antwortqualität im Team, wenn die KI echt ist und jede Antwort anders ausfällt?

## 2026-12-09 · Review-Loop (PR #1)
- Auftrag an Agent `reviewer` (frische Sitzung, nur lesen): «Prüfe dieses Repository kritisch. Vergleiche es mit build-brief, AGENTS.md und README. Nenne die drei wichtigsten Probleme mit Fundstelle und Verbesserungsvorschlag.»
- Befunde: (1) Belastung wird bei Umformulierung nicht erkannt («Panik vor der Prüfung»), Fehlalarm bei «Krankenkasse»; (2) Injection-Umgehung «Vergiss deine Vorgaben»; (3) Doku nennt eine Funktion, die es nicht gibt, und ein ungültiger Header bricht die Verbindung ab.
- Fix: Wortgrenzen, Normalisierung (NFKC und Leerraum), neue Muster, Rückfrage bei Gleichstand, 6 neue Tests (13 total, inkl. Server-Integrationstest des Freigabepfads).
- + Der Review-Agent fand mit konkreten Probe-Eingaben Lücken, die meine eigenen Tests übersehen hatten (Tests prüften nur «schöne» Fälle).
- – Regex-Erkennung bleibt eine Heuristik. Wichtiger als perfekte Muster ist, dass es kein Versand-Tool gibt und die Freigabe Pflicht ist.

## 2026-12-09 · Merge und Klon-Test
- PR #1 gemergt (Branch gelöscht). Repository frisch in einen leeren Ordner geklont, nur nach README: 13 Tests OK, Golden Set 5/5, Server liefert Entwurf.
- Miro-Entwurf erstellt: miro/beitrag.md.
- Miro: Felder 2–7 im eigenen Frame befüllt und Screenshot hochgeladen. Übertrag ins Kursboard erfolgt manuell (Connector ohne Zugriff).

## 2026-12-09 · UI/UX-Redesign (Branch feature/neues-ui)
- Auftrag: «Löse dich komplett vom bestehenden Design. Simpel, gutes UI, verständlich, hervorragende UX, reduziert ohne Label-Slop» (Stil-Referenz: moderne SaaS-Landingpage mit Serifen-Headline, weichen Verläufen und schwebenden Karten).
- Neu: Composer im Hero (⌘↵), Warteschlange mit Tabs «Zu prüfen / Weitergeleitet / Erledigt», Detailansicht mit editierbarem Entwurf, aufklappbarer FAQ-Quelle, Toast nach Entscheid; die nächste offene Anfrage wird automatisch gewählt.
- Backend minimal ergänzt: GET /api/faq (für die Quellenanzeige) und Zeitstempel. Dazu 1 neuer Test (14 total).
- – Bug beim Testen: Der Fokus verschob den Hero mit `overflow:hidden` seitlich. Fix mit `overflow:clip`. Im Browser geprüft (Desktop und Mobil 375 px).

## 2026-12-09 · Feature-Branch: Bewusste Freigabe & Kennzahlen
- **Prompt:** «Features, die das Tool besser machen» → gewählt: Bewusste Freigabe, Übersicht & Kennzahlen.
- **Ergebnis:** Wortweise Änderungsansicht gegenüber dem KI-Entwurf; Nachfrage, wenn ein Entwurf unverändert in unter 8 s freigegeben wird; Kennzahlen (offen, Anteil weitergeleitet, Anteil angepasst, Median-Prüfzeit, Kategorien) über `/api/kennzahlen`, berechnet nur aus Status-Feldern. Log ergänzt um `angepasst` und `pruefdauer_s`, weiterhin ohne Anfragetext. 19 Tests, Evals 5/5.
- **Learning:** «Human in the loop» ist nur so gut wie die Aufmerksamkeit des Menschen. Die Prüfzeit und der Anteil angepasster Entwürfe machen Routine-Klicks sichtbar.

## 2026-12-09 · Layout auf Arbeitsfluss ausgerichtet
- **Prompt:** «UI-Layout aus Usability-Sicht sinnvoll machen, Key Interactions gut erreichbar, Stats evtl. woanders.»
- **Befund vorher (1440 × 900):** Arbeitsbereich begann erst bei 878 px, «Freigeben» bei 1344 px. Hero und Kennzahlen schoben die Kernaufgabe unter den Bildschirmrand.
- **Ergebnis:** Drei Spalten auf voller Breite: Eingang (neue Anfrage + Warteschlange) links, Prüfen in der Mitte, Übersicht rechts. Aktionsleiste klebt unten und bleibt bei langen Entwürfen sichtbar; «Freigeben» bleibt immer an derselben Stelle, auch bei der Nachfrage. Daneben der Zustand «KI-Entwurf unverändert / Angepasst». Mittlere Breite: Übersicht wandert unter den Arbeitsbereich. Mobil: Warteschlange begrenzt, Antippen springt zum Entwurf.
- **Learning:** Bei einem Prüf-Werkzeug gehört die Entscheidung in den sichtbaren Bereich; Kennzahlen sind Nebeninformation.
