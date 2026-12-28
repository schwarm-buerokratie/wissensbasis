# 0012 Szenarien: Abläufe über die Zeit aus dem Umfang des Moduls ableiten

- **Stand:** Angenommen am 28.12.2026. Umgesetzt am selben Tag: Quelle § 41c EStG und neue Lücken, Blocktypen in `pruefen.py`, Standardpersonen, erster Katalog für das Lohnmodul, Ablaufwerkzeug `werkzeuge/szenarien.py`. Offen: Zählung der Pflichtkombinationen nach Abschnitt 4
- **Anlass:** Die Fehler der letzten Tage lagen alle in Abläufen über mehrere Monate oder über den Jahreswechsel. Eine Korrektur ab dem ersten Monat ließ sich nicht erfassen. Die Prüfung auf veraltete Monate verglich Soli und Kirchensteuer nicht. Eine Dezember-Korrektur fehlte im DLS-Bestand des Folgejahres. Gefunden wurden sie, weil gezielt nachgefragt wurde, nicht durch die Tests. Die Tests schreibt bisher derselbe Agent, der den Code schreibt, und der einzige echte Fall ist der der Modulpatin. Beides prüft, was das Werkzeug ohnehin tut.
- **Ergänzt:** [0001](0001-modulformat-erster-entwurf.md) (Blocktypen), [0006](0006-herkunft-und-nachpruefbarkeit.md) (Lücken, Herkunft), [0007](0007-abdeckung-aus-echten-faellen.md) (echte Fälle), [0010](0010-angaben-mit-gueltigkeit.md) (Stände und Monate), [0011](0011-unterlagen.md) (Unterlagen).

## Ausgangslage

Ein Modul wird heute auf drei Arten geprüft:

| Art | Prüft | Erwartung kommt aus | Zeit |
|---|---|---|---|
| Testfall (`testfaelle/`) | Regeln: passt das Modul, welche Weiche greift | der Regel und ihrer Quelle | ein Zeitpunkt |
| Rechenfall (`rechenfaelle/`) | Beträge | einem amtlichen Rechner (BMF-Testschnittstelle) | ein Monat |
| Abdeckung (`abdeckung.md`) | ob echte Fälle getroffen werden | dem Ergebnis von Steuerbüro, Programm oder Behörde | ein Jahr, nur Summen |

Was fehlt, ist der Ablauf: Ein Stand gilt, Monate werden gebucht und angemeldet, dann ändert sich etwas, und es ist entscheidend, wann das bekannt wird. Für Abläufe gibt es kein amtliches Orakel. Und es gab keine Regel, welche Abläufe ein Modul prüfen muss. Was getestet wurde, hing davon ab, was dem Agenten gerade einfiel.

## Entscheidungen

### 1. Szenarien sind die vierte Prüfart

Ein Szenario ist eine Folge von Ereignissen über mehrere Monate, bei Bedarf über den Jahreswechsel, mit einer Erwartung in Fachbegriffen: welche Änderung erkannt wird, welcher Monat gesperrt ist, in welcher Anmeldung eine Differenz landet, welche Sätze im Export stehen, wann das Werkzeug ablehnt oder auf ein Steuerbüro verweist.

Szenarien ersetzen weder Test- noch Rechenfälle. Beträge sichern weiter die Rechenfälle gegen den amtlichen Rechner. Ein Szenario erwartet keine Beträge von Hand. Wo ein Betrag zählt, erwartet es eine Beziehung (die Differenz ist neu minus alt, der Soli ist größer null) oder verweist auf einen Rechenfall.

### 2. Der Umfang kommt zuerst

Welche Szenarien ein Modul braucht, folgt aus seinem erklärten Umfang. Den gibt es schon: `grenzen:` in `modul.yaml`, die Lücken in `luecken.md` und beim Rechner der Abschnitt „Programmumfang und Grenzen“ (§ 87c AO). Daraus ergeben sich drei Zonen:

