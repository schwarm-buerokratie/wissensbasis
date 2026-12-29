# Unterlagen

Welche Unterlagen der Agent für die Lohnabrechnung braucht, woher sie kommen und wann sie fällig sind ([Entscheidung 0011](../../entscheidungen/0011-unterlagen.md)). Nachweise in `fristen-nachweise.md` sagen, was aufzubewahren ist. Diese Liste sagt, was hereinkommen muss, damit gerechnet und jede Änderung erkannt werden kann.

So nutzt der Agent die Liste:

- **Zu Beginn** fragt er nach allen Unterlagen mit `takt: einmalig` und `takt: anlass`, die für die Person gelten (`gilt_fuer`), und sagt bei jeder, wofür er sie braucht. Fehlt eine, notiert er das im Verlauf der Akte.
- **Unterlagen mit `takt: anlass` und `jaehrlich` bringt die Person,** sobald sie da sind. Das vereinbart der Agent zu Beginn einmal und erinnert nicht jeden Monat daran. Abgesichert wird nur, wo Vergessen teuer wird (Tantieme, siehe `jahresabschluss`).
- **Jeden Monat** fragt er nach den Unterlagen mit `takt: monatlich`, bevor er rechnet. `uv run werkzeuge/lohnangaben.py <akte>/personen/<nr>/angaben JJJJ-MM --aenderungen` nennt die fälligen: alle mit `takt: monatlich` und die mit `takt: jaehrlich` in ihrem `faellig_monat`, jeweils nur, wenn `nur_wenn` zutrifft. Eine neue Unterlage ist der häufigste Grund für einen neuen Stand in `angaben/stammdaten.yaml`.
- **Der Weg ist austauschbar.** Ob die Person eine Datei herunterlädt und übergibt oder der Agent sie über einen persönlichen Zugang abruft, entscheidet die Person. In der Akte landet die Unterlage unter `belege/unterlagen/` mit Herkunft, der neue Stand nennt sie im `beleg`.
- **Was das Modul nicht rechnet** (`luecke`), fragt er trotzdem ab, damit die Grenze früh auffällt.

Die Liste gilt für Lohnabrechnung allgemein. `gilt_fuer: ggf` betrifft nur den beherrschenden Gesellschafter-Geschäftsführer, `beschaeftigte` nur andere Arbeitnehmer, `alle` beide. Dieses Modul rechnet nur Fall A (Konzept), Unterlagen für Beschäftigte stehen hier als Vorrat für ein späteres Modul. `herkunft: erfahrung` heißt: aus einem echten Fall, verallgemeinert. `herkunft: recherche` heißt: allgemein bekannt, aber an keinem Fall dieses Moduls erprobt.

## Vertrag und Gesellschaft

```yaml schwarm:unterlage
id: arbeitsvertrag
was: Arbeitsvertrag oder Geschäftsführervertrag mit allen Nachträgen
gilt_fuer: alle
wofuer: [bruttolohn_monat, steuerfreier_sachbezug_monat, sachbezug, steuerpflichtiger_kv_zuschuss_monat, sonstiger_bezug, arbeitnehmer.eintritt]
zufuehrung: person
wege: [Kopie oder Scan von der Person]
takt: anlass
wann: zu Beginn und bei jedem Nachtrag
nachweis: geschaeftsfuehrervertrag
herkunft: erfahrung
erfahrung: Nach Nachträgen ausdrücklich fragen. Eine Erhöhung des Sachbezugs von 44 € auf 50 € stand nur in einem Zusatz, nicht im Vertrag. Klauseln zu Tantieme, Dienstwagen, Pensionszusage oder Entgeltumwandlung zeigen früh, ob der Fall noch ins Modul passt.
```

```yaml schwarm:unterlage
id: verguetungsbeschluss
was: Gesellschafterbeschluss zu Gehalt, Gehaltsänderung oder Tantieme
gilt_fuer: ggf
wofuer: [bruttolohn_monat, sonstiger_bezug]
zufuehrung: person
wege: [Niederschrift von der Person]
takt: anlass
wann: vor jeder Änderung der Vergütung, bei der Feststellung des Jahresabschlusses
nachweis: geschaeftsfuehrervertrag
herkunft: recherche
erfahrung: Beim beherrschenden Gesellschafter muss die Vergütung im Voraus klar vereinbart sein, sonst droht eine verdeckte Gewinnausschüttung. Einen neuen Stand mit Gehaltsänderung erst mit Beschluss im Beleg eintragen.
```

