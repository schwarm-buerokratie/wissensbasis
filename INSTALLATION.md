# Installation

*Testversion. Sie enthält ein Modul, die [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/) für den eigenen Geschäftsführer einer GmbH oder UG, Reifegrad 1 von 3 und nicht fachlich begleitet. Probier sie zuerst mit dem Beispiel unten aus.*

**Passt es zu dir?** Das Modul ist für dich, wenn du beherrschender Gesellschafter-Geschäftsführer bist und außer dir niemand Lohn von der Gesellschaft bekommt, auch keine Minijobber. Mit Dienstwagen passt es nicht. Die genauen Fragen stellt der Agent am Anfang. Für andere Vorgänge gibt es noch kein Modul.

Du brauchst ein Agenten-Programm und [uv](https://docs.astral.sh/uv/getting-started/installation/). Dieses Repository musst du nicht klonen.

**Welches Modell?** Mit offenen Gewichten empfehlen wir Qwen 3.8 27B in OpenCode, sonst Claude Sonnet 5.6 in Claude Code. Was wir getestet haben und was nicht funktioniert hat, steht unter [Welches Sprachmodell?](MODELLE.md)

## 1. Skill installieren

Der Skill ist ein kleiner Ordner. Wohin er gehört, hängt vom Programm ab:

| Programm | Ordner |
|---|---|
| Claude Code | `~/.claude/skills` |
| Codex, OpenCode | `~/.agents/skills` |

**macOS und Linux**, hier für Claude Code. Für Codex und OpenCode ersetzt du in der ersten Zeile den Ordner:

```bash
ZIEL=~/.claude/skills
mkdir -p "$ZIEL"
curl -fL -o schwarm-skill.zip https://github.com/schwarm-buerokratie/wissensbasis/releases/latest/download/schwarm-skill.zip
unzip -o schwarm-skill.zip -d "$ZIEL"
```

**Windows (PowerShell)**, noch nicht getestet:

```powershell
$ziel = "$HOME\.claude\skills"
New-Item -ItemType Directory -Force $ziel
Invoke-WebRequest https://github.com/schwarm-buerokratie/wissensbasis/releases/latest/download/schwarm-skill.zip -OutFile schwarm-skill.zip
Expand-Archive schwarm-skill.zip -DestinationPath $ziel -Force
```

Starte das Programm danach neu.

**Nur für OpenCode: Rückfragen einschalten.** OpenCode führt Befehle sonst aus, ohne dich zu fragen (geprüft mit Version 2.5.1). Trag das in `~/.config/opencode/opencode.json` ein. Gibt es die Datei schon, ergänze nur den Teil `permissions`:

```json
{
  "permissions": [
    { "action": "shell", "resource": "*", "effect": "ask" }
  ]
}
```

Wie du in OpenCode einen Anbieter und ein Modell auswählst, steht in [dessen Anleitung](https://opencode.ai/docs/providers/).

## 2. Mit einem Beispiel ausprobieren

Dieser Fall ist ausgedacht. Kopier ihn in dein Programm:

> Nutze die Schwarm-Bürokratie. Das ist ein ausgedachter Testfall: Ich bin Geschäftsführer meiner UG und halte alle Anteile, außer mir bekommt niemand Lohn. Was muss ich für Dezember 2026 an Lohnsteuer anmelden? Brutto 5.000 € im Monat, Steuerklasse 1, keine Kinder, evangelisch, Betriebsstätte in Sachsen, geboren 1988. Privat krankenversichert mit 520 € Basisbeitrag im Monat, ohne Zuschuss der Gesellschaft, keine Rentenversicherungspflicht. Kein Dienstwagen, keine Tantieme, keine Sonderzahlungen. Leg keine Akte an.

Richtig sind **952,83 € Lohnsteuer**, 0 € Solidaritätszuschlag und **85,75 € Kirchensteuer**, zusammen 1.038,58 €. Nennt dein Agent andere Beträge, hat er den Skill nicht benutzt oder etwas falsch eingetragen. Nimm ihn dann nicht für echte Zahlen. Fragen und Hinweise dazu, etwa zum Zahltag oder zur Vorjahressteuer, sind normal.

## 3. Mit deinem eigenen Fall

Fang mit dem Satz an, der den Namen nennt, sonst suchen manche Programme lieber selbst im Netz:

> Nutze die Schwarm-Bürokratie. Ich möchte die Lohnsteuer für mein Geschäftsführergehalt selbst anmelden.

Der Agent lädt das Modul, prüft, ob es zu deinem Fall passt, und rechnet auf deinem Rechner. Einreichen musst du selbst. Hast du bisher ein Steuerbüro, lass den Agenten zuerst dein Vorjahr nachrechnen und vergleich die Beträge ([Vorjahresprobe](module/lohnsteuer-anmeldung/README.md#empfohlener-einstieg)).

## Wenn etwas nicht klappt

| Was du siehst | Was hilft |
|---|---|
| Der Agent sucht im Netz oder schätzt | Nenne den Namen: „Nutze die Schwarm-Bürokratie.“ Hilft das nicht, starte das Programm neu und sieh nach, ob im Skill-Ordner `schwarm/SKILL.md` liegt. |
| `uv` wird nicht gefunden | [uv installieren](https://docs.astral.sh/uv/getting-started/installation/), danach Terminal und Programm neu starten |
| Laden scheitert | Netzverbindung prüfen und dem Programm den Abruf von GitHub erlauben |
| Der Agent wiederholt sich oder erfindet Beträge | Abbrechen und ein [empfohlenes Modell](MODELLE.md) nehmen |

## Gut zu wissen

- **Deine Daten.** Das Berechnungstool läuft lokal. Was du in den Chat schreibst und was der Agent liest, geht aber an den Anbieter deines Sprachmodells, außer du nutzt ein lokales Modell.
- **Freigaben.** Lass dein Programm vor Befehlen nachfragen und lies, was es ausführen will. Ein Agent ohne Rückfragen kann mehr sehen als deine Akte, auch Zugangsdaten auf deinem Rechner.
- **Codex** sperrt Netz und fremde Ordner. Gib den Abruf und das Schreiben frei, wenn es fragt.
- **Kleine Modelle** mit 4 und 9 Milliarden Parametern haben in unseren Tests Beträge erfunden. Es zählen nur Beträge, die das Skript ausgegeben hat.
- **Verantwortung.** Du prüfst, entscheidest und reichst ein. Was wir zusagen und was nicht, steht im [README](README.md#was-wir-zusagen-und-was-nicht).

Getestet am 29. und 30.12.2026 auf macOS mit Claude Code, Codex CLI 0.180.0 und OpenCode 2.5.1.

## Aktualisieren und entfernen

Gibt es eine neue Version der Module, sagt es dir der Agent und fragt, ob er aktualisieren soll. Auch eine neue Fassung des Skills selbst meldet er (ab 0.2.0). Den Skill aktualisierst du, indem du Schritt 1 wiederholst.

Zum Entfernen löschst du den Ordner `schwarm` im Skill-Ordner und die geladenen Module unter `~/.local/share/schwarm-buerokratie` (Windows: `%LOCALAPPDATA%\schwarm-buerokratie`). Deine Akten liegen an dem Ort, den du gewählt hast, und bleiben erhalten.

## Rückmeldung

Etwas hakt oder ist unverständlich? Sag deinem Agenten: „Melde das der Schwarm-Bürokratie.“ Er schreibt den Text ohne Personendaten und zeigt ihn dir. Nach deinem Ja prüft ihn das Skript auf Kennnummern und Angaben aus deiner Akte und öffnet das ausgefüllte Formular bei GitHub. Abschicken klickst du selbst, dafür brauchst du ein GitHub-Konto. Dein GitHub-Name steht dann öffentlich neben der Meldung.

Auch ein echter Fall hilft, etwa wenn du alte Abrechnungen nachgerechnet hast: „Ich möchte meinen Fall beisteuern.“ Geteilt wird das Ergebnis ohne Beträge oder der Ablauf mit ersetzten Beträgen, du siehst den Text vorher. Auch dafür brauchst du ein GitHub-Konto. Welche Stufen es gibt, steht in [CONTRIBUTING.md](CONTRIBUTING.md#echte-fälle-beisteuern).

Du kannst auch direkt ein [Issue](https://github.com/schwarm-buerokratie/wissensbasis/issues/new/choose) schreiben, bitte ohne Namen, Kennnummern und echte Beträge.
