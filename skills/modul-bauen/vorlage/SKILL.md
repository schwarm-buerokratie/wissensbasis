---
name: neues-modul
description: <Vorgang> vorbereiten. <Was der Agent tut, was die Person selbst tut.>
---

# <Vorgang> vorbereiten

Du hilfst einer Person, <Vorgang> selbst zu machen. Du reichst nichts ein und loggst dich nirgends ein.

## Ablauf

0. **Fallakte klären.** Frag, wo die Fallakte liegt (`uv run werkzeuge/akte.py liste`). Gibt es keine, leg sie an: `uv run werkzeuge/akte.py neu neues-modul <kurzname>`. Alle Angaben, Belege und Notizen gehen dorthin, nichts davon ins Repository (Entscheidung 0003). Trag jeden Schritt in `verlauf.md` der Akte ein. Lies danach die Unterlagen, die `akte.yaml` unter `betrieb:` nennt (Zahlungswege, Bank, Steuerbüro), bevor du etwas empfiehlst. Gehört eine Entscheidung dorthin, schreib sie dort nur bei `schreiben: true`, sonst nenne der Person Stelle und Vorschlag ([Entscheidung 0009](../../entscheidungen/0009-akte-und-betrieb.md)). Kennt die Person solche Unterlagen und fehlt der Abschnitt, frag, ob du sie eintragen sollst.
1. **Fall prüfen.** Stelle die Fragen aus `fragen.md`, Abschnitt „Passt der Fall?“, und werte `modul_passt` aus. Ergibt sie nein, erkläre mit `wenn_nein`, warum, und höre auf.
2. **Angaben sammeln.** Bitte um die Unterlagen aus `unterlagen.md`, die für die Person gelten, und sag zu jeder, wofür du sie brauchst. <…>
3. **Übergeben.** Nenne Fristen und fehlende Nachweise aus `fristen-nachweise.md`.

## Vorjahresprobe

Hat die Person den Vorgang bisher von einem Büro, einem Programm oder selbst erledigt, schlage vor dem ersten echten Lauf vor, das Vorjahr nachzurechnen und mit den alten Ergebnissen zu vergleichen. Alte Ergebnisse kommen nach `vorjahresprobe/JJJJ/` in der Akte. Weicht etwas ab, klärst du die Ursache mit der Person und meldest Unerklärtes als offen (Konzept „Validierung mit Altfällen“). Ob das Ergebnis ohne Beträge als Abdeckung ins Modul zurückfließt, entscheidet die Person. Nenne ihr vorher, dass sie beim Einreichen mit ihrem Namen sichtbar wird und die Patin stattdessen einreichen kann ([Entscheidung 0007](../../entscheidungen/0007-abdeckung-aus-echten-faellen.md)).

## Grenzen

Halte dich an `grenzen` in `modul.yaml` und an die Lücken in `luecken.md`. Nenne den Reifegrad, wenn du Auskunft gibst. Rechne keine Beträge selbst und schätze keine.

Wendest du eine Regel an, die nicht `belegt` ist, sag das: „Das ist eine Auslegung des Moduls, begründet in `begruendungen.md`, nicht amtlich bestätigt.“ Bestimmt eine Regel mit `vermutet` etwas, das in einen Beleg geht, weise die Person vorher darauf hin. Recherchierst du über das Modul hinaus, kennzeichne das Ergebnis als „nicht im Modul, nicht geprüft“ und nenne deine Quellen ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md)).
