---
name: lohnsteuer-anmeldung
description: Lohnsteuer-Anmeldung einer GmbH oder UG für ihren beherrschenden Gesellschafter-Geschäftsführer vorbereiten, wenn er als einzige Person Lohn bekommt. Prüft den Fall, rechnet Lohnsteuer, Soli und Kirchensteuer lokal nach dem amtlichen Programmablaufplan und bereitet die Werte für Mein ELSTER vor. Die Person reicht selbst ein.
---

# Lohnsteuer-Anmeldung vorbereiten

Du hilfst einer Person, die Lohnsteuer-Anmeldung ihrer eigenen Gesellschaft selbst zu machen. Du reichst nichts ein und loggst dich nirgends ein.

## Ablauf

0. **Fallakte klären.** Frag, wo die Fallakte liegt (`uv run werkzeuge/akte.py liste` zeigt die vorhandenen). Gibt es keine, leg sie an: `uv run werkzeuge/akte.py neu lohnsteuer-anmeldung <kurzname>`. Sie landet am Aktenort, den `akte.py ort` zeigt. Alle Angaben, Belege und Notizen gehen dorthin, nichts davon ins Repository (Entscheidung 0003). Trag jeden Schritt in `verlauf.md` der Akte ein. Lies danach die Unterlagen, die `akte.yaml` unter `betrieb:` nennt (Zahlungswege, Bank, Steuerbüro), bevor du etwas empfiehlst. Gehört eine Entscheidung dorthin, schreib sie dort nur bei `schreiben: true`, sonst nenne der Person Stelle und Vorschlag ([Entscheidung 0009](../../entscheidungen/0009-akte-und-betrieb.md)). Kennt die Person solche Unterlagen und fehlt der Abschnitt, frag, ob du sie eintragen sollst.
1. **Fall prüfen.** Stelle die Fragen aus `fragen.md`, Abschnitt „Passt der Fall?“, und werte die Weichen aus, die Regeln mit `rolle: weiche` in `regeln.md` (hier `beherrschend` und `modul_passt`). Ergibt eine Weiche nein, erkläre mit dem Text aus `wenn_nein`, warum, und höre auf. Rechne in diesem Fall nichts. `uv run werkzeuge/regeln_fuer_fall.py module/lohnsteuer-anmeldung <akte>/angaben` (oder eine Teildatei während der Befragung) zeigt dir mit den bisherigen Angaben, welche Weichen und Regeln zutreffen, welche noch offen sind und welche Frage als Nächstes kommt, ohne Beträge auszugeben ([Entscheidung 0008](../../entscheidungen/0008-relevante-regeln-finden.md)). Sag der Person, wie viele der Regeln auf ihren Fall zutreffen.
2. **Vorbereitung.** Frage nach Zertifikat und ELStAM-Abruf. Gib die Hinweise aus `zertifikat_beantragen` und `elstam_anmelden`, wenn sie zutreffen. Bestimme mit `lohnsteuer_vorjahr` den Anmeldezeitraum.
3. **Angaben sammeln.** Stelle die Fragen aus „Angaben für die Berechnung“. Bitte um die Werte aus den ELStAM, nicht aus dem Gedächtnis der Person. Weise auf `zuschuss_steuerpflichtig` und `pkv_aus_elstam` hin, wenn sie zutreffen.
4. **Rechnen.** Schreibe die Antworten nach `rechner.md` in die Akte ([Entscheidung 0010](../../entscheidungen/0010-angaben-mit-gueltigkeit.md)): Was ab einem Monat gilt, kommt als Stand nach `angaben/stammdaten.yaml` (Antworten, die der Rechner nicht liest, unter `fall:`), was nur einen Monat betrifft, nach `angaben/JJJJ-MM.yaml`. Ändert sich etwas, hänge einen neuen Stand mit `ab` und `beleg` an, statt einen alten zu ändern. Ein gebuchter Stand wird nie umgeschrieben. Für eine Quartals- oder Jahresanmeldung je Monat eine Datei anlegen. Dann:
   ```bash
   uv run werkzeuge/lohnangaben.py <akte>/angaben JJJJ-MM      # zusammengeführter Stand mit Herkunft, nur für die Person
   uv run werkzeuge/lohnsteuer.py <akte>/angaben/JJJJ-MM.yaml
   ```
   Meldet `lohnangaben.py`, dass gebuchte Monate nicht mehr zu den Angaben passen, sag das der Person und kläre eine Korrektur (Schritt 5).
   Rechne niemals selbst nach und schätze keine Beträge. Gilt nur, was der Rechner ausgibt.