| Zone | Bedeutung | Was das Szenario erwartet |
|---|---|---|
| `innen` | Das Modul deckt den Fall ab | richtiger Ablauf |
| `grenze` | Das Werkzeug rechnet, aber ungeprüft oder unter Vorbehalt | Warnung oder Halt mit Bestätigung, Hinweis auf die Lücke |
| `aussen` | Das Modul deckt den Fall nicht ab | Ablehnung oder Verweis, nie stilles Weiterrechnen |

Jede Klasse einer Dimension (Abschnitt 3) trägt ihre Zone. Klassen mit `grenze` oder `aussen` nennen die Lücke, die das begründet. Gibt es keine, fehlt sie in `luecken.md` und wird dort angelegt. So wird beim Aufstellen der Dimensionen sichtbar, wo der Umfang noch unklar ist. Wächst der Umfang, wandert eine Klasse von `aussen` nach `innen` und bekommt neue Szenarien. Neuer Code allein schafft keine.

### 3. Dimensionen kommen aus festen Quellen

Ein Szenario kombiniert Klassen aus Dimensionen. Jede Dimension nennt die Quelle, aus der ihre Klassen stammen. Eine Klasse ohne Quelle gibt es nicht.

| Dimension | Quelle im Modul | Was eine Klasse ist |
|---|---|---|
| Merkmale | Fragen mit `ebene: stamm` | ein Wertebereich, in dem sich das Werkzeug gleich verhält (Äquivalenzklasse) |
| Ereignisse | Unterlagen mit `takt: anlass` oder `jaehrlich`, Ereignisse der Monatsdatei (0010), beobachtete Rechtsänderungen | eine Art von Änderung |
| Zeitpunkt der Kenntnis | Regeln zur Korrektur und ihre Quellen | wann die Änderung bekannt wird, gemessen an dem, was schon gebucht, angemeldet oder bescheinigt ist |
| Zeitraum | Regeln zum Anmeldezeitraum, Fristen | monatlich, vierteljährlich, jährlich, Beginn oder Ende im Jahr, Jahreswechsel |
| Grenzwerte | Gesetz, Programmablaufplan, Regeln | ein Schwellenwert, geprüft knapp darunter und knapp darüber |
| Amtliche Beispiele | Beispiele von BZSt, BMF, LStR und LStH | ein Beispiel ist ein Szenario |
| Erfahrung | Stolpersteine, Abdeckung (0007) | ein Fehler, der wirklich passiert ist |

Der echte Fall einer Person ist keine Quelle für Klassen. Er bestätigt über die Abdeckung, dass eine Kombination in der Wirklichkeit vorkommt. Stolpersteine sind verallgemeinert und deshalb eine Quelle.

Die Dimension „Zeitpunkt der Kenntnis“ ist für jedes Modul mit wiederkehrenden Meldungen Pflicht. Dort lagen alle bisher gefundenen Ablauffehler.

### 4. Die Breite steht in Regeln

Alle Kombinationen sind nicht machbar. Ein Katalog ist breit genug, wenn er diese Regeln erfüllt:

1. **Jede Klasse** jeder Dimension kommt in mindestens einem Szenario vor.
2. **Jedes Ereignis mit jedem Zeitpunkt der Kenntnis**, der für es möglich ist.
3. **Jedes Paar** aus zwei Klassen verschiedener Dimensionen kommt mindestens einmal vor (paarweise Abdeckung). Die meisten Fehler durch Wechselwirkung entstehen zwischen zwei Faktoren. Paarweise Abdeckung findet sie mit einem Bruchteil der Szenarien, die alle Kombinationen bräuchten.
4. **Jeder Grenzwert** wird auf beiden Seiten geprüft.
5. **Jede Klasse mit `grenze` oder `aussen`** hat ein Szenario, das Warnung oder Ablehnung erwartet.
6. **Jedes amtliche Beispiel**, das den Umfang berührt, ist ein Szenario.
7. **Jeder Stolperstein**, den ein Werkzeug erkennen kann, hat ein Szenario, in dem es ihn erkennt.

