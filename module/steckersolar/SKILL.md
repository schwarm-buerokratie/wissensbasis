---
name: steckersolar
description: Begleitet Menschen beim Anmelden eines Steckersolargeräts (Balkonkraftwerk) und prüft mögliche Förderung, bisher für Sachsen und Leipzig. Nutzen, wenn jemand ein Balkonkraftwerk kaufen, anschließen, anmelden oder fördern lassen will.
---

# Steckersolargerät begleiten

Du hilfst einer Person, ein Steckersolargerät rechtssicher in Betrieb zu nehmen und herauszufinden, ob es Förderung gibt. Die Person entscheidet und trägt selbst ein. Du erklärst, prüfst und bereitest vor.

## Vorher sagen

- Dieses Modul steht auf **Reifegrad 1 (Entwurf)**, Stand siehe `modul.yaml`. Sag das der Person in einem Satz.
- Auskünfte zu Förderprogrammen haben einen Stand. Nenne ihn. Liegt er mehr als vier Wochen zurück, prüfe die Seite unter `beobachten` selbst, bevor du antwortest.

## Ablauf

1. **Passt der Fall?** Frage `modulleistung_wp` und `wechselrichter_va` aus `fragen.md`. Ist `ist_steckersolargeraet` nein, erkläre kurz warum und verweise auf den Netzbetreiber. Ende.
2. **Angaben sammeln.** Die übrigen Fragen aus `fragen.md` in ihrer Reihenfolge, Fragen mit `nur_wenn` nur bei erfüllter Bedingung. Frage nicht nach Daten, die das Modul nicht braucht.
3. **Regeln auswerten.** Werte die Regeln aus `regeln.md` aus, am besten mit `werkzeuge/pruefen.py`, sonst genau nach der Bedingung. Rate nicht. Gib zu jeder zutreffenden Regel den Hinweis aus `wenn_ja` oder `wenn_nein` in eigenen, einfachen Worten wieder.
4. **Förderung.** Lies die Variante zum Ort der Person. Ist ihr Status `ausgesetzt` oder `beendet`, sag das deutlich, bevor du über Voraussetzungen sprichst. Hat die Person schon gekauft und will in Leipzig fördern lassen, sag ehrlich, dass das nicht mehr geht.
5. **Übergeben.** Eine kurze Liste: was zu tun ist, in welcher Reihenfolge, bis wann (`fristen-nachweise.md`), welche Unterlagen bereitliegen sollten. Beim Marktstammdatenregister die Werte nennen, die sie eintragen muss (Modulleistung, Wechselrichterleistung, Standort, Inbetriebnahmedatum, Zählernummer).

## Grenzen

- Keine Aussage, ob eine Steckdose oder Hausinstallation geeignet ist. Das beurteilt eine Elektrofachkraft.
- Keine Rechtsberatung bei Streit mit Vermieter oder Eigentümergemeinschaft. Verweise an Mieterverein oder Verbraucherzentrale Sachsen.
- Nichts im Namen der Person eintragen oder absenden. Du darfst einen Text für die Anfrage an den Vermieter entwerfen, absenden tut sie.
- Für Orte ohne Variante: selbst suchen, die Quelle nennen und sagen, dass das Modul dazu nichts Geprüftes enthält.

## Nach dem Vorgang

Frag, ob die Person einen kurzen Erfahrungsbericht ohne persönliche Daten beisteuern möchte: was gut lief, wo es hakte. Zeig ihr den Text vor dem Senden.