```yaml schwarm:unterlage
id: gesellschafterliste
was: Gesellschafterliste und Gesellschaftsvertrag
gilt_fuer: ggf
wofuer: [fall.rechtsform, fall.beteiligung_prozent, fall.sperrminoritaet]
zufuehrung: abruf_offen
wege: [Registerordner im Handelsregister, Kopie von der Person]
takt: anlass
wann: zu Beginn und bei jeder Änderung der Beteiligung
nachweis: gesellschafterliste
herkunft: recherche
erfahrung: Die Gesellschafterliste ist im Handelsregister frei abrufbar. Eine Sperrminorität steht nur im Gesellschaftsvertrag, nicht in der Liste.
```

```yaml schwarm:unterlage
id: jahresabschluss
was: Festgestellter Jahresabschluss mit Feststellungsbeschluss
gilt_fuer: ggf
wofuer: [sonstiger_bezug, fall.tantieme]
zufuehrung: person
wege: [Kopie von der Person, Steuerbüro]
takt: jaehrlich
wann: sobald der Abschluss festgestellt ist
herkunft: erfahrung
erfahrung: Für die Tantieme des beherrschenden Gesellschafters zählt das Datum der Feststellung, nicht das der Zahlung. Die Person bringt den Abschluss, sobald er festgestellt ist. Der Agent trägt die Feststellung mit Tantieme, auch 0, als `jahresabschluss` in die Monatsdatei ein, daraus ergibt sich der Fälligkeitsmonat. Liegt im Dezember noch keine Feststellung des Vorjahres vor, hält die Änderungsanzeige an. Das Unternehmensregister hilft dafür nicht, die Offenlegung kommt spät und nennt das Datum nicht. Ein Verlustvortrag kann die Tantieme auf null bringen, dann fällt in der Lohnabrechnung nichts an.
```

```yaml schwarm:unterlage
id: tantiemeberechnung
was: Berechnung der Tantieme oder einer anderen Einmalzahlung
gilt_fuer: alle
wofuer: [sonstiger_bezug]
zufuehrung: person
wege: [Berechnung der Person oder des Steuerbüros]
takt: jaehrlich
wann: mit dem Jahresabschluss, bei Beschäftigten mit der Zahlung
herkunft: erfahrung
erfahrung: Bezeichnung mit Wirtschaftsjahr („Tantieme 2026“), versteuert wird im Monat des Zuflusses. Wurde eine Tantieme früherer Jahre schon versteuert und erst später ausgezahlt, ist bei der Zahlung nichts mehr zu tun. Das vorher am Lohnjournal des Steuerbüros prüfen.
```

## Steuermerkmale

```yaml schwarm:unterlage
id: elstam
was: Abgerufene ELStAM und die monatliche Änderungsliste
gilt_fuer: alle
wofuer: [steuerklasse, kinderfreibetraege, kirchensteuer, freibetrag_monat, hinzurechnung_monat, pkv_basisbeitrag_monat, elstam_abruf]
zufuehrung: abruf_persoenlich
wege: [Mein ELSTER mit dem Organisationskonto der Gesellschaft, Ausdruck oder Datei von der Person]
takt: monatlich
wann: vor jeder Abrechnung, die Änderungsliste kommt monatlich
nachweis: elstam_ausdruck
herkunft: erfahrung
erfahrung: Die wichtigste Quelle für Änderungen. Automatisch abrufen kann nur beim Finanzamt registrierte Software, für Agenten bleibt der Weg über die Person. Vor dem ersten Abruf braucht die Gesellschaft das Organisationskonto (Aktivierungsbrief per Post, rund zwei Wochen) und muss die Person anmelden. Eine Abweichung im ersten Abruf korrigiert den ersten Stand, solange nichts gebucht ist.
```

```yaml schwarm:unterlage
id: pkv_beitragsmitteilung
was: Mitteilung der privaten Krankenversicherung zu den Beiträgen für die ELStAM
gilt_fuer: alle
wofuer: [pkv_basisbeitrag_monat]
zufuehrung: person
wege: [Brief oder Kundenportal der Versicherung]
takt: jaehrlich
nur_wenn: krankenversicherung == privat
wann: im Dezember für das Folgejahr
herkunft: erfahrung
erfahrung: Die Werte kommen auch über die ELStAM, die Mitteilung ist aber früher da. Zusammengezählt werden die Spalten „steuerlich absetzbarer Beitrag“ für Kranken- und Pflegeversicherung, nicht „arbeitgeberzuschussfähig“. Für Jahre vor 2026 gibt es keine solche Meldung, dann aus der alten Abrechnung zurückrechnen und als solches kennzeichnen.
```