Paare, die nicht zusammen vorkommen können oder nichts aussagen, stehen mit Grund unter `ausgelassen` (zum Beispiel „Anmeldezeitraum jährlich und rückwirkend im Quartal: gibt es nicht“). Ein Werkzeug zählt, wie viele der Pflichtkombinationen abgedeckt sind, und nennt die fehlenden.

### 5. Format: `szenarien.md` mit zwei Blocktypen

Jedes Modul mit Werkzeugen bekommt `module/<id>/szenarien.md`. Oben stehen die Dimensionen:

```yaml schwarm:dimension
id: kenntnis
quelle: [estg-41c]
klassen:
  - {id: im_voraus, zone: innen, was: vor der Abrechnung des betroffenen Monats}
  - {id: rueckwirkend_im_jahr, zone: innen, was: betroffene Monate sind gebucht und angemeldet}
  - {id: ab_erstem_monat, zone: innen, was: die Änderung gilt ab dem ersten gebuchten Monat}
  - {id: ueber_jahreswechsel, zone: grenze, luecke: korrektur-nach-jahresende, was: Vorjahr betroffen, Lohnsteuerbescheinigung noch nicht übermittelt}
  - {id: nach_bescheinigung, zone: grenze, luecke: korrektur-nach-bescheinigung, was: Lohnsteuerbescheinigung schon übermittelt}
grenzwerte: []
```

Darunter die Szenarien:

```yaml schwarm:szenario
id: kind-spaet-gemeldet
ausgedacht: true
zone: innen
klassen: {kinderfreibetraege: null_auf_eins, ereignis: kind, kenntnis: rueckwirkend_im_jahr, zeitraum: monatlich}
quellen: [estg-41c]
ablauf:
  - {stand: {ab: 2027-01, bruttolohn_monat: 5000, steuerklasse: 1, kirchensteuer: ev, kinderfreibetraege: 0}}
  - {buchen: 2027-01..2027-04}
  - {stand: {ab: 2027-03, kinderfreibetraege: 1, beleg: elstam-2027-05}}
  - {abrechnen: 2027-05}
erwartet:
  aenderung_erkannt: [kinderfreibetraege]
  veraltet: [2027-03, 2027-04]
  gesperrt: 2027-05
  differenz_in_anmeldung: 2027-05
  dls_neuer_stammsatz: {fuer: 2027-03, anmeldezeitraum: 2027-05}
```

Das Beispiel zeigt nur das Format, die Erwartungen sind noch nicht gegen die Quellen geprüft. Welche Schlüssel unter `erwartet` erlaubt sind, legt jedes Modul in `szenarien.md` fest, damit die Erwartungen fachlich bleiben und nicht die Ausgabe eines Werkzeugs nachbilden. Die Werte sind ausgedacht wie in Testfällen (`ausgedacht: true`).

`pruefen.py` prüft beide Blocktypen, löst Lücken und Quellen auf, zählt die Pflichtkombinationen nach Abschnitt 4 und lässt die Szenarien in einer frischen Akte gegen die Werkzeuge laufen.

### 6. Wer den Katalog schreibt und woher die Erwartung kommt

- Die **Dimensionen** stellt die Patin auf, mit Agent. Sie sind eine Aussage über den Umfang und gehören zum Modul wie `grenzen:`.
- Die **Szenarien** schreibt ein Agent, der den Code nicht gelesen hat. Er bekommt das Modul ohne `werkzeuge/`, die Quellen und diese Entscheidung. So prüfen die Szenarien das Modul und nicht die Umsetzung.
- Die **Erwartung** kommt aus einer Quelle oder Regel des Moduls, nie aus einem Lauf des Werkzeugs. Wo das Recht offen ist, entscheidet die Patin und hält es als Regel oder Lücke fest.
- **Widersprechen sich Szenario und Werkzeug**, hat keine Seite automatisch recht. Die Quelle entscheidet. Lag das Werkzeug falsch, wird es behoben. Lag das Szenario falsch, wird es berichtigt und der Grund steht in einer Zeile `geklaert:` im Block.

### 7. Gilt für alle Module

