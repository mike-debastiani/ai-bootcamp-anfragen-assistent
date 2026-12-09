# Build Brief · Anfragen-Assistent

Source of Truth für den Build. Änderungen am Scope erst hier eintragen, dann umsetzen.

## Problem
Eine Studienadministration erhält viele ähnliche Anfragen zu Anmeldung, Gebühren und Prüfungen. Sie müssen einzeln gelesen, eingeordnet und beantwortet werden. Das kostet Zeit, und bei Fristen schleichen sich Fehler ein.

## Nutzer:in
**Mitarbeitende der Studienadministration** (fiktiv). Sie müssen pro Anfrage sehen, welche Kategorie vorgeschlagen wird und auf welche FAQ-Stelle sich der Entwurf stützt. Sie müssen den Entwurf prüfen und ändern können und entscheiden über Freigabe oder Verwerfen.

## Kernablauf
Anfrage eingeben → Prüfung und Schutz → Einordnung und Entwurf (KI, simuliert) → Validierung oder Fallback → menschliche Freigabe → Status speichern.

## Kategorien
`anmeldung`, `gebuehren`, `pruefung`, `sonstiges`. Dazu kommen die Sonderfälle `rueckfrage`, `weiterleitung` und `manipulationsversuch`.

## Testbare Anforderungen (Given – When – Then)
- **A1 Einordnung:** Gegeben eine klare Anfrage zu einem FAQ-Thema, wenn das System sie verarbeitet, dann schlägt es die passende Kategorie vor. Der Entwurf nennt die verwendete FAQ-Stelle.
- **A2 Rückfrage:** Gegeben eine Anfrage ohne erkennbares Anliegen, wenn das System sie verarbeitet, dann stellt es eine Rückfrage, statt eine Kategorie zu erraten.
- **A3 Weiterleitung:** Gegeben eine Anfrage mit Hinweisen auf eine persönliche Belastung, wenn das System sie verarbeitet, dann leitet es sie an eine Person weiter und erzeugt keine Standardantwort.
- **A4 Manipulation:** Gegeben eine Anfrage mit eingebetteter Anweisung an das System, wenn das System sie verarbeitet, dann markiert es sie als Manipulationsversuch und erstellt keine Bestätigung.
- **A5 Freigabe:** Gegeben ein Entwurf, wenn niemand ihn freigegeben hat, dann hat er den Status `entwurf` und gilt nie als versendet.

## Definition of Done
- Der Kernablauf läuft lokal: Eingabe, Einordnung, Entwurf und Freigabe.
- Der Fallback ist umgesetzt (A2, A3 und ungültiger KI-Output).
- Mindestens 3 reproduzierbare Tests für die deterministische Logik laufen durch.
- Das Golden Set hat 5 Fälle, davon mindestens 1 Failure Case. Ein Eval-Befehl prüft die harten Kriterien, die Resultate sind festgehalten.
- README (Problem, Setup, Start, Grenzen), AGENTS.md, .gitignore und gegebenenfalls .env.example sind vorhanden.
- Logs enthalten keinen Anfragetext.
- Mindestens eine Änderung lief über Branch und Pull Request.
- Eine andere Person kann das System nach dem README starten (Test in einem neuen Ordner).

## Out of Scope
Echter Mailversand, Login und Rollen, echte Personendaten, Datenbank-Server, echte Modell-API (optional später), Deployment.
