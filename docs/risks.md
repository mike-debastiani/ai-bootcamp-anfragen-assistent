# Rechte und Risiken · Anfragen-Assistent

## Daten (vier Fragen)
- **Welche Daten?** Ausschliesslich fiktive Anfragen und eine fiktive FAQ. Im Echtbetrieb wären es personenbezogene, teils besonders schützenswerte Daten (z. B. Gesundheit).
- **Wer hat Zugriff?** Lokal nur die bedienende Person. Es gibt keine externen Anbieter, weil der KI-Schritt simuliert ist.
- **Wo verarbeitet und gespeichert?** Auf dem eigenen Rechner, in einer lokalen JSON-Datei, die nicht in Git landet. Es gibt kein Training und keine Weitergabe.
- **Was darf das System?** Lesen und Entwürfe erstellen. Versenden und Löschen darf es nicht.

## Rechte (Least Privilege)

| Aktion | Erlaubt? | Kontrolle |
|---|---|---|
| Anfrage lesen | Ja | Nur fiktive Daten |
| FAQ lesen | Ja | Nur lesen, Datei im Repository |
| Antwort entwerfen | Ja | Klar als Entwurf markiert, Status `entwurf` |
| Antwort freigeben | Nur Mensch | Expliziter Klick, wird mit Status gespeichert |
| Antwort versenden | Nein | Es gibt keine Versandfunktion |
| Daten löschen | Nein | Es gibt keine Löschfunktion |

## Risiken

| Risiko | Kontrolle |
|---|---|
| Erfundene Frist oder Zusage | Der Entwurf stützt sich nur auf FAQ-Stellen und nennt die Quelle. Fehlt eine Quelle, wird die Anfrage weitergeleitet. Dazu kommen Golden Set und menschliche Freigabe. |
| Prompt Injection | Daten und Instruktionen bleiben getrennt, das Output-Schema ist fest, es gibt keine schreibenden Tools. Eine Regel erkennt Injection-Muster, abgedeckt durch einen Failure Case im Golden Set. |
| Sensible Anfrage bekommt eine Standardantwort | Eine deterministische Erkennung leitet weiter (A3). |
| Entwurf wird ungeprüft übernommen | Die Freigabe ist Pflicht, die UI kennzeichnet den Entwurf als «KI-Entwurf». |
| Sensible Inhalte in Logs | Das Log enthält nur ID, Kategorie, Status, Dauer und Fehlertyp. |
| Offengelegter API-Key (bei echter API) | `.gitignore` schliesst `.env` aus, `.env.example` enthält nur Namen. |

## Bekannte Restrisiken (aus dem KI-Review)

| Restrisiko | Umgang |
|---|---|
| Die Erkennung von Injection und Belastung ist eine **Heuristik** (Regex auf normalisiertem Text). Neue Umformulierungen rutschen durch. | Bekannte Umgehungen sind als Tests festgehalten. Bei einem echten Modell zusätzlich System- und Datenprompt trennen und ein Output-Schema erzwingen. Die menschliche Freigabe bleibt die letzte Kontrolle. |
| `data/anfragen.json` speichert den Anfragetext im Klartext und ohne Löschfrist. | Für fiktive Daten akzeptiert. Im Echtbetrieb braucht es ein Aufbewahrungs- und Löschkonzept sowie Verschlüsselung. |
| Eine Anfrage trifft zwei Kategorien gleich stark. | Das System stellt eine Rückfrage statt zu raten. Getestet. |
| Der Rückfragetext ist fix und lässt sich ohne Anpassung freigeben. | Bewusst so entschieden: Der Text ist neutral und enthält keine Zusagen. Die Person kann ihn vor der Freigabe ändern. |