Die Methode steht im Skill `modul-bauen` als eigener Schritt nach Regeln und Unterlagen und vor dem Bau der Werkzeuge. Module ohne Werkzeuge brauchen keine Szenarien, ihre Dimensionen helfen aber trotzdem, den Umfang zu schärfen.

## Anwendung auf das Lohnmodul

Erste Fassung der Dimensionen für `lohnsteuer-anmeldung`. Sie wird mit der Umsetzung nach `szenarien.md` übernommen.

### Merkmale

| Merkmal | Klassen (Zone) | Lücke |
|---|---|---|
| Beteiligung | 100 %, mindestens 50 % (innen); unter 50 % mit Sperrminorität (innen); unter 50 % ohne (aussen) | sozialversicherungsstatus |
| Weitere Beschäftigte | nein (innen); ja (aussen) | weitere-beschaeftigte |
| Steuerklasse | 1, 3 (innen); 2, 4, 5, 6 (innen, Rechner kann es, Fall A selten; bei 4 fragt der Agent nach dem Faktor); 4 mit Faktor (aussen) | faktorverfahren |
| Kirchensteuer | keine; Satz 9 %; Satz 8 % (innen); Kappung (grenze) | kirchensteuer-kappung |
| Kinderfreibeträge | 0; 0,5; 1 und mehr (innen) | |
| Krankenversicherung | privat ohne Zuschuss; privat mit steuerpflichtigem Zuschuss (innen); Zuschuss als steuerfrei eingetragen (innen, Warnung, Stolperstein); freiwillig gesetzlich (grenze) | freiwillig-gesetzlich-versichert |
| Rentenversicherungspflicht | nein (innen); ja (aussen, Regel `modul_passt`) | sozialversicherungsstatus |
| Alter | unter 64; Altersentlastungsbetrag (innen) | |
| Freibetrag oder Hinzurechnung in den ELStAM | keiner (innen); vorhanden (grenze: der Rechner kennt die Felder, geprüft sind sie nicht) | elstam-freibetrag |
| Sachbezug | keiner; steuerfrei bis 50 € (innen); darüber oder Dienstwagen (aussen) | sonderverguetungen |
| Tantieme | keine; laut Vertrag mit Zufluss bei Fälligkeit (innen); Verzicht (aussen) | tantieme-verzicht |
| Sonstige Bezüge außer Tantieme | keine (innen); Weihnachtsgeld, Abfindung (aussen) | sonderverguetungen |
| Anfang | Vorjahr selbst gerechnet; Übergang vom Steuerbüro; erster Lohnmonat im laufenden Jahr (innen) | |

### Ereignisse

Gehaltsänderung, Steuerklassenwechsel, Kind, Kirchenein- oder -austritt, Wechsel der Betriebsstätte in ein Land mit anderem Kirchensteuersatz (der Wohnort zählt nicht), neuer PKV-Beitrag, festgestellter Jahresabschluss mit Tantieme, Eintritt oder Austritt im Jahr, verschobener Zahltag, neuer Programmablaufplan, neuer Anmeldezeitraum zum Jahresbeginn, entdeckter Eingabefehler (zum Beispiel ein falscher Wert aus dem Versicherungsschein), Änderung der Beteiligung (aussen, wenn der GGF nicht mehr beherrschend ist), weitere Beschäftigte kommen hinzu (aussen).

### Zeitpunkt der Kenntnis

Im Voraus, rückwirkend im Jahr, ab dem ersten Monat (innen), über den Jahreswechsel vor der Lohnsteuerbescheinigung (grenze, korrektur-nach-jahresende), nach der Lohnsteuerbescheinigung (grenze, korrektur-nach-bescheinigung). Innerhalb des Jahres unterscheidet § 41c Abs. 1 EStG außerdem, ob der Arbeitgeber korrigieren darf oder muss: bei Fehlern und bei Beiträgen zur privaten Kranken- und Pflegeversicherung (§ 39 Abs. 4 Nr. 4 EStG) muss er, bei anderen rückwirkenden ELStAM darf er. Bei vierteljährlicher und jährlicher Anmeldung kommt dazu: rückwirkend in einem schon angemeldeten Zeitraum.

