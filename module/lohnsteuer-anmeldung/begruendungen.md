# Begründungen

Hier steht, warum eine Regel gilt, wenn sie nicht wörtlich in einer Quelle steht ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md)). Jeder Schritt hat einen Beleg mit Fundstelle, einen Verweis auf eine andere Begründung oder ist der Schluss daraus. Die Zitate prüft `werkzeuge/pruefen.py` gegen den abgelegten Wortlaut unter `quellen/`. Was nicht belegt ist, steht unter `offen`.

Die Begründungen sind Auslegungen des Modulautors. Der Modulpate hat sie am 26.12.2026 gegen den abgelegten Wortlaut gelesen und keinen Fehler gefunden, vermerkt unter `geprueft`. Was unter `offen` steht, bleibt trotzdem offen.

## Status des Geschäftsführers

```yaml schwarm:begruendung
id: ggf-status
these: Ein Gesellschafter-Geschäftsführer mit mindestens 50 % der Anteile oder einer echten Sperrminorität ist nicht abhängig beschäftigt und deshalb nicht über die Gesellschaft sozialversichert.
schritte:
  - aussage: Wer mehr als die Hälfte der Anteile hält, bestimmt die Geschicke der Gesellschaft und ist nicht abhängig beschäftigt.
    beleg: {quelle: bsg-2018-ggf, fundstelle: "Pressemitteilung Nr. 14/2018", zitat: "Das ist regelmäßig der Fall, wenn er mehr als 50 % der Anteile am Stammkapital hält (Mehrheitsgesellschafter)."}
  - aussage: Dasselbe gilt bei genau 50 % und bei einer echten Sperrminorität aus dem Gesellschaftsvertrag.
    beleg: {quelle: bsg-2018-ggf, fundstelle: "Pressemitteilung Nr. 14/2018", zitat: "wenn er exakt 50 % der Anteile hält oder bei einer noch geringeren Kapitalbeteiligung kraft ausdrücklicher Regelungen im Gesellschaftsvertrag (Satzung)"}
  - aussage: Die Finanzverwaltung folgt dem und setzt beim beherrschenden Gesellschafter-Geschäftsführer keinen Teilbetrag für die Rentenversicherung an.
    beleg: {quelle: bmf-vorsorgepauschale-2025, fundstelle: "Rn. 11", zitat: "beherrschenden Gesellschafter-Geschäftsführern einer GmbH"}
  - aussage: Daher prüft die Regel `beherrschend` Beteiligung ab 50 % oder Sperrminorität.
    schluss: true
offen: Gelesen ist nur die Pressemitteilung, nicht die Urteilsgründe. Stimmbindungen, Treuhand und Sonderrechte bewertet das Modul nicht; im Zweifel das Statusfeststellungsverfahren der Deutschen Rentenversicherung.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: bsg-2018-ggf, schnappschuss: '5f984e17faf9'}
  - {von: jakobwowy, am: 2026-12-26, gegen: bmf-vorsorgepauschale-2025, schnappschuss: 'fa23a3cf264d'}
```

## Umfang von Fall A

