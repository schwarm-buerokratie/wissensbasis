# Fragen

Der Agent stellt die Fragen in dieser Reihenfolge. Fragen mit `nur_wenn` entfallen, wenn die Bedingung nicht zutrifft. Was schon im Profil „Unternehmen“ oder in den Steuermerkmalen (ELStAM) steht, übernimmt der Agent und lässt es nur bestätigen.

Jede Frage nennt ihre `ebene` ([Entscheidung 0010](../../entscheidungen/0010-angaben-mit-gueltigkeit.md)). Alle Fragen hier haben `ebene: stamm`: Die Antwort gilt ab einem Monat, bis sich etwas ändert, und kommt in die Akte nach `angaben/stammdaten.yaml`. Felder, die der Rechner liest, stehen dort auf oberster Ebene, die übrigen Antworten (Rechtsform, Beteiligung, Tantieme, Vorjahres-Lohnsteuer und die Fragen zur Vorbereitung) unter `fall:`. Was nur einen Monat betrifft (`zahltag`, `sonstiger_bezug`), fragt das Modul nicht hier, sondern beim Rechnen ab (`rechner.md`).

## Passt der Fall?

Die ersten Fragen entscheiden, ob Fall A vorliegt: Nur der beherrschende Gesellschafter-Geschäftsführer bekommt Lohn, Sozialversicherung fällt über die Gesellschaft nicht an.

```yaml schwarm:frage
id: rechtsform
typ: auswahl
ebene: stamm
optionen: [gmbh, ug, andere]
frage: Welche Rechtsform hat die Gesellschaft?
erklaerung: UG (haftungsbeschränkt) ist eine Form der GmbH und wird hier gleich behandelt.
```

```yaml schwarm:frage
id: beteiligung_prozent
typ: zahl
ebene: stamm
einheit: Prozent
frage: Wie viel Prozent der Anteile hältst du selbst?
erklaerung: Steht in der Gesellschafterliste beim Handelsregister. Anteile, die jemand nur treuhänderisch für dich hält, zählen nicht automatisch mit.
```

```yaml schwarm:frage
id: sperrminoritaet
typ: auswahl
ebene: stamm
optionen: [ja, nein, unbekannt]
frage: Gibt dir der Gesellschaftsvertrag eine Sperrminorität, mit der du alle Beschlüsse der Gesellschafterversammlung verhindern kannst?
erklaerung: Gemeint ist eine Sperrminorität für alle Angelegenheiten der Gesellschaft, nicht nur für einzelne Beschlüsse wie Satzungsänderungen. Eine Stimmbindung außerhalb des Gesellschaftsvertrags reicht nicht.
nur_wenn: beteiligung_prozent < 50
```

```yaml schwarm:frage
id: weitere_beschaeftigte
typ: auswahl
ebene: stamm
optionen: [ja, nein]
frage: Bekommt außer dir noch jemand Lohn von der Gesellschaft, auch ein Minijob oder eine Werkstudentin?
erklaerung: In einer Lohnakte (Entscheidung 0014) fragt der Agent das nicht ab. Das Werkzeug zählt die Personen unter personen/ mit Lohn im Monat und setzt ja, sobald es mehr als eine ist. Wer noch jemanden beschäftigt, legt die Person mit akte.py person an.
```

```yaml schwarm:frage
id: rentenversicherungspflichtig
typ: auswahl
ebene: stamm
optionen: [ja, nein]
frage: Zahlt die Gesellschaft für dich Beiträge zur Rentenversicherung?
erklaerung: Bei einem beherrschenden Gesellschafter-Geschäftsführer normalerweise nein. Steht auf deinen bisherigen Lohnabrechnungen.
```

```yaml schwarm:frage
id: sonderverguetungen
typ: auswahl
ebene: stamm
optionen: [ja, nein]
frage: Bekommst du neben dem festen Monatsgehalt Dienstwagen, Sachbezüge, Einmalzahlungen wie Weihnachts- oder Urlaubsgeld oder eine Pensionszusage?
erklaerung: Diese Bestandteile rechnet das Modul noch nicht. Eine Tantieme gehört nicht hierher, nach ihr fragt die nächste Frage. Eine Direktversicherung oder Pensionszusage steht im Geschäftsführervertrag. Ein steuerfreier Sachbezug bis 50 € im Monat, etwa eine Guthabenkarte, zählt hier nicht. Er bleibt außerhalb des steuerpflichtigen Arbeitslohns und ändert die Lohnsteuer nicht.
```

```yaml schwarm:frage
id: tantieme
typ: auswahl
ebene: stamm
optionen: [ja, nein]
frage: Steht dir laut Geschäftsführervertrag eine Tantieme zu, also eine Beteiligung am Gewinn, die nach dem Jahresabschluss berechnet wird?
erklaerung: Mit ja antworten, sobald der Vertrag eine Tantieme vorsieht, auch wenn sich für das letzte Jahr nichts errechnet hat. Die Höhe übernimmt das Modul aus dem Jahresabschluss, es rechnet sie nicht selbst aus.
```

```yaml schwarm:frage
id: tantieme_faelligkeit_monate
typ: zahl
ebene: stamm
einheit: Monate
frage: Wie viele Monate nach der Feststellung des Jahresabschlusses ist die Tantieme laut Vertrag fällig?
erklaerung: Steht im Geschäftsführervertrag, etwa „einen Monat nach Feststellung“. 0, wenn sie mit der Feststellung fällig ist. Daraus berechnet das Werkzeug den Monat, in dem die Tantieme abzurechnen ist.
nur_wenn: tantieme == ja
```

## Anmeldung beim Finanzamt

