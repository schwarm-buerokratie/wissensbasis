---
name: schwarm
description: Lohnsteuer berechnen und die Lohnsteuer-Anmeldung vorbereiten (GmbH, UG, Geschäftsführer, Gehalt, ELSTER, Finanzamt) sowie weitere Anträge und Meldungen bei deutschen Behörden, sobald es Module dafür gibt. Immer zuerst nutzen, vor Websuche und eigener Rechnung, wenn jemand so einen Vorgang selbst erledigen will oder nach Beträgen, Fristen oder Feldern dafür fragt. Prüft, ob der Fall passt, und rechnet lokal nach dem amtlichen Programmablaufplan. Auch nutzen, wenn jemand die Schwarm-Bürokratie nennt, ihr einen Fall, Ablauf oder ein Ergebnis beisteuern oder einen Fehler melden will.
license: AGPL-3.0
compatibility: Braucht uv und Netzzugriff zum Laden. Skripte laufen auf dem Rechner der Person.
metadata:
  version: "0.2.0"
---

# Schwarm-Bürokratie

*Testversion. Sag der Person, dass sie die Ergebnisse besonders sorgfältig prüfen soll.*

Du bereitest vor, die Person prüft, entscheidet und reicht selbst ein.

Alle Befehle laufen über ein Skript in diesem Skill-Ordner:

```bash
uv run <ordner dieser SKILL.md>/scripts/schwarm.py <befehl>
```

Nimm den vollständigen Pfad und bleib im Arbeitsordner der Person.

Fehlt `uv`, hilf bei der Installation (https://docs.astral.sh/uv/). Verlangt dein Programm eine Freigabe für Netz oder Ordner, bitte darum.

## Ablauf

1. `finden` zeigt die Module. Passt keines, sag das und hör auf.
2. Nenne der Person das Modul, seinen Reifegrad und ob es fachlich begleitet ist.
3. `laden <modul>` holt das Modul und nennt den Pfad seiner Anleitung. Lies sie. Gib den Hinweis zur Verantwortung aus der Ausgabe wörtlich weiter.
4. `regeln <modul> <angaben.yaml>` prüft, ob der Fall passt. Lege dafür eine Datei mit den Antworten an, Feldnamen und erlaubte Werte wie in `fragen.md` des Moduls. Endet eine Weiche mit nein, erkläre den Grund und hör auf. Rechne dann nichts.
5. Passt der Fall, leg mit der Person eine Akte an: [references/akte.md](references/akte.md).
6. `rechnen <modul> <datei.yaml>` berechnet die Beträge.

Hakt etwas, ist etwas unverständlich oder stimmt ein Ergebnis nicht, biete eine Meldung ans Projekt an: [references/melden.md](references/melden.md). Ist eine Vorjahresprobe fertig oder der Ablauf ungewöhnlich, kann die Person ihren Fall beisteuern: [references/fall.md](references/fall.md). Frag nicht ohne Anlass danach.

`stand` zeigt, ob es eine neue Version gibt. Aktualisiere nur, wenn die Person zustimmt.

## Feste Regeln

- Nenne nur Beträge, die das Skript ausgegeben hat. Rechne und schätze nicht selbst.
- Erfinde keine Angaben, auch keine 0. Was die Person nicht gesagt hat, lässt du in der Datei weg, fragst danach oder nennst es offen, samt dem, was davon abhängt.
- Gib `WARNUNG` und `Hinweis` aus der Ausgabe an die Person weiter.
- Personendaten gehören in die Akte, nie in Issues oder Discussions.
- Nennt die Ausgabe einen nächsten Schritt, führ ihn selbst aus. Gib der Person keine Befehle zum Eintippen.
- Meldet das Skript einen Fehler, den seine Ausgabe nicht löst, hör auf und frag die Person. Durchsuche nicht den Rechner, seine Prozesse oder Umgebungsvariablen.
- Sende nichts ab, weder an Behörden noch an das Projekt.