```yaml schwarm:begruendung
id: fall-a-umfang
these: Bekommt nur der beherrschende Gesellschafter-Geschäftsführer Lohn, reicht die Lohnsteuer-Anmeldung über Mein ELSTER, und er darf sie für seine Gesellschaft selbst machen.
schritte:
  - aussage: Arbeitnehmer ist, wer aus einem Dienstverhältnis Arbeitslohn bezieht. Der Geschäftsführer schuldet der Gesellschaft seine Arbeitskraft aus dem Anstellungsvertrag.
    beleg: {quelle: lstdv-1, fundstelle: "Abs. 1 Satz 1", zitat: "Arbeitnehmer sind Personen, die in öffentlichem oder privatem Dienst angestellt oder beschäftigt sind oder waren und die aus diesem Dienstverhältnis oder einem früheren Dienstverhältnis Arbeitslohn beziehen."}
  - aussage: Sozialversichert ist er als beherrschender Gesellschafter nicht, Meldungen an die Sozialversicherung entfallen.
    verweis: ggf-status
  - aussage: Der Vorbehalt für Steuerberater erfasst nur Tätigkeiten in fremden Angelegenheiten. Der Geschäftsführer handelt für seine eigene Gesellschaft.
    beleg: {quelle: stberg-2, fundstelle: "Abs. 2", zitat: "Hilfeleistung in Steuersachen ist jede Tätigkeit in fremden Angelegenheiten im Anwendungsbereich dieses Gesetzes, sobald sie eine rechtliche Prüfung des Einzelfalls erfordert."}
  - aussage: Weitere Beschäftigte, Rentenversicherungspflicht und Sonderbestandteile wie Dienstwagen brauchen Meldungen oder Regeln, die das Modul nicht hat. Deshalb endet es dort.
    schluss: true
offen: Dass der Geschäftsführer bei der Anmeldung für die Gesellschaft keine fremde Angelegenheit besorgt, ist unsere Auslegung (siehe Entscheidung 0006, Abgrenzung zu RDG und StBerG).
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: lstdv-1, schnappschuss: 'c2358ac715ae'}
  - {von: jakobwowy, am: 2026-12-26, gegen: stberg-2, schnappschuss: '8274986141c1'}
```

## Zugang zu Mein ELSTER

```yaml schwarm:begruendung
id: elster-zugang
these: Ohne Organisationszertifikat kann die Gesellschaft nicht anmelden, und es dauert, bis es da ist.
schritte:
  - aussage: Die Anmeldung geht elektronisch nach amtlichem Datensatz.
    beleg: {quelle: estg-41a, fundstelle: "Abs. 1 Satz 2", zitat: "Die Lohnsteuer-Anmeldung ist nach amtlich vorgeschriebenem Datensatz durch Datenfernübertragung zu übermitteln."}
  - aussage: Für Unternehmen gibt es in Mein ELSTER die Registrierung mit Organisationszertifikat. Die Aktivierungsdaten kommen per Post.
    beleg: {quelle: elster-registrierung, fundstelle: "Registrierung, Auswahl Organisation"}
  - aussage: Also zuerst das Zertifikat beantragen und bis dahin beim bisherigen Weg bleiben.
    schluss: true
offen: Die Dauer von etwa zwei Wochen ist ein Erfahrungswert, keine amtliche Angabe. Die ELSTER-Seite ist nur mit dem Hash des Abrufs festgehalten.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-41a, schnappschuss: 'eb874ab7cb71'}
  - {von: jakobwowy, am: 2026-12-26, gegen: elster-registrierung, schnappschuss: '062f49586ab4'}
```

## ELStAM-Abruf beim Wechsel vom Steuerbüro

```yaml schwarm:begruendung
id: elstam-wechsel
these: Die Gesellschaft muss die ELStAM selbst abrufen, sobald sie den Lohnsteuerabzug selbst macht.
schritte:
  - aussage: Der Arbeitgeber ruft die ELStAM bei Beginn des Dienstverhältnisses ab und übernimmt sie ins Lohnkonto.
    beleg: {quelle: estg-39e, fundstelle: "Abs. 4 Satz 2", zitat: "Der Arbeitgeber hat bei Beginn des Dienstverhältnisses die elektronischen Lohnsteuerabzugsmerkmale für den Arbeitnehmer beim Bundeszentralamt für Steuern durch Datenfernübertragung abzurufen"}
  - aussage: Hat er bisher einen Dritten beauftragt, hat sich dieser Dritte für den Abruf authentifiziert, nicht die Gesellschaft.
    beleg: {quelle: estg-39e, fundstelle: "Abs. 4 Satz 6", zitat: "Beauftragt der Arbeitgeber einen Dritten mit der Durchführung des Lohnsteuerabzugs, hat sich der Dritte für den Datenabruf zu authentifizieren"}
  - aussage: In Mein ELSTER meldet die Gesellschaft dafür den Arbeitnehmer an.
    beleg: {quelle: elster-elstam, fundstelle: "ELStAM für Arbeitgeber, Anmeldung von Arbeitnehmern"}
  - aussage: Wechselt der Abruf vom Steuerbüro zur Gesellschaft, braucht es also eine eigene Anmeldung ab einem abgesprochenen Monat.
    schluss: true
offen: Ob das Steuerbüro den Arbeitnehmer vorher abmelden muss oder die neue Anmeldung die alte ablöst, ist nicht an einer amtlichen Stelle geprüft.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-39e, schnappschuss: '70c7220caa76'}
  - {von: jakobwowy, am: 2026-12-26, gegen: elster-elstam, schnappschuss: '18369b06bcdc'}
```