```yaml schwarm:frage
id: lohnsteuer_vorjahr
typ: zahl
ebene: stamm
einheit: Euro
frage: Wie viel Lohnsteuer hat die Gesellschaft im vorigen Kalenderjahr insgesamt angemeldet?
erklaerung: Summe aller Lohnsteuer-Anmeldungen des Vorjahres, ohne Solidaritätszuschlag und Kirchensteuer. Danach richtet sich, ob monatlich, vierteljährlich oder jährlich angemeldet wird. Bestand die Gesellschaft nicht das ganze Vorjahr, wird die Lohnsteuer des Vorjahres auf ein Jahr hochgerechnet. Im Gründungsjahr zählt die Lohnsteuer des ersten vollen Monats mal zwölf (§ 41a Abs. 2 Satz 3 und 4 EStG). Hier dann den hochgerechneten Betrag angeben, nicht 0. Das Finanzamt teilt den Zeitraum meist auch selbst mit.
```

```yaml schwarm:frage
id: elster_zertifikat
typ: auswahl
ebene: stamm
optionen: [ja, nein]
frage: Hat die Gesellschaft ein eigenes ELSTER-Organisationszertifikat?
erklaerung: Ein Zertifikat auf deinen Namen als Privatperson reicht für die Lohnsteuer-Anmeldung der Gesellschaft nicht. Die Registrierung dauert etwa zwei Wochen, weil der Aktivierungscode per Post kommt.
```

```yaml schwarm:frage
id: elstam_angemeldet
typ: auswahl
ebene: stamm
optionen: [ja, nein, unbekannt]
frage: Ist die Gesellschaft bereits für den Abruf deiner Steuermerkmale (ELStAM) angemeldet?
erklaerung: Hat bisher ein Steuerbüro abgerechnet, ist meist das Steuerbüro angemeldet. Wechselst du, meldest du dich in Mein ELSTER selbst an. Erst danach siehst du Steuerklasse und PKV-Beiträge.
```

## Angaben für die Berechnung

Diese Angaben gehen in den Rechner (siehe [rechner.md](rechner.md)). Steuerklasse, Kinderfreibeträge, Kirche und PKV-Beiträge kommen aus den ELStAM. Weichen eigene Angaben davon ab, gelten die ELStAM.

```yaml schwarm:frage
id: bruttolohn_monat
typ: zahl
ebene: stamm
einheit: Euro
frage: Wie hoch ist dein Bruttogehalt im Monat laut Geschäftsführervertrag?
```

```yaml schwarm:frage
id: steuerklasse
typ: auswahl
ebene: stamm
optionen: [1, 2, 3, 4, 5, 6]
frage: Welche Steuerklasse hast du laut ELStAM?
```

```yaml schwarm:frage
id: kinderfreibetraege
typ: zahl
ebene: stamm
frage: Wie viele Kinderfreibeträge stehen in deinen ELStAM?
erklaerung: Kann 0,5 sein, wenn ein Kind bei beiden Eltern je zur Hälfte zählt. Wirkt nur auf Soli und Kirchensteuer, nicht auf die Lohnsteuer.
```

```yaml schwarm:frage
id: kirchensteuer
typ: auswahl
ebene: stamm
optionen: [keine, ev, rk]
frage: Welches Kirchensteuermerkmal steht in deinen ELStAM?
```

```yaml schwarm:frage
id: bundesland
typ: auswahl
ebene: stamm
optionen: [baden-wuerttemberg, bayern, berlin, brandenburg, bremen, hamburg, hessen, mecklenburg-vorpommern, niedersachsen, nordrhein-westfalen, rheinland-pfalz, saarland, sachsen, sachsen-anhalt, schleswig-holstein, thueringen]
frage: In welchem Bundesland liegt die Betriebsstätte der Gesellschaft?
erklaerung: Bestimmt den Kirchensteuersatz, 8 % in Bayern und Baden-Württemberg, sonst 9 %.
nur_wenn: kirchensteuer in [ev, rk]
```

```yaml schwarm:frage
id: krankenversicherung
typ: auswahl
ebene: stamm
optionen: [privat, gesetzlich]
frage: Bist du privat oder freiwillig gesetzlich krankenversichert?
```

```yaml schwarm:frage
id: pkv_basisbeitrag_monat
typ: zahl
ebene: stamm
einheit: Euro
frage: Welchen Monatsbeitrag zur Basis-Kranken- und Pflegeversicherung zeigen deine ELStAM?
erklaerung: Seit 2026 meldet die Versicherung diesen Betrag an das Finanzamt, die Gesellschaft sieht ihn beim ELStAM-Abruf. Maßgeblich ist der Wert für die Vorsorgepauschale (Buchstabe b), nicht der Gesamtbeitrag laut Versicherungsschein. Die Versicherung schickt dazu im Dezember eine „Information zu Ihren Beiträgen für die ELStAM“ mit einer Tabelle je Monat. Zusammengezählt werden die Spalten „steuerlich absetzbarer Beitrag“ für Kranken- und für Pflegeversicherung. Die Spalten „arbeitgeberzuschussfähig“ gelten nur für einen steuerfreien Zuschuss. Krankentagegeld und Wahlleistungen zählen nicht mit.
nur_wenn: krankenversicherung == privat
```

```yaml schwarm:frage
id: steuerpflichtiger_kv_zuschuss_monat
typ: zahl
ebene: stamm
einheit: Euro
frage: Zahlt die Gesellschaft dir einen Zuschuss zur Kranken- oder Pflegeversicherung, und wenn ja, wie viel im Monat?
erklaerung: 0 eintragen, wenn es keinen gibt.
```

```yaml schwarm:frage
id: geburtsjahr
typ: zahl
ebene: stamm
frage: In welchem Jahr bist du geboren?
erklaerung: Ab dem Jahr nach dem 64. Geburtstag gibt es den Altersentlastungsbetrag.
```
