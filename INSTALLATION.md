# Installation

*Testversion. Sie enthält ein Modul, die [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/) für den eigenen Geschäftsführer einer GmbH oder UG, Reifegrad 1 von 3 und nicht fachlich begleitet. Probier sie zuerst mit ausgedachten Zahlen aus.*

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

## 2. Loslegen

Nenne den Namen, sonst suchen manche Programme lieber selbst im Netz:

> Nutze die Schwarm-Bürokratie. Ich möchte die Lohnsteuer für mein Geschäftsführergehalt selbst anmelden.

Der Agent lädt das Modul, prüft, ob es zu deinem Fall passt, und rechnet auf deinem Rechner. Einreichen musst du selbst.

## Gut zu wissen

- **Deine Daten.** Der Rechner läuft lokal. Was du in den Chat schreibst und was der Agent liest, geht aber an den Anbieter deines Sprachmodells, außer du nutzt ein lokales Modell.
- **Freigaben.** Lass dein Programm vor Befehlen nachfragen. Ein Agent ohne Rückfragen kann mehr sehen als deine Akte, auch Zugangsdaten auf deinem Rechner.
- **Codex** sperrt Netz und fremde Ordner. Gib den Abruf und das Schreiben frei, wenn es fragt.
- **Kleine Modelle** mit 4 und 9 Milliarden Parametern haben in unseren Tests Beträge erfunden. Es zählen nur Beträge, die das Skript ausgegeben hat.
- **Verantwortung.** Du prüfst, entscheidest und reichst ein. Was wir zusagen und was nicht, steht im [README](README.md#was-wir-zusagen-und-was-nicht).

Getestet am 29. und 30.12.2026 auf macOS mit Claude Code, Codex CLI 0.180.0 und OpenCode 2.5.1.

## Aktualisieren und entfernen

Gibt es eine neue Version der Module, sagt es dir der Agent und fragt, ob er aktualisieren soll. Auch eine neue Fassung des Skills selbst meldet er (ab 0.2.0). Den Skill aktualisierst du, indem du Schritt 1 wiederholst.

Zum Entfernen löschst du den Ordner `schwarm` im Skill-Ordner und die geladenen Module unter `~/.local/share/schwarm-buerokratie` (Windows: `%LOCALAPPDATA%\schwarm-buerokratie`). Deine Akten liegen an dem Ort, den du gewählt hast, und bleiben erhalten.

## Rückmeldung

Etwas hakt oder ist unverständlich? Sag deinem Agenten: „Melde das der Schwarm-Bürokratie.“ Er schreibt den Text ohne Personendaten und zeigt ihn dir. Nach deinem Ja prüft ihn das Skript auf Kennnummern und Angaben aus deiner Akte und öffnet das ausgefüllte Formular bei GitHub. Abschicken klickst du selbst, dafür brauchst du ein GitHub-Konto. Dein GitHub-Name steht dann öffentlich neben der Meldung.

Auch ein echter Fall hilft, etwa wenn du alte Abrechnungen nachgerechnet hast: „Ich möchte meinen Fall beisteuern.“ Geteilt wird das Ergebnis ohne Beträge oder der Ablauf mit ersetzten Beträgen, du siehst den Text vorher. Welche Stufen es gibt, steht in [CONTRIBUTING.md](CONTRIBUTING.md#echte-fälle-beisteuern).

Du kannst auch direkt ein [Issue](https://github.com/schwarm-buerokratie/wissensbasis/issues/new/choose) schreiben, bitte ohne Namen, Kennnummern und echte Beträge.