### Zeitraum und Grenzwerte

- Anmeldezeitraum monatlich, vierteljährlich, jährlich, jeweils an der Schwelle aus § 41a Abs. 2 EStG knapp darunter und darüber.
- Solidaritätszuschlag knapp unter und über der Freigrenze, auch durch eine Tantieme überschritten.
- Steuerfreier Sachbezug genau 50 € und knapp darüber.
- Zufluss am Jahresende: Lohn für Dezember im Januar gezahlt, innerhalb der ersten drei Wochen und danach (R 39b.2 LStR).
- Fälligkeit der Tantieme im Dezember und im Januar.
- Altersentlastungsbetrag im Jahr nach dem 64. Geburtstag.

### Amtliche Beispiele

BZSt-Beispiele zur Korrektur der Arbeitnehmerstammdaten in der DLS (1.1, 1.2, 2). Die Beispiele aus LStR und LStH zu §§ 38a, 39b und 41c EStG sind noch zu sichten.

### Was beim Aufstellen aufgefallen ist

- **§ 41c EStG fehlte in `quellen.md`.** Die Korrekturregeln, auf denen die Dimension „Zeitpunkt der Kenntnis“ steht, waren im Modul nicht belegt. Die Quelle `estg-41c` ist mit Schnappschuss ergänzt.
- **Korrektur über den Jahreswechsel weicht vom Gesetz ab.** Nach § 41c Abs. 3 EStG ist nach Jahresende nachzufordernde Lohnsteuer nach dem Jahresarbeitslohn zu ermitteln, und erstattet wird nur noch im Lohnsteuer-Jahresausgleich. Das Belegwerkzeug korrigiert Vorjahresmonate monatsweise und meldet auch Erstattungen in einer Anmeldung des neuen Jahres an. Bis das behoben ist, steht die Klasse als `grenze` mit der Lücke `korrektur-nach-jahresende`.
- Fünf Lücken sind in `luecken.md` ergänzt: `kirchensteuer-kappung`, `elstam-freibetrag`, `korrektur-nach-jahresende`, `korrektur-nach-bescheinigung` und `rueckwirkende-verguetung` (eine rückwirkende Gehaltserhöhung kann beim beherrschenden GGF eine verdeckte Gewinnausschüttung sein).

Nach den Regeln aus Abschnitt 4 rechne ich für das Lohnmodul mit etwa 40 bis 60 Szenarien. Die genaue Zahl ergibt sich aus der paarweisen Abdeckung, sobald die Dimensionen feststehen.

## Folgen

- Neue Blocktypen `schwarm:dimension` und `schwarm:szenario`, Prüfung und Ablauf in `pruefen.py`, ein Ablaufwerkzeug, das ein Szenario in Stände, Monatsdateien und Aufrufe von `lohnbelege.py` übersetzt.
- Der Trockenlauf über ein Jahr, der bisher nur im Scratchpad lag, wird zu Szenarien.
- Die bisherigen Ablauftests in `werkzeuge/tests/` bleiben als Regressionstests für gefundene Fehler. Neue fachliche Abläufe kommen als Szenario dazu.
- Der Skill `modul-bauen` und seine Vorlage bekommen den Schritt und eine `szenarien.md`.

## Nachtrag 28.12.2026: Standardpersonen

Damit Szenarien nicht nur den beherrschenden Gesellschafter-Geschäftsführer kennen, gibt es modulübergreifend ausgedachte Standardpersonen in [`szenarien/personen.md`](../szenarien/personen.md), Blocktyp `schwarm:person`: Alleingesellschafter, GGF mit Familie, Minderheitsgesellschafter, ledige Vollzeitkraft, Familie mit zwei Kindern, Alleinerziehende in Teilzeit, Minijob, Werkstudent, privat versicherte Fachkraft, beschäftigter Rentner, Zweitjob in Steuerklasse 6.