```yaml schwarm:unterlage
id: persoenliche_ereignisse
was: Mitteilung der Person über Heirat, Geburt, Kirchenaustritt, Umzug oder Wechsel der Krankenversicherung
gilt_fuer: alle
wofuer: [steuerklasse, kinderfreibetraege, kirchensteuer, krankenversicherung, arbeitnehmer]
zufuehrung: person
wege: [Mitteilung der Person]
takt: anlass
wann: sobald es feststeht, möglichst vor dem Monat, in dem es wirkt
herkunft: recherche
erfahrung: Steuermerkmale aus so einer Mitteilung nicht selbst eintragen. Sie sind eine Ankündigung, der Wert kommt mit dem nächsten ELStAM-Abruf. Anschrift und Krankenversicherung trägt der Agent als neuen Stand ein.
```

```yaml schwarm:unterlage
id: lohn_vorbeschaeftigung
was: Lohnsteuerbescheinigung oder Angaben zu Arbeitslohn aus einem früheren Dienstverhältnis im selben Jahr
gilt_fuer: alle
wofuer: [sonstiger_bezug]
zufuehrung: person
wege: [Ausdruck der Lohnsteuerbescheinigung von der Person]
takt: anlass
wann: bei Beginn im Lauf des Jahres, wenn im Jahr ein sonstiger Bezug fließt
herkunft: recherche
erfahrung: Das Werkzeug leitet den Jahresarbeitslohn nur aus dem eigenen Lohnjournal ab. Ist früherer Arbeitslohn bekannt, `jahresarbeitslohn` selbst eintragen.
```

## Finanzamt und Zahlung

```yaml schwarm:unterlage
id: finanzamt_schreiben
was: Schreiben des Finanzamts zur Lohnsteuer der Gesellschaft
gilt_fuer: alle
wofuer: [anmeldezeitraum, Zahlungsweg]
zufuehrung: person
wege: [Brief an die Gesellschaft, Postfach in Mein ELSTER]
takt: anlass
wann: bei jedem Schreiben, etwa zum Anmeldezeitraum, zum Lastschriftverfahren, mit Rückfragen oder einer Prüfungsanordnung
herkunft: erfahrung
erfahrung: Ein Ausschluss vom Lastschriftverfahren stand nur in den Betriebsunterlagen, nicht in der Akte, und ein Agent empfahl deshalb die Lastschrift. Solche Schreiben gehören in die Akte oder unter `betrieb:` in `akte.yaml` (Entscheidung 0009).
```

```yaml schwarm:unterlage
id: kontoauszug_gehalt
was: Kontoauszug mit der Gehaltszahlung und der Zahlung der Lohnsteuer
gilt_fuer: alle
wofuer: [zahltag]
zufuehrung: abruf_persoenlich
wege: [Bankkonto der Gesellschaft, Auszug von der Person]
takt: monatlich
wann: nach der Zahlung, vor dem Buchen
herkunft: erfahrung
erfahrung: Gebucht wird mit dem Zahltag laut Kontoauszug. Zahlungslisten eines Steuerbüros tragen oft nur ihr Erstelldatum, keinen Zahltag. Bei einem Dauerauftrag prüfen, wie die Bank Monate ohne den Ausführungstag behandelt.
```

```yaml schwarm:unterlage
id: uebertragungsprotokoll
was: Übertragungsprotokoll der Lohnsteuer-Anmeldung
gilt_fuer: alle
wofuer: [Abschluss des Monats]
zufuehrung: abruf_persoenlich
wege: [Mein ELSTER, PDF von der Person]
takt: monatlich
wann: nach dem Absenden
nachweis: uebertragungsprotokoll
herkunft: erfahrung
```

```yaml schwarm:unterlage
id: sachbezug_nachweis
was: Rechnung oder Report des Anbieters zum Sachbezug
gilt_fuer: alle
wofuer: [steuerfreier_sachbezug_monat, sachbezug]
zufuehrung: abruf_persoenlich
wege: [Kundenportal des Anbieters, Buchhaltung der Gesellschaft]
takt: monatlich
nur_wenn: steuerfreier_sachbezug_monat > 0
wann: mit der Rechnung des Anbieters
nachweis: lohnkonto
herkunft: erfahrung
erfahrung: Bei einer beschäftigten Person reicht die monatliche Rechnung als Einzelnachweis, wenn sie Gutschein, Wert und Monat nennt. Die Gebühr des Anbieters zahlt die Gesellschaft zusätzlich, sie gehört nicht zum Sachbezug.
```

## Übergang vom Steuerbüro

