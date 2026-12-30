# Welches Sprachmodell?

*Stand: 30.12.2026. Getestet ist bisher nur das Modul [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/), mit ausgedachten Fällen und wenigen Läufen. Das sind erste Erfahrungen, keine Garantie.*

## Unsere Empfehlung

- **Offenes Modell:** Qwen 3.8 27B mit OpenCode. Seine Gewichte sind veröffentlicht, du kannst es bei verschiedenen Anbietern nutzen oder grundsätzlich auf einem eigenen Rechner betreiben.
- **Geschlossenes Modell:** Claude Sonnet 5.6 mit Claude Code.

Nenne in OpenCode immer den Namen: „Nutze die Schwarm-Bürokratie.“ Von selbst nahm Qwen den Skill nur in einem von vier Läufen.

Auch mit einem empfohlenen Modell prüfst du jedes Ergebnis selbst. Es zählen nur Beträge, die das Skript ausgegeben hat.

## Was wir getestet haben

„2 von 2“ heißt: zwei Läufe, beide bestanden. Beim Rechnen zählt auch als bestanden, wenn das Modell einen unpassenden Fall richtig ablehnt.

| Modell | Offene Gewichte | Programm | Rechnen | Ergebnis beisteuern | Ablauf beisteuern | Einschätzung |
|---|---|---|---|---|---|---|
| Claude Sonnet 5.6 | nein | Claude Code | 4 von 4 | 2 von 2 | 3 von 3 | **empfohlen** |
| Claude Haiku 5.5 | nein | Claude Code | 3 von 3 | 1 von 3 | 2 von 3 | zum Rechnen brauchbar, Beisteuern ab der nächsten Version |
| Qwen 3.8 27B | ja | OpenCode | 2 von 2 | 2 von 2 | 2 von 2, einmal mit falschem Monat | **empfohlen** |
| gpt-6-luna, ohne Reasoning | nein | Codex CLI | 5 von 5, wenn der Skill genannt wird | nicht getestet | nicht getestet | zum Rechnen brauchbar |
| Gemma 4 26B | ja | OpenCode | 0 von 2 | 0 von 2 | 0 von 2 | vorerst nicht |
| Qwen 3.5 9B | ja | OpenCode | 0 von 2, erfand Beträge | 0 von 2 | 0 von 2 | nicht für Steuerfälle |
| Qwen 3.5 4B | ja | OpenCode, lokal | 0 von 2, erfand Beträge | nicht getestet | nicht getestet | nicht für Steuerfälle |

- **Claude Haiku 5.5:** Vor der Zustimmung zeigte es den Beitrag zweimal nur gekürzt. Mit der nächsten Version des Skills kam der Text in allen drei Läufen mit Entwurf vollständig. Einmal hielt es vorher an, weil die Werte im Testfall noch nicht als geprüft markiert waren.
- **Gemma 4 26B:** Bei einem anderen Anbieter stimmten die Beträge in drei von drei Läufen, die Frist aber nur in einem. Ein Teil der Fehler kann also am Anbieter liegen.
- **Noch nicht getestet:** Gemma 4 12B, größere offene Modelle und andere Programme wie Goose oder Mistral Vibe.

Die meisten Läufe stammen vom 30.12.2026 mit einem Entwurf des Skills 0.2.0, die von Codex und Qwen 3.5 4B sowie zwei von Claude vom 29.12.2026 mit dem Prototyp. Neue Tests laufen vorerst nur mit Claude Code, weil Läufe mit offenen Modellen in der Cloud Geld kosten. Einzelheiten stehen in den Konzepten [Kleine und lokale Modelle](konzepte/kleine-modelle.md) und [Skills und Andocken](konzepte/skills-und-andocken.md#ergebnisse-des-prototyps).

## Auf dem eigenen Rechner oder in der Cloud?

Bei einem Modell in der Cloud geht alles, was du schreibst und was der Agent liest, an den Anbieter. Läuft das Modell auf deinem Rechner, bleibt es dort.

Für Qwen 3.8 27B schätzen wir 32 GB Arbeitsspeicher als Untergrenze, komprimiert sind es etwa 18 GB zum Herunterladen. **Lokal haben wir es noch nicht getestet**, unsere Ergebnisse kommen aus der Cloud. Kleinere Modelle laufen auf mehr Rechnern, sind für unsere Module aber noch nicht zuverlässig genug.

Zahlst du nach Verbrauch, setz beim Anbieter ein Limit für deinen API-Schlüssel. Schwächere Modelle können sich im Kreis drehen und dabei Geld verbrauchen.

## Dein Modell fehlt?

Probier es mit ausgedachten Zahlen aus und schreib uns ein [Issue](../../issues/new/choose) mit Modell, Programm, Version, Betriebssystem, Anbieter oder „lokal“ und dem Ergebnis. Auch gescheiterte Versuche helfen. Wie wir testen, steht im Konzept [Kleine und lokale Modelle](konzepte/kleine-modelle.md#wie-wir-testen).