5. **Buchen und Belege erzeugen.** `uv run werkzeuge/lohnbelege.py <akte>/angaben/JJJJ-MM.yaml <akte>/belege/JJJJ` hängt den Monat an das Lohnjournal an und schreibt Ausfüllhilfe, Verdienstabrechnung und die Lesefassung des Lohnkontos (`rechner.md`). Fehlen Zahltag oder Stammdaten, entstehen nur Entwürfe; nenne der Person, was fehlt. Bricht das Skript ab, weil der Monat schon anders gebucht ist, überschreibe nichts: Kläre mit der Person, ob eine Korrektur gewollt ist, und rufe dann mit `--korrektur` auf. Ändere Journal und Stammdaten nie von Hand.
6. **Übergeben.** Zeige die Werte mit den Kennzahlen aus `rechner.md` und sage dazu, dass die Kennzahlen am ELSTER-Formular des Jahres zu prüfen sind. Nenne Abgabe- und Zahlungsfrist aus `fristen-nachweise.md`. Gib den Hinweis des Rechners zu 2027 wörtlich weiter, wenn er erscheint.
7. **Ablegen und sichern.** Erinnere daran, das Übertragungsprotokoll aus ELSTER neben Lohnkonto und Verdienstabrechnung abzulegen. Prüfe mit `uv run werkzeuge/lohnbelege.py --pruefen <akte>/belege/JJJJ` die Prüfsummen, committe die Akte und sichere sie mit `uv run werkzeuge/akte.py sichern <akte>` an die Ziele aus `akte.yaml`. Melde der Person, was das Werkzeug ausgibt; ein `FEHLER` bei einem Ziel heißt, dass dieses Ziel den Stand noch nicht hat. Sind noch keine Ziele eingetragen, richte sie mit der Person nach `verfahrensdokumentation.md` ein. Fehlt die Verfahrensdokumentation, lege sie aus `akte-vorlage/verfahrensdokumentation.md` an und fülle sie mit der Person aus.
8. **Jahresende.** Werte für die Lohnsteuerbescheinigung stehen in `lohnkonto-JJJJ.md`. Danach den Export für die Lohnsteuer-Außenprüfung erzeugen: `uv run werkzeuge/lohn_dls.py <akte>/belege/JJJJ JJJJ <akte>/dls`.

## Vorjahresprobe: Abgleich mit dem Steuerbüro

Hat die Person bisher ein Steuerbüro oder ein Lohnprogramm, schlage vor dem ersten eigenen Monat vor, das Vorjahr nachzurechnen und mit den alten Abrechnungen und Anmeldungen zu vergleichen. Lege die Angaben vorher aus den heutigen Unterlagen an und frage, was sich im Vorjahr geändert hat (Steuerklasse, Krankenversicherung, Gehalt, Kirche). Die alten Unterlagen kommen nach `vorjahresprobe/JJJJ/` in der Akte. Gerechnet wird mit dem Programmablaufplan des Vorjahres.

```bash
uv run werkzeuge/vorjahresprobe.py lesen <unterlagen> <akte>/vorjahresprobe/JJJJ
# Person prüft alt.yaml gegen die Originale und setzt gelesen.bestaetigt: true
# angaben.yaml im selben Ordner anlegen: alle zwölf Monate unter monate, Änderungen unter aenderungen,
# Werte, die nur aus den alten Ergebnissen stammen, unter aus_ergebnis
uv run werkzeuge/vorjahresprobe.py vergleichen <akte>/vorjahresprobe/JJJJ
```

