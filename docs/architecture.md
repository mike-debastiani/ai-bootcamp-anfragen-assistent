# Architektur · Anfragen-Assistent

## Muster

**Workflow mit einem KI-Schritt, kein Agent.** Die Schritte und Regeln sind vorab festgelegt. Die KI interpretiert nur freien Text (Einordnung und Entwurf). Sie wählt keine Tools und kann nichts versenden oder löschen.

```
UI (Formular)  →  Orchestrator (fester Ablauf)  →  KI-Schritt (simuliert)
                         │                              │
                         ▼                              ▼
                  Validierung / Fallback  ←──  strukturierter Output (Schema)
                         │
                         ▼
               Freigabe durch Mensch  →  Speicherung (Status, Log ohne Text)
```

## Schritte und Verantwortung

| Schritt | Aufgabe | Ausführung |
|---|---|---|
| Eingabe | Anfrage erfassen, Pflichtfelder und Länge prüfen | Deterministisch |
| Schutz | Manipulationsversuche (Prompt Injection) erkennen und markieren | Deterministisch (Regeln) |
| KI-Schritt | Anfrage einordnen, Antwortentwurf mit Quelle aus der FAQ erstellen | KI (im Mini-System transparent simuliert) |
| Prüfung | Kategorie gegen die erlaubte Liste und Output gegen das Schema validieren | Deterministisch |
| Fallback | Bei unklarer, sensibler oder ungültiger Antwort oder einem Fehler: Rückfrage oder Weiterleitung an eine Person | Deterministisch |
| Freigabe | Entwurf prüfen, ändern, freigeben oder verwerfen | Mensch |
| Speicherung | Status und Ergebnis speichern; Log mit ID, Kategorie, Status, Dauer und Fehlertyp | Deterministisch |

## Ebenen

- **Core:** KI-Schritt hinter einer Schnittstelle `simulated_ai(text, faq) → {kategorie, konfidenz, entwurf, quelle}` in `app/core.py`. Der Orchestrator `verarbeite()` erhält den KI-Schritt als Parameter `ki`. Die Simulation lässt sich später durch eine echte Modell-API ersetzen, ohne den Rest zu ändern.
- **Tools:** Nur lesen: die FAQ-Datei mit fiktiven Fristen und Regeln. Es gibt kein Versand- und kein Lösch-Tool.
- **Logic:** Normalisierung, Validierung, Fallback-Regeln und Statusübergänge `neu → entwurf | rueckfrage | weitergeleitet → freigegeben | verworfen`.
- **Data/State:** Lokale JSON-Datei mit Anfragen und Status. Der volle Anfragetext steht nur dort, nie in Logs.

## Antworten auf die Architekturfragen

- **Deterministisch statt LLM:** Pflichtfelder, erlaubte Kategorien, Statusübergänge, Erkennung von Injection und sensiblen Inhalten, Freigabepflicht.
- **Lesen oder schreiben:** Die KI liest nur. Schreiben darf nur die Orchestrierung, und zwar nur in den lokalen Speicher.
- **Zustand:** im Workflow (JSON-Speicher), nicht im Prompt.
- **Menschliche Freigabe:** Jede Antwort braucht sie. Einen echten Versand gibt es nicht.
- **Fehler und Timeouts:** Eine ungültige oder fehlende KI-Antwort führt zum Status `weitergeleitet` mit Fehlertyp im Log.
- **Modell nicht verfügbar:** Das System bleibt bedienbar. Alle Anfragen gehen in die manuelle Bearbeitung.