## Zuschuss zur Krankenversicherung

```yaml schwarm:begruendung
id: kv-zuschuss-ggf
these: Beim beherrschenden Gesellschafter-Geschäftsführer ist ein Zuschuss zur Kranken- und Pflegeversicherung steuerpflichtiger Arbeitslohn.
schritte:
  - aussage: Steuerfrei sind Zukunftssicherungsleistungen nur, soweit der Arbeitgeber gesetzlich dazu verpflichtet ist.
    beleg: {quelle: estg-3-62, fundstelle: "§ 3 Nr. 62 Satz 1", zitat: "soweit der Arbeitgeber dazu nach sozialversicherungsrechtlichen oder anderen gesetzlichen Vorschriften oder nach einer auf gesetzlicher Ermächtigung beruhenden Bestimmung verpflichtet ist"}
  - aussage: Die gesetzliche Pflicht zum Zuschuss gilt für Beschäftigte.
    beleg: {quelle: sgb5-257, fundstelle: "Abs. 2 Satz 1", zitat: "bei einem privaten Krankenversicherungsunternehmen versichert sind"}
  - aussage: Der beherrschende Gesellschafter-Geschäftsführer ist kein Beschäftigter im Sinne der Sozialversicherung.
    verweis: ggf-status
  - aussage: Also zahlt die Gesellschaft freiwillig, und der Zuschuss ist steuerpflichtig.
    schluss: true
offen: Ob ein Zuschuss ohne Vereinbarung im Geschäftsführervertrag eine verdeckte Gewinnausschüttung ist, prüft das Modul nicht.
geprueft:
  - {von: jakobwowy, am: 2026-12-26, gegen: estg-3-62, schnappschuss: '94e9d12fcd91'}
  - {von: jakobwowy, am: 2026-12-26, gegen: sgb5-257, schnappschuss: '11f6f0f9dd16'}
```

## Tantieme