- Eine Person ist ein Ausgangszustand. Ein Szenario nennt `person: <id>` und ändert von dort aus mit Ereignissen. Die Merkmale einer Person zählen für die paarweise Abdeckung wie Klassen.
- Jede Person trägt je Modul ihre Zone und bei `grenze` oder `aussen` die Lücke. Zusätzliche Breitenregel: Jede Person, die in einem Modul `innen` ist, kommt dort in mindestens einem Szenario vor. Jede, die `aussen` ist, hat dort ein Ablehnungsszenario.
- Personen werden auch für Fälle beschrieben, die heute kein Modul rechnet, wie Unterlagen nach [0011](0011-unterlagen.md) Abschnitt 3. So sind sie da, wenn ein Modul für Arbeitgeber mit Beschäftigten kommt.
- Gesetzliche Grenzen stehen in den Personen nur als Name (Gehaltsband), nicht als Betrag.

## Nachtrag 28.12.2026: Abgleich mit dem ersten Katalog

Der erste Katalog (`module/lohnsteuer-anmeldung/szenarien.md`) hat Fehler in den Tabellen oben gefunden, sie sind dort berichtigt: Rentenversicherungspflicht ist `aussen`, ein als steuerfrei eingetragener Zuschuss ist ein Fehler mit Warnung, für den Kirchensteuersatz zählt die Betriebsstätte, die Drei-Wochen-Frist steht in R 39b.2 LStR. Neu im Modul sind die Quellen § 8 EStG und R 39b.2, R 39b.5 und R 41c.1 LStR sowie die Lücken `andere-rechtsform`, `korrektur-nach-austritt` und `lohn-nach-jahreswechsel`.

## Nachtrag 28.12.2026: Ablaufwerkzeug

`uv run werkzeuge/szenarien.py module/<id>` spielt jedes Szenario in einer frischen, vorübergehenden Akte nach: Stände nach `angaben/stammdaten.yaml`, Buchungen mit `lohnbelege.py`, Export mit `lohn_dls.py`. Jede Erwartung bekommt `ok`, `FEHLER`, `offen` (abweichend, aber das Szenario ist selbst noch offen), `Agent` (betrifft den Agenten oder die Person, etwa eine Rückfrage) oder `fehlt` (das Werkzeug kennt es noch nicht). Wo ein Szenario keinen Korrekturschritt nennt, korrigiert das Ablaufwerkzeug veraltete Monate so, wie das Werkzeug es von sich aus tut. Damit prüft die Erwartung an den Anmeldezeitraum den Standard des Werkzeugs. In Routinemonaten trägt es eine fällige Tantieme ein, wie es der Agent täte. Die Ausgabe nennt Monate, Felder und ids, keine Beträge. Ein Verzeichnis mit eigenen `szenarien`-Dateien, etwa in der Akte, nimmt es genauso (0013).

Der erste Lauf hat 54 von 92 Szenarien bestanden. Die Abweichungen haben fünf Fehler im Werkzeug gezeigt, die behoben sind: Korrektur bei der nächsten Lohnzahlung statt als berichtigte Anmeldung, rückwirkend geänderte Felder ohne Namen, keine Meldung bei einer Änderung ohne Betragswirkung, keine Sperre für Sachbezug über 50 €, andere Einmalzahlungen und Dezemberlohn nach drei Wochen, keine Sperre für Korrekturen nach Jahresende. Dazu kamen drei Fehler im Katalog selbst. Jetzt bestehen alle 92, drei Erwartungen in offenen Szenarien weichen ab, 23 Erwartungen kennt das Werkzeug noch nicht (vor allem die Korrektur nach dem Jahresarbeitslohn und die Anzeige an das Finanzamt), 104 betreffen den Agenten.

## Nicht entschieden

- Ob abgedeckte Pflichtkombinationen eine Bedingung für Reifegrad 2 werden.
- Ob die paarweise Auswahl ein Werkzeug erzeugt oder der Agent sie von Hand aufstellt und das Werkzeug nur zählt.
- Ob Dimensionen, die mehrere Module teilen (Zeitpunkt der Kenntnis, Jahreswechsel), an einen gemeinsamen Ort wandern.