```yaml schwarm:unterlage
id: altunterlagen
was: Verdienstabrechnungen, Lohnsteuer-Anmeldungen und kumuliertes Lohnjournal des Vorjahres vom bisherigen Steuerbüro oder Lohnprogramm
gilt_fuer: alle
wofuer: [Vorjahresprobe, fall.lohnsteuer_vorjahr]
zufuehrung: person
wege: [Download aus dem Portal des Steuerbüros, Weitergabe durch die Person]
takt: einmalig
wann: vor dem ersten eigenen Monat
herkunft: erfahrung
erfahrung: Das kumulierte Lohnjournal zum Dezember, einige Verdienstabrechnungen und die Anmeldungen reichen. Buchungsbelege und Zahlungslisten braucht die Probe nicht. Den PKV-Basisbeitrag enthalten die Unterlagen nicht. Beim Steuerbüro klären, bis wann es die ELStAM abruft und wer die Lohnsteuerbescheinigung des Vorjahres übermittelt.
```

## Nur für andere Beschäftigte

```yaml schwarm:unterlage
id: personalfragebogen
was: Personalfragebogen mit Steuer-ID, Sozialversicherungsnummer, Krankenkasse, weiteren Beschäftigungen, Kindern und Schwerbehinderung
gilt_fuer: beschaeftigte
wofuer: [arbeitnehmer, Meldungen zur Sozialversicherung, Beitragsgruppen]
zufuehrung: person
wege: [Fragebogen, den die beschäftigte Person ausfüllt]
takt: einmalig
wann: vor der ersten Abrechnung, Änderungen anlassbezogen
luecke: weitere-beschaeftigte
herkunft: recherche
```

```yaml schwarm:unterlage
id: elterneigenschaft
was: Nachweis der Elterneigenschaft und der Zahl der Kinder unter 25 Jahren
gilt_fuer: beschaeftigte
wofuer: [pv_kinderlos_zuschlag, pv_kinderabschlaege]
zufuehrung: person
wege: [Geburtsurkunde oder vergleichbarer Nachweis]
takt: anlass
wann: bei Beginn und bei jedem weiteren Kind
luecke: weitere-beschaeftigte
herkunft: recherche
erfahrung: Für andere Beschäftigte. Bei freiwillig gesetzlich versicherten Geschäftsführern hängt die Vorsorgepauschale ebenfalls davon ab, das deckt die Lücke freiwillig-gesetzlich-versichert ab.
```

```yaml schwarm:unterlage
id: arbeitszeit
was: Aufzeichnung der Arbeitszeit, Urlaub, Krankheit, Elternzeit und Mutterschutz
gilt_fuer: beschaeftigte
wofuer: [abweichend, Meldungen zur Sozialversicherung]
zufuehrung: person
wege: [Stundenzettel, Zeiterfassung, elektronische Arbeitsunfähigkeitsbescheinigung über die Krankenkasse]
takt: monatlich
wann: vor jeder Abrechnung
luecke: weitere-beschaeftigte
herkunft: recherche
```

```yaml schwarm:unterlage
id: aufenthaltstitel
was: Aufenthaltstitel mit Erlaubnis zur Beschäftigung
gilt_fuer: beschaeftigte
wofuer: [Beginn der Beschäftigung]
zufuehrung: person
wege: [Kopie von der beschäftigten Person]
takt: einmalig
wann: vor Beginn, bei befristeten Titeln vor Ablauf erneut
luecke: weitere-beschaeftigte
herkunft: recherche
```

## Was das Modul nicht rechnet

```yaml schwarm:unterlage
id: sonderverguetung_vertraege
was: Verträge zu Dienstwagen, betrieblicher Altersversorgung, Entgeltumwandlung oder vermögenswirksamen Leistungen
gilt_fuer: alle
wofuer: [Prüfung, ob der Fall ins Modul passt]
zufuehrung: person
wege: [Kopie von der Person]
takt: anlass
wann: zu Beginn und bei Abschluss eines solchen Vertrags
luecke: sonderverguetungen
herkunft: recherche
```

```yaml schwarm:unterlage
id: pfaendung
was: Pfändungs- und Überweisungsbeschluss
gilt_fuer: alle
wofuer: [Auszahlungsbetrag]
zufuehrung: person
wege: [Zustellung an die Gesellschaft]
takt: anlass
wann: sofort bei Zustellung, die Gesellschaft ist Drittschuldnerin
herkunft: recherche
erfahrung: Ändert nicht die Lohnsteuer, aber den Auszahlungsbetrag. Das Modul rechnet keine Pfändung, dann an ein Steuerbüro oder eine Fachperson verweisen.
```