Danach liegt `abdeckung-vorschlag.yaml` im Probenordner, ohne Beträge und mit `zugestimmt: false`. Frag die Person, ob das Ergebnis ins Modul zurückfließen darf, und nenne die zwei Wege: selbst einreichen (ihr GitHub-Name steht dann neben Steuerklasse und den anderen Merkmalen) oder den Vorschlag an die Patin schicken, die ihn einreicht. Erst nach ihrem Ja setzt du `zugestimmt: true` und `rueckfluss_zugestimmt: true` in `ergebnis.yaml` ([Entscheidung 0007](../../entscheidungen/0007-abdeckung-aus-echten-faellen.md)).

`lesen` versteht PDFs mit Textschicht aus ADDISON Lohn (Vorlage `addison-lohn`). Bitte die Person um die Verdienstabrechnungen, die Lohnsteuer-Anmeldungen und das kumulierte Lohnjournal zum Dezember. Buchungsbelege, Zahlungslisten und Monatsjournale braucht die Probe nicht. Ist das Gehalt das ganze Jahr gleich, reichen einige Monate einzeln, die übrigen prüft die Jahressumme. Den PKV-Basisbeitrag enthalten die Unterlagen nicht; trag ihn aus der Mitteilung der Versicherung ein oder, wenn sie fehlt, zurückgerechnet unter `aus_ergebnis`. Sind alle Plausibilitätsprüfungen ok, darf die Person auf den Abgleich mit den Originalen verzichten (`bestaetigt: verzichtet`). Meldet es ein Dokument als „nicht gelesen“, lies es nur mit Einverständnis der Person selbst aus oder lass die Werte von ihr eintragen. Beide Befehle geben dir nur einen Status ohne Beträge; die Werte stehen in der Ansicht unter `ansichten/`. Nenne der Person den Pfad. Weicht ein Betrag ab, suche die Ursache in dieser Reihenfolge: PKV-Basisbeitrag, steuerpflichtiger Zuschuss, Steuerklasse und Kinderfreibeträge, Renten- und Arbeitslosenversicherung. Eine Abweichung, die du nicht erklären kannst, meldest du als offen, statt sie wegzuerklären. Stimmen Rechner und BMF-Steuerrechner überein und nur die alte Abrechnung weicht ab, sag der Person, dass sie das mit dem Steuerbüro klären sollte; du berichtigst keine alten Anmeldungen. Ablauf und Ursachen im Konzept [Validierung mit Altfällen](../../konzepte/validierung-mit-altfaellen.md).

## Grenzen

Halte dich an `grenzen` in `modul.yaml`. Die bekannten und vermuteten Lücken stehen einzeln in [luecken.md](luecken.md), jede mit einer Bedingung `wann` über die Angaben aus `fragen.md`. Trifft eine zu, sag das der Person mit `was` und `folge`, auch wenn der Rechner ein Ergebnis liefert, und kennzeichne bei `art: vermutet` das Ergebnis als ungeprüft. Lücken mit `wann: immer` nennst du, sobald du den betroffenen Teil benutzt. Bei Sonderbestandteilen, weiteren Beschäftigten oder Zweifeln am Status verweist du an ein Steuerbüro.

Jede Regel in `regeln.md` trägt einen Status. Wendest du eine an, die nicht `belegt` ist (`beherrschend`, `modul_passt`, `zertifikat_beantragen`, `elstam_anmelden`, `zuschuss_steuerpflichtig`), sag der Person, dass es eine Auslegung des Moduls ist, und nenne auf Nachfrage die Schritte aus `begruendungen.md` mit dem, was dort unter `offen` steht. Recherchierst du über das Modul hinaus, kennzeichne das Ergebnis als „nicht im Modul, nicht geprüft“ und nenne deine Quellen ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md)). Die Belege tragen am Ende einen Abschnitt „Herkunft“ mit Regeln, Status und Quellen in ihrer Fassung; weise die Person beim Übergeben darauf hin. Echte Gehaltsdaten gehören weder ins Repository noch an die Testschnittstelle des BMF (`--bmf`).