```yaml schwarm:begruendung
id: tantieme-zufluss
these: Beim beherrschenden Gesellschafter-Geschäftsführer fließt eine Tantieme, die im festgestellten Jahresabschluss ausgewiesen ist, an ihrem vertraglichen Fälligkeitstag zu, auch ohne Zahlung, solange die Gesellschaft zahlen kann. Ist sie dort nicht ausgewiesen, fließt sie erst mit der Zahlung oder einem Verzicht zu.
schritte:
  - aussage: Die Lohnsteuer entsteht mit dem Zufluss des Arbeitslohns.
    beleg: {quelle: estg-38, fundstelle: "Abs. 2 Satz 2", zitat: "Die Lohnsteuer entsteht in dem Zeitpunkt, in dem der Arbeitslohn dem Arbeitnehmer zufließt."}
  - aussage: Einem beherrschenden Gesellschafter fließt eine eindeutige, unbestrittene und fällige Forderung gegen seine Gesellschaft schon bei Fälligkeit zu, weil er über die Auszahlung selbst bestimmen kann. Das gilt nur für Beträge, die sich beim Einkommen der Gesellschaft ausgewirkt haben.
    beleg: {quelle: bfh-vi-r-20-22, fundstelle: "Leitsatz 1, Rz. 11 und 12"}
  - aussage: Fällig ist die Tantieme nach dem Vertrag. Eine Fälligkeit einen Monat nach Feststellung des Abschlusses ist fremdüblich und wird anerkannt. Verzögert sich die Feststellung, verschieben sich Fälligkeit und Zufluss mit; ein fiktiver Zufluss zum gesetzlichen Fristende tritt nicht ein.
    beleg: {quelle: bfh-vi-r-44-17, fundstelle: "Leitsatz, Rz. 28 bis 39"}
  - aussage: Ist die Gesellschaft bei Fälligkeit zahlungsunfähig, fließt nichts zu. Steht die Fälligkeit im Belieben des Gesellschafters, fließt die Tantieme schon mit der Feststellung zu.
    beleg: {quelle: bfh-vi-r-3-19, fundstelle: "Leitsatz 3, Rz. 17 und 18"}
  - aussage: Ist die Tantieme im festgestellten Abschluss nicht als Verbindlichkeit oder Rückstellung ausgewiesen, greift die Zuflussfiktion nicht, auch wenn sie hätte gebucht werden müssen. Ein Verzicht auf den schon entstandenen Anspruch ist dagegen eine verdeckte Einlage und führt zum Zufluss.
    beleg: {quelle: bfh-vi-r-20-22, fundstelle: "Leitsatz 3, Rz. 19 und 24"}
  - aussage: Die Finanzverwaltung hat ihre abweichende Auffassung von 2014 aufgehoben.
    beleg: {quelle: bmf-2026-05-11, fundstelle: "Satz 1", zitat: "12. Mai 2014 - IV C 2-S 2743/12/10001 - (BStBl I 2014, 860) aufgehoben"}
  - aussage: Daher nennt `tantieme_zufluss` den Fälligkeitstag als Regelfall und den Fall ohne Ausweis als Ausnahme.
    schluss: true
offen: Der Wortlaut der drei BFH-Urteile ist noch nicht abgelegt, weil die Seite des BFH am 27.12.2026 im Wartungsmodus war. Die Aussagen stützen sich auf eine Recherche im Volltext vom selben Tag; die Zitate werden nachgetragen. VI R 3/19 ist nicht amtlich veröffentlicht. Ob § 42 AO greift, wenn die Feststellung gezielt hinausgezögert wird, hat der BFH offengelassen (VI R 44/17 Rz. 40). Das amtliche Lohnsteuer-Handbuch 2026 zeigt in H 38.2 noch das aufgehobene Schreiben.
```

```yaml schwarm:begruendung
id: tantieme-jahresablauf
these: Die Tantieme für ein Geschäftsjahr wird im Folgejahr fällig und dort mit der Lohnabrechnung des Fälligkeitsmonats versteuert. Der Jahresabschluss legt Betrag und Feststellungstag fest, die Lohnabrechnung den Steuerabzug.
schritte:
  - aussage: Die Gesellschafter einer kleinen Gesellschaft beschließen spätestens elf Monate nach Ende des Geschäftsjahres über die Feststellung.
    beleg: {quelle: gmbhg-42a, fundstelle: "Abs. 2 Satz 1", zitat: "bis zum Ablauf der ersten elf Monate des Geschäftsjahrs über die Feststellung des Jahresabschlusses und über die Ergebnisverwendung zu beschließen"}
  - aussage: Mit der Feststellung beginnt die vertragliche Frist bis zur Fälligkeit, und bei Fälligkeit fließt die Tantieme zu.
    verweis: tantieme-zufluss
  - aussage: Als sonstiger Bezug gehört sie in das Kalenderjahr des Zuflusses, nicht in das Jahr, für das sie gezahlt wird.
    beleg: {quelle: estg-38a, fundstelle: "Abs. 1 Satz 3", zitat: "wird in dem Kalenderjahr bezogen, in dem er dem Arbeitnehmer zufließt"}
  - aussage: Angemeldet und abgeführt wird sie mit dem Anmeldungszeitraum, in den der Zufluss fällt.
    beleg: {quelle: estg-41a, fundstelle: "Abs. 1 Satz 1", zitat: "spätestens am zehnten Tag nach Ablauf eines jeden Lohnsteuer-Anmeldungszeitraums"}
  - aussage: Der Ablauf braucht also beides, den festgestellten Abschluss und die Lohnabrechnung im Fälligkeitsmonat.
    schluss: true
offen: Dass die Tantieme als Rückstellung in den Abschluss des Leistungsjahres gehört (§ 249 HGB), ist Bilanzrecht und hier nicht abgelegt. Dass der Alleingesellschafter den Feststellungsbeschluss in einer unterschriebenen Niederschrift festhält, folgt aus § 48 Abs. 3 GmbHG, auch nicht abgelegt.
```

