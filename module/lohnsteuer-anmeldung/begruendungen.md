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