## Jahreslohnsteuer bei der Korrektur nach Jahresende

```yaml schwarm:begruendung
id: jahreslohnsteuer-merkmale
these: Ändern sich Steuerklasse oder Kinderfreibeträge im Lauf des Jahres, wird die Jahreslohnsteuer für eine Korrektur nach Jahresende mit den Merkmalen des letzten Lohnzahlungszeitraums gerechnet. Wechseln Kirche, Versicherungsart oder andere Merkmale der Vorsorgepauschale, rechnet das Modul sie nicht.
schritte:
  - aussage: Nach Ablauf des Jahres ist die nachträglich einzubehaltende Lohnsteuer nach dem Jahresarbeitslohn zu ermitteln, wie, sagt § 41c nicht.
    beleg: {quelle: estg-41c, fundstelle: "Abs. 3 Satz 2", zitat: "ist die nachträglich einzubehaltende Lohnsteuer nach dem Jahresarbeitslohn zu ermitteln"}
  - aussage: Die Lohnsteuer-Richtlinien verlangen dafür, die Jahreslohnsteuer festzustellen und der einbehaltenen gegenüberzustellen, wie im Jahresausgleich.
    beleg: {quelle: lstr-41c-1, fundstelle: "Abs. 6 Satz 1", zitat: "dass die Jahreslohnsteuer festzustellen und durch Gegenüberstellung mit der insgesamt einbehaltenen Lohnsteuer"}
  - aussage: Für den Jahresausgleich legt das Gesetz die Steuerklasse des letzten Lohnzahlungszeitraums fest.
    beleg: {quelle: estg-42b, fundstelle: "Abs. 2 Satz 3", zitat: "nach Maßgabe der Steuerklasse, die für den letzten Lohnzahlungszeitraum des Ausgleichsjahres als elektronisches Lohnsteuerabzugsmerkmal abgerufen"}
  - aussage: Für Soli und Kirchensteuer zählt im Jahresausgleich die als Merkmal gebildete Zahl der Kinderfreibeträge.
    beleg: {quelle: estg-51a, fundstelle: "Abs. 2a Satz 1 und 2", zitat: "beim Jahresausgleich ist die Lohnsteuer maßgebend"}
  - aussage: Einen Jahresausgleich schließt das Gesetz aus, wenn Teile der Vorsorgepauschale nur zeitweise galten oder der Zusatzbeitrag wechselte. Dort gibt es keine Jahresrechnung, an die sich die Korrektur anlehnen könnte.
    beleg: {quelle: estg-42b, fundstelle: "Abs. 1 Satz 3 Nr. 5", zitat: "jeweils nur zeitweise Beträge nach § 39b Absatz 2 Satz 5 Nummer 3 Buchstabe a bis e"}
  - aussage: Das Modul rechnet die Jahreslohnsteuer deshalb mit Steuerklasse und Kinderfreibeträgen des letzten gebuchten Monats und hält bei Wechseln von Kirche, Versicherungsart, Zusatzbeitrag oder Pflegemerkmalen an.
    schluss: true
offen: Dass die Methode des Jahresausgleichs auch für die Nachforderung nach § 41c Abs. 3 Satz 2 gilt, ist Auslegung, weder Gesetz noch Richtlinie sagen es ausdrücklich. Für die Kinderfreibeträge nennt § 51a Abs. 2a Satz 2 keinen Zeitpunkt, der letzte Lohnzahlungszeitraum ist von der Steuerklasse übertragen. Bei einem Kirchenaustritt im Jahr wäre die Kirchensteuer monatsweise zu kürzen, das rechnet das Modul nicht.
```
