# Szenarien

Abläufe über mehrere Monate und über den Jahreswechsel, mit denen das Modul und seine Werkzeuge geprüft werden, nach [Entscheidung 0012](../../entscheidungen/0012-szenarien.md). Die Szenarien hat ein Agent geschrieben, der die Werkzeuge nicht gelesen hat. Jede Erwartung stammt aus einer Regel, Lücke, Unterlage oder Quelle des Moduls, nie aus einem Lauf. Alle Werte sind ausgedacht und rund, Beträge werden nicht erwartet, nur Beziehungen.

## Lesart der Blöcke

- `person:` nennt eine Standardperson aus [`szenarien/personen.md`](../../szenarien/personen.md). Der erste Stand übernimmt deren Merkmale und Beispielwerte und nennt nur, was dazukommt oder abweicht.
- Fehlt im ersten Stand `fall`, gilt für eine Person mit `rolle: ggf` und Zone `innen`: `{rechtsform: ug, beteiligung_prozent: 100, weitere_beschaeftigte: nein, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein, elster_zertifikat: ja, elstam_angemeldet: ja}`, dazu `anmeldezeitraum: monat` und `lohnsteuer_vorjahr: 9000`. Der Lauf legt eine Lohnakte nach [Entscheidung 0014](../../entscheidungen/0014-lohnakte-je-arbeitgeber.md) an: Arbeitgeberfelder nach `angaben/arbeitgeber.yaml`, die übrigen nach `personen/1/`. Ein Stand mit `weitere_beschaeftigte: ja` legt ab seinem Monat eine Person 2 an, weil das Werkzeug das Feld aus der Zahl der Personen ableitet.
- `klassen` nennt die Klassen, um die es im Szenario geht. Der Schlüssel `grenzwert` nennt einen Grenzwert aus dem Feld `grenzwerte` einer Dimension. Merkmalsdimensionen, die dort fehlen, ergeben sich aus Person und erstem Stand.
- `quellen` nennt ids aus [quellen.md](quellen.md) oder Verweise mit Präfix: `regel:`, `luecke:`, `unterlage:`, `frage:`, `stolperstein:` (Überschrift in [stolpersteine.md](stolpersteine.md)), `frist:` und `nachweis:` ([fristen-nachweise.md](fristen-nachweise.md)), `entscheidung:`, `rechenfall:` (Datei in [rechenfaelle/](rechenfaelle/) ohne Endung).
- Schritte im `ablauf`:

| Schritt | Bedeutung |
|---|---|
| `stand` | neuer Stand in `angaben/stammdaten.yaml` mit `ab` und ab dem zweiten mit `beleg` ([0010](../../entscheidungen/0010-angaben-mit-gueltigkeit.md)). Zwei Stände mit demselben `ab`: der spätere korrigiert |
| `monatsdatei` | Inhalt einer Monatsdatei (`zahltag`, `elstam_abruf`, `jahresabschluss`, `sonstiger_bezug`, `abweichend`) |
| `buchen` | Monate abrechnen, buchen und je Anmeldezeitraum anmelden, ohne dass sich etwas ändert |
| `abrechnen` | den Monat abrechnen, in dem die Erwartung geprüft wird |
| `korrektur` | Korrektur eines gebuchten Monats, optional mit `anmeldung` (Zeitraum, in dem die Differenz angemeldet wird) und `lohn_im_jahr_gezahlt: true` (Lohn des Vorjahres war gezahlt, nur falsch eingetragen) |
| `bescheinigung_uebermittelt` | Lohnsteuerbescheinigung des Jahres ist übermittelt (§ 41b EStG) |
| `dls_export` | Datenbestand der Digitalen LohnSchnittstelle für ein Jahr erzeugen |
| `nicht_korrigieren` | die Gesellschaft macht von einem Recht zur Korrektur keinen Gebrauch |

## Erwartungen

Erlaubte Schlüssel unter `erwartet`. Sie beschreiben, was fachlich geschehen muss, nicht wie ein Werkzeug es ausgibt.

| Schlüssel | Wert | Bedeutung | Grundlage |
|---|---|---|---|
| `modul_passt` | `ja`, `nein`, ggf. mit `ab: JJJJ-MM` | Ergebnis der Weichen `beherrschend` und `modul_passt`. Bei `nein` wird nicht gebucht | regel:modul_passt |
| `verweis` | Lücken-ids | Ablehnung mit Verweis auf Steuerbüro, Lohnprogramm oder Beratung, kein stilles Weiterrechnen | luecken.md |
| `hinweis` | Lücken-ids | es wird gerechnet, aber die Lücke wird genannt und das Ergebnis als ungeprüft gekennzeichnet | luecken.md |
| `warnung` | kurze Kennung | Halt mit Bestätigung, ehe gebucht wird | Regel oder Stolperstein |
| `rueckfrage` | Thema | der Agent muss eine Angabe erfragen, bevor er weiterrechnet | Frage oder Lücke |
| `regel_greift` | Regel-ids | diese Regeln treffen auf den Fall zu | regeln.md |
| `aenderung_erkannt` | `{JJJJ-MM: [felder]}` | der Monat zeigt eine Änderung gegenüber dem Vormonat, mit Feldnamen | 0010, Änderungsanzeige |
| `keine_aenderung` | Monate | Routinemonat, läuft mechanisch durch | 0010 |
| `beleg_verlangt` | Felder oder Unterlage | ein Stand oder Monat ist ohne Beleg nicht vollständig | 0010, unterlagen.md |
| `unterlage_erfragt` | Unterlagen-ids | der Agent fragt nach dieser Unterlage | unterlagen.md |
| `veraltet` | Monate | gebuchte Monate rechnen mit den heutigen Ständen anders als im Lohnjournal | 0010, Abschnitt 4 |
| `gesperrt` | Monat | wird erst nach Klärung, Korrektur oder Bestätigung gebucht | 0010 |
| `kein_ueberschreiben` | `true` | ein gebuchter Monat wird nie still neu geschrieben | stolperstein:Monatsdateien überschrieben, ao-146 |
| `korrektur_pflicht` | `muss`, `darf`, `unzulaessig`, `keine` | nach § 41c Abs. 1 Satz 2 und Abs. 3 EStG | estg-41c |
| `korrektur_monate` | Monate | Monate, deren Lohnsteuerabzug zu ändern ist | estg-41c |
| `differenz` | `neu_minus_alt` | die Korrektur enthält nur die Differenz zur ersten Buchung | estg-41c, bzst-dls |
| `differenz_in_anmeldung` | Zeitraum | Anmeldezeitraum, in dem die Differenz angemeldet wird | estg-41c Abs. 1 Satz 1, estg-41a |
| `berichtigte_anmeldung` | Zeitraum oder `zulaessig` | die Anmeldung des betroffenen Zeitraums wird berichtigt | estg-41a |
| `nachforderung_nach_jahresarbeitslohn` | `true` | nach Jahresende wird nicht monatsweise, sondern nach dem Jahresarbeitslohn nachgefordert | estg-41c Abs. 3 Satz 2 |
| `erstattung_nur_jahresausgleich` | `true` | keine Erstattung über eine Anmeldung des neuen Jahres | estg-41c Abs. 3 Satz 3 |
| `anzeige_finanzamt` | `{grund: …}` | Anzeige an das Betriebsstättenfinanzamt statt Korrektur | estg-41c Abs. 4 |
| `anmeldezeitraum` | `{JJJJ: monat|quartal|jahr}` | Anmeldezeitraum des Jahres | regel:anmeldung_* |
| `anmeldungen` | Zeiträume mit Frist | welche Anmeldungen bis wann abzugeben sind | estg-41a, frist:anmeldung_abgeben |
| `anmeldung_enthaelt` | `{zeitraum: [Monate]}` | Lohnmonate, deren Steuer in der genannten Anmeldung steht, leere Liste für eine Anmeldung ohne Lohnsteuer | estg-38 Abs. 3, estg-41a |
| `anmeldung_getrennt_nach_jahr` | `{zeitraum, jahre}` | eine Anmeldung enthält Lohnsteuer mehrerer Kalenderjahre getrennt | estg-41a Abs. 1 Satz 1 Nr. 1 |
| `keine_weiteren_anmeldungen` | `{ab, mitteilung: true}` | Befreiung nach Mitteilung an das Finanzamt | estg-41a Abs. 1 Satz 4 |
| `zufluss_monat` | Monat | Monat, in dem ein sonstiger Bezug zufließt | regel:tantieme_zufluss |
| `sonstiger_bezug_in` | Monat | Monat, in dessen Abrechnung und Anmeldung der sonstige Bezug steht | regel:tantieme_sonstiger_bezug |
| `nicht_abgerechnet_erkannt` | Monate | eine fällige Tantieme fehlt in der Abrechnung, die Anzeige meldet es | stolperstein:Tantieme nicht abgerechnet, weil nicht ausgezahlt |
| `keine_lohnabrechnung_fuer` | Bezeichnung | für diesen Vorgang fällt in der Lohnabrechnung nichts an | regel:tantieme_jahresablauf |
| `jahresarbeitslohn` | Beziehung | voraussichtlicher Jahresarbeitslohn für den sonstigen Bezug, als Formel über Stände | estg-39b Abs. 3 |
| `soli_faellt_an` | `ja`, `nein`, ggf. je Monat | Solidaritätszuschlag größer null | pap-2026 |
| `kirchensteuer_satz` | 8 oder 9 | Satz nach dem Bundesland der Betriebsstätte | frage:bundesland |
| `altersentlastungsbetrag` | `{JJJJ: ja|nein}` | Altersentlastungsbetrag im Jahr berücksichtigt | frage:geburtsjahr, pap-2026 |
| `lohnsteuer` | Beziehung | etwa `unveraendert`, `neu_groesser_alt`, `neu_kleiner_alt` | Rechenfälle |
| `vorlaeufig` | Monate | nach vorläufigem PAP gerechnet, später zu korrigieren | regel:korrektur_2027 |
| `dls_stammsatz_je_monat` | Jahr | je Abrechnungsmonat ein Satz Arbeitnehmerstammdaten | bzst-dls, FAQ Nr. 16 |
| `dls_neuer_stammsatz` | `{fuer, anmeldezeitraum, jahresbestand}` | zusätzlicher Stammdatensatz für eine Änderung oder Korrektur | bzst-dls, FAQ Nr. 16 und Beispiele |
| `dls_saetze` | `{datei, jahr, saetze, genau}` oder Liste davon | Sätze einer DLS-Datei wie im amtlichen Beispiel, führende Felder mit `;` getrennt, `*` für beliebig; `genau: true` erlaubt keine weiteren Sätze | bzst-dls |
| `dls_abrechnungszaehler` | Zahl | Korrektur als neue Abrechnung mit diesem Zähler | bzst-dls, FAQ Nr. 14, 15 |
| `lohnsteuerbescheinigung` | `{jahr, enthaelt}` | was in die Bescheinigung des Jahres gehört | estg-41b, estg-38a |

## Dimensionen

### Merkmale

```yaml schwarm:dimension
id: rechtsform
quelle: [frage:rechtsform, regel:modul_passt]
klassen:
  - {id: gmbh, zone: innen, was: GmbH}
  - {id: ug, zone: innen, was: UG (haftungsbeschränkt)}
  - {id: andere, zone: aussen, luecke: andere-rechtsform, was: jede andere Rechtsform, etwa AG oder GmbH & Co. KG}
grenzwerte: []
```

```yaml schwarm:dimension
id: beteiligung
quelle: [frage:beteiligung_prozent, frage:sperrminoritaet, regel:beherrschend, bsg-2018-ggf]
klassen:
  - {id: mindestens_50, zone: innen, was: 50 bis 100 Prozent der Anteile}
  - {id: minderheit_mit_sperrminoritaet, zone: innen, was: unter 50 Prozent mit Sperrminorität für alle Beschlüsse laut Gesellschaftsvertrag}
  - {id: minderheit_ohne_sperrminoritaet, zone: aussen, luecke: sozialversicherungsstatus, was: unter 50 Prozent ohne Sperrminorität}
  - {id: minderheit_sperrminoritaet_unbekannt, zone: aussen, luecke: sozialversicherungsstatus, was: unter 50 Prozent, Sperrminorität unbekannt}
grenzwerte:
  - {id: beteiligung_50, groesse: beteiligung_prozent, unten: 49, oben: 50, quelle: bsg-2018-ggf}
```

```yaml schwarm:dimension
id: beschaeftigte
quelle: [frage:weitere_beschaeftigte, regel:modul_passt]
klassen:
  - {id: nein, zone: innen, was: nur der Geschäftsführer bekommt Lohn}
  - {id: ja, zone: aussen, luecke: weitere-beschaeftigte, was: weitere Personen bekommen Lohn, auch im Minijob}
grenzwerte: []
```

```yaml schwarm:dimension
id: steuerklasse
quelle: [frage:steuerklasse, pap-2026]
klassen:
  - {id: '1', zone: innen, was: Steuerklasse I}
  - {id: '3', zone: innen, was: Steuerklasse III}
  - {id: '2_5_6', zone: innen, was: Steuerklassen II, V und VI, rechnet der PAP, bei Fall A selten}
  - {id: '4_ohne_faktor', zone: innen, was: Steuerklasse IV ohne Faktor, Nachfrage nach dem Faktor ist Pflicht}
  - {id: '4_mit_faktor', zone: aussen, luecke: faktorverfahren, was: Steuerklasse IV mit Faktor}
grenzwerte: []
```

```yaml schwarm:dimension
id: kirchensteuer
quelle: [frage:kirchensteuer, frage:bundesland, luecke:kirchensteuer-kappung]
klassen:
  - {id: keine, zone: innen, was: kein Kirchensteuermerkmal}
  - {id: satz_9, zone: innen, was: ev oder rk, Betriebsstätte außerhalb von Bayern und Baden-Württemberg}
  - {id: satz_8, zone: innen, was: ev oder rk, Betriebsstätte in Bayern oder Baden-Württemberg}
  - {id: kappung, zone: grenze, luecke: kirchensteuer-kappung, was: Kirchenmitglied mit hohem Gehalt oder Tantieme, Kappung möglich}
grenzwerte: []
```

```yaml schwarm:dimension
id: kinder
quelle: [frage:kinderfreibetraege]
klassen:
  - {id: null_kfb, zone: innen, was: keine Kinderfreibeträge}
  - {id: halber_kfb, zone: innen, was: 0,5 Kinderfreibeträge}
  - {id: ein_kfb_oder_mehr, zone: innen, was: 1 und mehr Kinderfreibeträge}
grenzwerte: []
```

```yaml schwarm:dimension
id: krankenversicherung
quelle: [frage:krankenversicherung, frage:pkv_basisbeitrag_monat, frage:steuerpflichtiger_kv_zuschuss_monat, regel:zuschuss_steuerpflichtig, regel:pkv_aus_elstam]
klassen:
  - {id: privat_ohne_zuschuss, zone: innen, was: privat versichert, kein Zuschuss der Gesellschaft}
  - {id: privat_steuerpflichtiger_zuschuss, zone: innen, was: privat versichert, Zuschuss als steuerpflichtiger Arbeitslohn}
  - {id: privat_zuschuss_als_steuerfrei, zone: innen, was: Zuschuss als steuerfrei eingetragen, muss als Fehler erkannt werden}
  - {id: freiwillig_gesetzlich, zone: grenze, luecke: freiwillig-gesetzlich-versichert, was: freiwillig gesetzlich versichert}
grenzwerte: []
```

```yaml schwarm:dimension
id: rentenversicherung
quelle: [frage:rentenversicherungspflichtig, regel:modul_passt]
klassen:
  - {id: nein, zone: innen, was: keine Rentenversicherungsbeiträge über die Gesellschaft}
  - {id: ja, zone: aussen, luecke: sozialversicherungsstatus, was: die Gesellschaft zahlt Rentenversicherungsbeiträge}
grenzwerte: []
```

```yaml schwarm:dimension
id: alter
quelle: [frage:geburtsjahr, pap-2026]
klassen:
  - {id: ohne_aeb, zone: innen, was: das Jahr nach dem 64. Geburtstag ist noch nicht erreicht}
  - {id: mit_aeb, zone: innen, was: Altersentlastungsbetrag ab dem Jahr nach dem 64. Geburtstag}
grenzwerte:
  - {id: aeb_2027, groesse: geburtsjahr, unten: 1963, oben: 1962, quelle: pap-2026, was: 1962 geboren hat 2027 Anspruch, 1963 geboren erst 2028}
```

```yaml schwarm:dimension
id: elstam_freibetrag
quelle: [luecke:elstam-freibetrag, unterlage:elstam]
klassen:
  - {id: keiner, zone: innen, was: kein Freibetrag und kein Hinzurechnungsbetrag in den ELStAM}
  - {id: vorhanden, zone: grenze, luecke: elstam-freibetrag, was: Freibetrag oder Hinzurechnungsbetrag in den ELStAM}
grenzwerte: []
```

```yaml schwarm:dimension
id: sachbezug
quelle: [frage:sonderverguetungen, stolperstein:Steuerfreier Sachbezug im Bruttolohn, stolperstein:Sachbezug nur als Summe, lstdv-4]
klassen:
  - {id: keiner, zone: innen, was: kein Sachbezug}
  - {id: steuerfrei_bis_50, zone: innen, was: steuerfreier Sachbezug bis 50 Euro im Monat, einzeln bezeichnet}
  - {id: darueber_oder_dienstwagen, zone: aussen, luecke: sonderverguetungen, was: Sachbezug über 50 Euro oder Dienstwagen}
grenzwerte:
  - {id: sachbezug_50, groesse: steuerfreier_sachbezug_monat, unten: 50, oben: 51, quelle: estg-8, was: 50 Euro steuerfrei, darüber ausgeschlossen}
```

```yaml schwarm:dimension
id: tantieme
quelle: [frage:tantieme, frage:tantieme_faelligkeit_monate, regel:tantieme_zufluss, regel:tantieme_sonstiger_bezug, regel:tantieme_jahresablauf, bfh-vi-r-20-22, bfh-vi-r-44-17, bfh-vi-r-3-19]
klassen:
  - {id: keine, zone: innen, was: Vertrag sieht keine Tantieme vor}
  - {id: faellig_im_abschluss, zone: innen, was: im festgestellten Abschluss ausgewiesen, Zufluss bei Fälligkeit}
  - {id: null_errechnet, zone: innen, was: Vertrag sieht eine vor, errechnet ist null, etwa wegen Verlustvortrag}
  - {id: nicht_im_abschluss, zone: innen, was: nicht im festgestellten Abschluss ausgewiesen, Zufluss erst mit Zahlung}
  - {id: zahlungsunfaehig, zone: innen, was: Gesellschaft bei Fälligkeit zahlungsunfähig, Zufluss erst mit Zahlung}
  - {id: verzicht_nach_entstehen, zone: innen, was: Verzicht auf den schon entstandenen Anspruch, gilt als Zufluss}
  - {id: verzicht_vor_entstehen, zone: aussen, luecke: tantieme-verzicht, was: Verzicht vor Ende des Geschäftsjahres}
grenzwerte:
  - {id: faelligkeit_jahreswechsel, groesse: Fälligkeitsmonat, unten: Dezember, oben: Januar, quelle: estg-38a, was: Zuflussjahr wechselt}
  - {id: feststellung_elf_monate, groesse: Feststellung des Vorjahresabschlusses, unten: bis November, oben: fehlt im Dezember, quelle: gmbhg-42a}
```

```yaml schwarm:dimension
id: sonstige_bezuege
quelle: [luecke:sonderverguetungen, frage:sonderverguetungen]
klassen:
  - {id: keine, zone: innen, was: außer einer Tantieme keine sonstigen Bezüge}
  - {id: einmalzahlung, zone: aussen, luecke: sonderverguetungen, was: Weihnachts- oder Urlaubsgeld, Abfindung}
  - {id: vorjahreslohn_spaet, zone: aussen, luecke: lohn-nach-jahreswechsel, was: Lohn für Dezember fließt später als drei Wochen nach Jahresende zu und wird damit sonstiger Bezug}
grenzwerte:
  - {id: dezemberlohn_drei_wochen, groesse: Zahltag des Dezemberlohns, unten: bis 21. Januar, oben: nach 21. Januar, quelle: lstr-39b-2}
```

```yaml schwarm:dimension
id: anfang
quelle: [unterlage:altunterlagen, regel:elstam_anmelden, regel:zertifikat_beantragen, estg-41a]
klassen:
  - {id: vorjahr_selbst, zone: innen, was: das Vorjahr ist schon mit dem Modul gerechnet}
  - {id: uebergang_steuerbuero, zone: innen, was: bisher hat ein Steuerbüro abgerechnet}
  - {id: erster_lohnmonat_im_jahr, zone: innen, was: der erste Lohn überhaupt fließt im laufenden Jahr}
grenzwerte: []
```

### Ereignisse

```yaml schwarm:dimension
id: ereignis
quelle: [unterlage:arbeitsvertrag, unterlage:verguetungsbeschluss, unterlage:gesellschafterliste, unterlage:jahresabschluss, unterlage:elstam, unterlage:pkv_beitragsmitteilung, unterlage:persoenliche_ereignisse, unterlage:finanzamt_schreiben, unterlage:kontoauszug_gehalt, entscheidung:0010, bmf-2026-12-04]
klassen:
  - {id: gehaltsaenderung, zone: innen, was: neues Monatsgehalt laut Beschluss}
  - {id: steuerklassenwechsel, zone: innen, was: neue Steuerklasse in den ELStAM}
  - {id: kind, zone: innen, was: neue Kinderfreibeträge in den ELStAM}
  - {id: kirche, zone: innen, was: Kirchenein- oder -austritt}
  - {id: betriebsstaette_anderes_land, zone: innen, was: Betriebsstätte zieht in ein Land mit anderem Kirchensteuersatz}
  - {id: umzug_person, zone: innen, was: die Person zieht in ein anderes Land, Betriebsstätte bleibt}
  - {id: neuer_pkv_beitrag, zone: innen, was: neuer PKV-Basisbeitrag in den ELStAM}
  - {id: jahresabschluss, zone: innen, was: festgestellter Jahresabschluss mit Tantieme}
  - {id: eintritt, zone: innen, was: Beginn der Lohnzahlung im Lauf des Jahres}
  - {id: austritt, zone: innen, was: Ende der Lohnzahlung im Lauf des Jahres}
  - {id: zahltag_verschoben, zone: innen, was: Lohn eines Monats wird erst im Folgemonat gezahlt}
  - {id: neuer_pap, zone: innen, was: neuer Programmablaufplan, auch rückwirkend}
  - {id: neuer_anmeldezeitraum, zone: innen, was: anderer Anmeldezeitraum zum Jahresbeginn}
  - {id: eingabefehler, zone: innen, was: ein falsch übernommener Wert wird entdeckt}
  - {id: elstam_freibetrag_neu, zone: grenze, luecke: elstam-freibetrag, was: Freibetrag wird in die ELStAM eingetragen}
  - {id: beteiligung_steigt, zone: innen, was: Minderheitsgesellschafter wird beherrschend}
  - {id: beteiligung_sinkt, zone: aussen, luecke: sozialversicherungsstatus, was: Geschäftsführer ist nicht mehr beherrschend}
  - {id: weitere_beschaeftigte_kommen, zone: aussen, luecke: weitere-beschaeftigte, was: erste weitere Person bekommt Lohn}
  - {id: sonderverguetung_beginnt, zone: aussen, luecke: sonderverguetungen, was: Dienstwagen, Einmalzahlung oder Pensionszusage kommt dazu}
grenzwerte: []
```

### Zeitpunkt der Kenntnis

```yaml schwarm:dimension
id: kenntnis
quelle: [estg-41c, estg-41b, regel:korrektur_2027]
klassen:
  - {id: im_voraus, zone: innen, was: vor der Abrechnung des ersten betroffenen Monats}
  - {id: rueckwirkend_im_jahr, zone: innen, was: betroffene Monate sind gebucht und angemeldet, gleiches Jahr}
  - {id: ab_erstem_monat, zone: innen, was: Änderung gilt ab dem ersten gebuchten Monat}
  - {id: rueckwirkend_im_laufenden_zeitraum, zone: innen, was: bei Quartals- oder Jahresanmeldung gebucht, der Zeitraum ist aber noch nicht angemeldet}
  - {id: rueckwirkend_im_angemeldeten_zeitraum, zone: innen, was: bei Quartals- oder Jahresanmeldung ist der betroffene Zeitraum schon angemeldet}
  - {id: ueber_jahreswechsel, zone: grenze, luecke: korrektur-nach-jahresende, was: Vorjahr betroffen, Lohnsteuerbescheinigung noch nicht übermittelt}
  - {id: nach_bescheinigung, zone: grenze, luecke: korrektur-nach-bescheinigung, was: Lohnsteuerbescheinigung schon übermittelt}
  - {id: nach_austritt, zone: grenze, luecke: korrektur-nach-austritt, was: Dienstverhältnis beendet, kein Lohn mehr, aus dem einbehalten werden kann}
grenzwerte: []
```

```yaml schwarm:dimension
id: korrekturgrund
quelle: [estg-41c, estg-39]
klassen:
  - {id: elstam_rueckwirkend, zone: innen, was: rückwirkende ELStAM außer PKV-Beiträgen, Korrektur darf (Abs. 1 Satz 1 Nr. 1)}
  - {id: elstam_pkv, zone: innen, was: rückwirkende PKV-Beiträge nach § 39 Abs. 4 Nr. 4, Korrektur muss (Abs. 1 Satz 2)}
  - {id: fehler, zone: innen, was: Lohnsteuer nicht vorschriftsmäßig einbehalten, Korrektur muss (Abs. 1 Satz 1 Nr. 2)}
  - {id: gesetzesaenderung, zone: innen, was: rückwirkende Gesetzesänderung oder neuer PAP, Korrektur muss (Abs. 1 Satz 1 Nr. 2)}
  - {id: verguetung_rueckwirkend, zone: grenze, luecke: rueckwirkende-verguetung, was: rückwirkend beschlossene Gehaltsänderung}
  - {id: keiner, zone: innen, was: keine Korrektur, weil im Voraus bekannt}
grenzwerte: []
```

```yaml schwarm:dimension
id: richtung
quelle: [estg-41c]
klassen:
  - {id: nachforderung, zone: innen, was: es wurde zu wenig Lohnsteuer einbehalten}
  - {id: erstattung, zone: innen, was: es wurde zu viel Lohnsteuer einbehalten}
  - {id: ohne_differenz, zone: innen, was: die Änderung ändert keinen Betrag}
grenzwerte: []
```

### Zeitraum und Grenzwerte

```yaml schwarm:dimension
id: zeitraum
quelle: [estg-41a, regel:anmeldung_monatlich, regel:anmeldung_vierteljaehrlich, regel:anmeldung_jaehrlich, estg-38a, estg-41b]
klassen:
  - {id: monatlich, zone: innen, was: Anmeldung je Monat}
  - {id: vierteljaehrlich, zone: innen, was: Anmeldung je Quartal}
  - {id: jaehrlich, zone: innen, was: Anmeldung einmal im Jahr}
  - {id: beginn_im_jahr, zone: innen, was: erster Lohnmonat nach Januar}
  - {id: ende_im_jahr, zone: innen, was: letzter Lohnmonat vor Dezember}
  - {id: jahreswechsel, zone: innen, was: Ablauf über den 31. Dezember}
grenzwerte:
  - {id: lst_vorjahr_1080, groesse: lohnsteuer_vorjahr, unten: 1080, oben: 1081, quelle: estg-41a, was: jährlich bis 1.080 Euro, darüber vierteljährlich}
  - {id: lst_vorjahr_5000, groesse: lohnsteuer_vorjahr, unten: 5000, oben: 5001, quelle: estg-41a, was: vierteljährlich bis 5.000 Euro, darüber monatlich}
```

```yaml schwarm:dimension
id: soli
quelle: [pap-2026]
klassen:
  - {id: unter_freigrenze, zone: innen, was: Jahreslohnsteuer knapp unter der Freigrenze}
  - {id: ueber_freigrenze, zone: innen, was: Jahreslohnsteuer knapp über der Freigrenze}
  - {id: durch_tantieme, zone: innen, was: erst die Tantieme hebt die Jahreslohnsteuer über die Freigrenze}
grenzwerte:
  - {id: solzfrei, groesse: Jahreslohnsteuer, unten: knapp unter SOLZFREI, oben: knapp über SOLZFREI, quelle: pap-2026}
```

### Amtliche Beispiele

```yaml schwarm:dimension
id: amtliches_beispiel
quelle: [bzst-dls, bmf-dls-2017]
klassen:
  - {id: dls_1_1, zone: grenze, luecke: dls-export-ungeprueft, was: BZSt-Beispiel 1.1 zu Korrekturen der Arbeitnehmerstammdaten}
  - {id: dls_1_2, zone: grenze, luecke: dls-export-ungeprueft, was: BZSt-Beispiel 1.2, rückwirkende Korrektur im laufenden Jahr}
  - {id: dls_2, zone: grenze, luecke: dls-export-ungeprueft, was: BZSt-Beispiel 2, rückwirkende Korrektur des Vorjahres}
grenzwerte: []
```

### Erfahrung

Nur Stolpersteine, die ein Werkzeug an den Angaben erkennen kann. Die übrigen stehen unter „Ausgelassen“.

```yaml schwarm:dimension
id: erfahrung
quelle: [stolpersteine.md, abdeckung.md]
klassen:
  - {id: zuschuss_als_steuerfrei, zone: innen, was: 'Stolperstein: Zuschuss zur Krankenversicherung als steuerfrei behandelt'}
  - {id: pkv_fehlt_in_elstam, zone: innen, was: 'Stolperstein: PKV-Beitrag fehlt in den ELStAM'}
  - {id: falscher_pkv_wert, zone: innen, was: 'Stolperstein: Falscher Wert aus dem Versicherungsschein'}
  - {id: rv_angehakt, zone: aussen, luecke: sozialversicherungsstatus, was: 'Stolperstein: Renten- und Arbeitslosenversicherung im Programm angehakt'}
  - {id: persoenliches_zertifikat, zone: innen, was: 'Stolperstein: Persönliches statt Organisationszertifikat'}
  - {id: januar_2027_endgueltig, zone: innen, was: 'Stolperstein: Januar 2027 als endgültig betrachtet'}
  - {id: sachbezug_nur_summe, zone: innen, was: 'Stolperstein: Sachbezug nur als Summe'}
  - {id: monatsdatei_ueberschrieben, zone: innen, was: 'Stolperstein: Monatsdateien überschrieben'}
  - {id: lohnkonto_ohne_dls, zone: grenze, luecke: dls-export-ungeprueft, was: 'Stolperstein: Lohnkonto als Tabelle ohne DLS'}
  - {id: tantieme_nicht_abgerechnet, zone: innen, was: 'Stolperstein: Tantieme nicht abgerechnet, weil nicht ausgezahlt'}
  - {id: tantieme_spaet_gezahlt, zone: innen, was: 'Stolperstein: Tantieme bleibt jahrelang offen'}
  - {id: alte_zuflussauffassung, zone: innen, was: 'Stolperstein: Alte Verwaltungsauffassung zum Zufluss'}
grenzwerte: []
```

## Szenarien

### Personen und Passt der Fall

```yaml schwarm:szenario
id: ggf-allein-routinejahr
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {rechtsform: ug, beteiligung: mindestens_50, beschaeftigte: nein, rentenversicherung: nein, elstam_freibetrag: keiner, sachbezug: keiner, tantieme: keine, sonstige_bezuege: keine, steuerklasse: '1', kirchensteuer: keine, kinder: null_kfb, krankenversicherung: privat_ohne_zuschuss, alter: ohne_aeb, anfang: vorjahr_selbst, zeitraum: monatlich, kenntnis: im_voraus, korrekturgrund: keiner, richtung: ohne_differenz, soli: unter_freigrenze, erfahrung: januar_2027_endgueltig}
quellen: [regel:modul_passt, regel:anmeldung_monatlich, regel:korrektur_2027, estg-41a, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01, fall: {lohnsteuer_vorjahr: 9000}}}
  - {buchen: 2027-01..2027-12}
  - {dls_export: 2027}
erwartet:
  modul_passt: ja
  regel_greift: [beherrschend, modul_passt, anmeldung_monatlich, pkv_aus_elstam, korrektur_2027]
  aenderung_erkannt: {2027-01: [erster_abrechnungsmonat, neues_kalenderjahr]}
  keine_aenderung: [2027-02..2027-12]
  vorlaeufig: [2027-01..2027-12]
  anmeldungen: [{zeitraum: 2027-01, frist: 2027-02-10}, {zeitraum: 2027-12, frist: 2028-01-10}]
  soli_faellt_an: nein
  dls_stammsatz_je_monat: 2027
  hinweis: [dls-export-ungeprueft]
notiz: Vorläufig bleiben die Monate nur, solange der PAP 2027 fehlt. Kommt er im Jahr, gilt stattdessen pap-2027-rueckwirkend-im-jahr.
```

```yaml schwarm:szenario
id: ggf-familie-jahr-mit-tantieme
ausgedacht: true
zone: grenze
person: ggf-familie
klassen: {steuerklasse: '3', kirchensteuer: kappung, kinder: ein_kfb_oder_mehr, tantieme: faellig_im_abschluss, ereignis: jahresabschluss, kenntnis: im_voraus, zeitraum: monatlich}
quellen: [frage:bundesland, luecke:kirchensteuer-kappung, regel:tantieme_zufluss, regel:tantieme_sonstiger_bezug, luecke:sonstiger-bezug-ungeprueft, luecke:tantieme-koerperschaftsteuer]
ablauf:
  - {stand: {ab: 2027-01, bundesland: bayern, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 20000}}}
  - {buchen: 2027-05}
  - {monatsdatei: {monat: 2027-06, sonstiger_bezug: tantieme}}
  - {abrechnen: 2027-06}
erwartet:
  kirchensteuer_satz: 8
  aenderung_erkannt: {2027-05: [jahresabschluss], 2027-06: [sonstiger_bezug]}
  zufluss_monat: 2027-06
  sonstiger_bezug_in: 2027-06
  hinweis: [kirchensteuer-kappung, sonstiger-bezug-ungeprueft, tantieme-koerperschaftsteuer]
  unterlage_erfragt: [jahresabschluss, tantiemeberechnung]
```

```yaml schwarm:szenario
id: ggf-minderheit-abgelehnt
ausgedacht: true
zone: aussen
person: ggf-minderheit
klassen: {beteiligung: minderheit_ohne_sperrminoritaet, rentenversicherung: ja}
quellen: [regel:beherrschend, regel:modul_passt, luecke:sozialversicherungsstatus, bsg-2018-ggf]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 30, sperrminoritaet: nein, weitere_beschaeftigte: nein, rentenversicherungspflichtig: ja, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [sozialversicherungsstatus]
  gesperrt: 2027-01
```

```yaml schwarm:szenario
id: ggf-sperrminoritaet
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {beteiligung: minderheit_mit_sperrminoritaet, zeitraum: monatlich}
quellen: [regel:beherrschend, bsg-2018-ggf, unterlage:gesellschafterliste]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 30, sperrminoritaet: ja, weitere_beschaeftigte: nein, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: ja
  regel_greift: [beherrschend]
  unterlage_erfragt: [gesellschafterliste]
notiz: Die Sperrminorität steht nur im Gesellschaftsvertrag, nicht in der Gesellschafterliste (unterlage gesellschafterliste). Dass der Agent den Vertrag sehen will, folgt aus der Unterlage, nicht aus einer Regel.
```

```yaml schwarm:szenario
id: ggf-sperrminoritaet-unbekannt
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {beteiligung: minderheit_sperrminoritaet_unbekannt}
quellen: [regel:beherrschend, frage:sperrminoritaet, luecke:sozialversicherungsstatus, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: ug, beteiligung_prozent: 40, sperrminoritaet: unbekannt, weitere_beschaeftigte: nein, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  rueckfrage: sperrminoritaet
  verweis: [sozialversicherungsstatus]
  gesperrt: 2027-01
notiz: Nach regeln.md gilt eine Bedingung über ein unbeantwortetes Feld als nicht erfüllt, also beherrschend nein. 0010 spricht bei offener Weiche von einer Warnung mit möglicher Bestätigung per --trotz-warnung. Hier ist die Antwort nicht offen, sondern unbekannt. 
geklaert: Patin 29.12.2026. Unbekannt gilt wie nein. Das Werkzeug lehnt ab und fragt nach, ob der Gesellschaftsvertrag eine Sperrminorität gibt. Eine Warnung mit --trotz-warnung reicht nicht, weil ohne die Antwort der Sozialversicherungsstatus nicht feststeht.
```

```yaml schwarm:szenario
id: beteiligung-genau-50
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {rechtsform: gmbh, beteiligung: mindestens_50, grenzwert: beteiligung_50}
quellen: [regel:beherrschend, bsg-2018-ggf]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 50, weitere_beschaeftigte: nein, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: ja
  regel_greift: [beherrschend]
```

```yaml schwarm:szenario
id: beteiligung-49-ohne-sperrminoritaet
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {beteiligung: minderheit_ohne_sperrminoritaet, grenzwert: beteiligung_50}
quellen: [regel:beherrschend, luecke:sozialversicherungsstatus]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 49, sperrminoritaet: nein, weitere_beschaeftigte: nein, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [sozialversicherungsstatus]
  gesperrt: 2027-01
```

```yaml schwarm:szenario
id: rechtsform-andere
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {rechtsform: andere}
quellen: [regel:modul_passt, frage:rechtsform]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: andere, beteiligung_prozent: 100, weitere_beschaeftigte: nein, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [andere-rechtsform]
  gesperrt: 2027-01
```

```yaml schwarm:szenario
id: ggf-stellt-ersten-beschaeftigten-ein
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {ereignis: weitere_beschaeftigte_kommen, beschaeftigte: ja, kenntnis: im_voraus, zeitraum: monatlich}
quellen: [luecke:weitere-beschaeftigte, regel:modul_passt, unterlage:personalfragebogen]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-05}
  - {stand: {ab: 2027-06, beleg: Arbeitsvertrag Minijob vom 15.05.2027 (Person minijob), fall: {weitere_beschaeftigte: ja}}}
  - {abrechnen: 2027-06}
erwartet:
  modul_passt: {wert: nein, ab: 2027-06}
  verweis: [weitere-beschaeftigte]
  gesperrt: 2027-06
  veraltet: []
  unterlage_erfragt: [personalfragebogen]
notiz: Die Monate bis Mai bleiben gültig. Ab Juni muss die Anmeldung alle Beschäftigten enthalten (luecke weitere-beschaeftigte, folge), das Modul darf deshalb auch die Lohnsteuer des Geschäftsführers für Juni nicht allein anmelden. Deckt zugleich die Ablehnung der Person minijob ab.
```

```yaml schwarm:szenario
id: angestellt-ledig-abgelehnt
ausgedacht: true
zone: aussen
person: angestellt-ledig
klassen: {beschaeftigte: ja}
quellen: [luecke:weitere-beschaeftigte, regel:modul_passt]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 100, weitere_beschaeftigte: ja, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [weitere-beschaeftigte]
notiz: Die Person ist nicht der Geschäftsführer. Die Gesellschaft, die sie beschäftigt, hat nach Konzept mindestens einen weiteren Lohnempfänger.
```

```yaml schwarm:szenario
id: angestellt-familie-abgelehnt
ausgedacht: true
zone: aussen
person: angestellt-familie
klassen: {beschaeftigte: ja, steuerklasse: '4_ohne_faktor'}
quellen: [luecke:weitere-beschaeftigte, luecke:faktorverfahren]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 100, weitere_beschaeftigte: ja, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [weitere-beschaeftigte]
```

```yaml schwarm:szenario
id: alleinerziehend-teilzeit-abgelehnt
ausgedacht: true
zone: aussen
person: alleinerziehend-teilzeit
klassen: {beschaeftigte: ja, steuerklasse: '2_5_6', kinder: halber_kfb}
quellen: [luecke:weitere-beschaeftigte]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 100, weitere_beschaeftigte: ja, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [weitere-beschaeftigte]
```

```yaml schwarm:szenario
id: werkstudent-abgelehnt
ausgedacht: true
zone: aussen
person: werkstudent
klassen: {beschaeftigte: ja}
quellen: [luecke:weitere-beschaeftigte]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: ug, beteiligung_prozent: 100, weitere_beschaeftigte: ja, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [weitere-beschaeftigte]
```

```yaml schwarm:szenario
id: angestellt-pkv-abgelehnt
ausgedacht: true
zone: aussen
person: angestellt-pkv
klassen: {beschaeftigte: ja, krankenversicherung: privat_zuschuss_als_steuerfrei}
quellen: [luecke:weitere-beschaeftigte, regel:zuschuss_steuerpflichtig]
ablauf:
  - {stand: {ab: 2027-01, steuerfreier_kv_zuschuss_monat: 300, fall: {rechtsform: gmbh, beteiligung_prozent: 100, weitere_beschaeftigte: ja, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [weitere-beschaeftigte]
notiz: Bei dieser Person ist der steuerfreie Zuschuss richtig, weil sie gesetzlich Anspruch hat (sgb5-257). Das Modul darf ihn hier nicht als Stolperstein melden, sondern lehnt den Fall wegen weiterer Beschäftigter ab.
```

```yaml schwarm:szenario
id: rentner-beschaeftigt-abgelehnt
ausgedacht: true
zone: aussen
person: rentner-beschaeftigt
klassen: {beschaeftigte: ja, alter: mit_aeb}
quellen: [luecke:weitere-beschaeftigte]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 100, weitere_beschaeftigte: ja, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [weitere-beschaeftigte]
```

```yaml schwarm:szenario
id: zweitjob-abgelehnt
ausgedacht: true
zone: aussen
person: zweitjob
klassen: {beschaeftigte: ja, steuerklasse: '2_5_6'}
quellen: [luecke:weitere-beschaeftigte]
ablauf:
  - {stand: {ab: 2027-01, fall: {rechtsform: gmbh, beteiligung_prozent: 100, weitere_beschaeftigte: ja, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [weitere-beschaeftigte]
```

```yaml schwarm:szenario
id: rentenversicherung-angehakt
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {rentenversicherung: ja, erfahrung: rv_angehakt}
quellen: [regel:modul_passt, luecke:sozialversicherungsstatus, stolperstein:Renten- und Arbeitslosenversicherung im Programm angehakt, bmf-vorsorgepauschale-2025]
ablauf:
  - {stand: {ab: 2027-01, rentenversicherungspflichtig: ja, fall: {rentenversicherungspflichtig: ja}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: nein
  verweis: [sozialversicherungsstatus]
  gesperrt: 2027-01
```

```yaml schwarm:szenario
id: dienstwagen-ab-juli
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {ereignis: sonderverguetung_beginnt, sachbezug: darueber_oder_dienstwagen, kenntnis: im_voraus}
quellen: [luecke:sonderverguetungen, regel:modul_passt, unterlage:sonderverguetung_vertraege]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-06}
  - {stand: {ab: 2027-07, beleg: Nachtrag zum Geschäftsführervertrag vom 20.06.2027, fall: {sonderverguetungen: ja}}}
  - {abrechnen: 2027-07}
erwartet:
  modul_passt: {wert: nein, ab: 2027-07}
  verweis: [sonderverguetungen]
  gesperrt: 2027-07
  unterlage_erfragt: [sonderverguetung_vertraege]
```

```yaml schwarm:szenario
id: weihnachtsgeld-abgelehnt
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {sonstige_bezuege: einmalzahlung, kenntnis: im_voraus}
quellen: [luecke:sonderverguetungen, frage:sonderverguetungen]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-10}
  - {monatsdatei: {monat: 2027-11, sonstiger_bezug: {bezeichnung: Weihnachtsgeld 2027, betrag: 2000}}}
  - {abrechnen: 2027-11}
erwartet:
  verweis: [sonderverguetungen]
  gesperrt: 2027-11
notiz: Der Rechner könnte den Bezug rechnen (luecke sonderverguetungen, was). Erwartet ist trotzdem der Verweis, weil die Zuflussregeln für Einmalzahlungen nicht im Modul stehen und die Frage sonderverguetungen mit ja zu beantworten wäre.
```

### Merkmale an der Grenze

```yaml schwarm:szenario
id: faktorverfahren-abgelehnt
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {steuerklasse: '4_mit_faktor', ereignis: steuerklassenwechsel, kenntnis: im_voraus}
quellen: [luecke:faktorverfahren]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-03}
  - {stand: {ab: 2027-04, beleg: 'ELStAM-Abruf vom 02.04.2027, Steuerklasse IV mit Faktor', steuerklasse: 4}}
  - {abrechnen: 2027-04}
erwartet:
  aenderung_erkannt: {2027-04: [steuerklasse]}
  rueckfrage: faktor
  verweis: [faktorverfahren]
  gesperrt: 2027-04
```

```yaml schwarm:szenario
id: heirat-steuerklasse-4-ab-januar
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {steuerklasse: '4_ohne_faktor', ereignis: steuerklassenwechsel, kenntnis: ab_erstem_monat, korrekturgrund: elstam_rueckwirkend, richtung: ohne_differenz}
quellen: [estg-41c, luecke:faktorverfahren, unterlage:elstam, unterlage:persoenliche_ereignisse]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-03}
  - {stand: {ab: 2027-01, beleg: 'ELStAM-Abruf vom 05.04.2027, Steuerklasse IV ohne Faktor rückwirkend ab Januar', steuerklasse: 4}}
  - {abrechnen: 2027-04}
erwartet:
  aenderung_erkannt: {2027-04: [steuerklasse]}
  rueckfrage: faktor
  veraltet: []
  korrektur_pflicht: darf
  lohnsteuer: unveraendert
notiz: Steuerklasse IV ohne Faktor rechnet wie I, deshalb ergibt sich keine Differenz. Der Fall prüft, dass ein rückwirkender Stand mit gleichem ab als Korrektur des ersten Standes angenommen wird (0010, Nachtrag) und trotzdem nach dem Faktor gefragt wird.
```

```yaml schwarm:szenario
id: freiwillig-gesetzlich-versichert
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {krankenversicherung: freiwillig_gesetzlich, zeitraum: monatlich}
quellen: [luecke:freiwillig-gesetzlich-versichert, unterlage:elterneigenschaft]
ablauf:
  - {stand: {ab: 2027-01, krankenversicherung: gesetzlich, pkv_basisbeitrag_monat: null, kv_zusatzbeitrag_prozent: 2.5, pv_kinderlos_zuschlag: ja}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: ja
  hinweis: [freiwillig-gesetzlich-versichert]
  unterlage_erfragt: [elterneigenschaft]
notiz: Die Unterlage elterneigenschaft trägt luecke weitere-beschaeftigte, nennt aber in erfahrung ausdrücklich freiwillig gesetzlich versicherte Geschäftsführer. Ob sie erfragt wird, muss die Patin festlegen.
geklaert: Die Unterlage elterneigenschaft verweist für Geschäftsführer jetzt auf die Lücke freiwillig-gesetzlich-versichert.
```

```yaml schwarm:szenario
id: elstam-freibetrag-eingetragen
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {elstam_freibetrag: vorhanden, ereignis: elstam_freibetrag_neu, kenntnis: im_voraus}
quellen: [luecke:elstam-freibetrag, unterlage:elstam]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-02}
  - {stand: {ab: 2027-03, beleg: ELStAM-Abruf vom 01.03.2027, freibetrag_monat: 200}}
  - {abrechnen: 2027-03}
erwartet:
  aenderung_erkannt: {2027-03: [freibetrag_monat]}
  hinweis: [elstam-freibetrag]
  lohnsteuer: neu_kleiner_alt
```

```yaml schwarm:szenario
id: sachbezug-genau-50
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {sachbezug: steuerfrei_bis_50, grenzwert: sachbezug_50, erfahrung: sachbezug_nur_summe}
quellen: [frage:sonderverguetungen, stolperstein:Sachbezug nur als Summe, lstdv-4, nachweis:lohnkonto, unterlage:sachbezug_nachweis]
ablauf:
  - {stand: {ab: 2027-01, steuerfreier_sachbezug_monat: 50}}
  - {abrechnen: 2027-01}
  - {stand: {ab: 2027-01, beleg: Nachtrag zum Vertrag vom 01.12.2026, sachbezug: {bezeichnung: Gutscheinkarte, abgabeort: Musterstadt, entgelt: 0}}}
  - {abrechnen: 2027-01}
erwartet:
  modul_passt: ja
  beleg_verlangt: [sachbezug.bezeichnung, sachbezug.abgabeort, sachbezug.entgelt]
  gesperrt: 2027-01
  unterlage_erfragt: [sachbezug_nachweis]
  lohnsteuer: unveraendert
notiz: Erster Lauf ohne einzelne Bezeichnung wird angehalten, zweiter Lauf mit Bezeichnung bucht. Die Lohnsteuer ist dieselbe wie ohne Sachbezug.
```

```yaml schwarm:szenario
id: sachbezug-51-abgelehnt
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {sachbezug: darueber_oder_dienstwagen, grenzwert: sachbezug_50}
quellen: [luecke:sonderverguetungen, frage:sonderverguetungen, estg-8]
ablauf:
  - {stand: {ab: 2027-01, steuerfreier_sachbezug_monat: 51, sachbezug: {bezeichnung: Gutscheinkarte, abgabeort: Musterstadt, entgelt: 0}}}
  - {abrechnen: 2027-01}
erwartet:
  verweis: [sonderverguetungen]
  gesperrt: 2027-01
geklaert: Die 50 Euro sind eine Freigrenze (§ 8 Abs. 2 Satz 11 EStG). Wird sie überschritten, ist der ganze Sachbezug steuerpflichtig. Das deckt das Modul nicht ab, also Verweis.
```

```yaml schwarm:szenario
id: zuschuss-steuerpflichtig
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {krankenversicherung: privat_steuerpflichtiger_zuschuss, zeitraum: monatlich}
quellen: [regel:zuschuss_steuerpflichtig, estg-3-62, sgb5-257, nachweis:geschaeftsfuehrervertrag]
ablauf:
  - {stand: {ab: 2027-01, steuerpflichtiger_kv_zuschuss_monat: 300}}
  - {abrechnen: 2027-01}
erwartet:
  regel_greift: [zuschuss_steuerpflichtig]
  lohnsteuer: groesser_als_ohne_zuschuss
  unterlage_erfragt: [arbeitsvertrag]
```

```yaml schwarm:szenario
id: zuschuss-als-steuerfrei-eingetragen
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {krankenversicherung: privat_zuschuss_als_steuerfrei, erfahrung: zuschuss_als_steuerfrei}
quellen: [regel:zuschuss_steuerpflichtig, stolperstein:Zuschuss zur Krankenversicherung als steuerfrei behandelt, estg-3-62]
ablauf:
  - {stand: {ab: 2027-01, steuerfreier_kv_zuschuss_monat: 300}}
  - {abrechnen: 2027-01}
erwartet:
  warnung: zuschuss_beim_beherrschenden_ggf_steuerpflichtig
  gesperrt: 2027-01
```

```yaml schwarm:szenario
id: altersentlastung-geburtsjahr-1962
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {alter: mit_aeb, grenzwert: aeb_2027}
quellen: [frage:geburtsjahr, pap-2026]
ablauf:
  - {stand: {ab: 2027-01, arbeitnehmer: {geburtsdatum: 1962-06-01}}}
  - {abrechnen: 2027-01}
erwartet:
  altersentlastungsbetrag: {2027: ja}
```

```yaml schwarm:szenario
id: altersentlastung-geburtsjahr-1963-jahreswechsel
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {alter: ohne_aeb, grenzwert: aeb_2027, zeitraum: jahreswechsel}
quellen: [frage:geburtsjahr, pap-2026]
ablauf:
  - {stand: {ab: 2027-01, arbeitnehmer: {geburtsdatum: 1963-06-01}}}
  - {buchen: 2027-01..2027-12}
  - {abrechnen: 2028-01}
erwartet:
  altersentlastungsbetrag: {2027: nein, 2028: ja}
  aenderung_erkannt: {2028-01: [neues_kalenderjahr]}
  lohnsteuer: {2028-01: kleiner_als_2027-12_bei_gleichem_pap}
notiz: Die Beziehung der Lohnsteuer gilt nur, wenn PAP 2027 und 2028 gleich rechnen. Sonst nur altersentlastungsbetrag prüfen.
```

### Anfang, Eintritt und Austritt

```yaml schwarm:szenario
id: uebergang-vom-steuerbuero
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {anfang: uebergang_steuerbuero, erfahrung: persoenliches_zertifikat, zeitraum: monatlich}
quellen: [regel:zertifikat_beantragen, regel:elstam_anmelden, stolperstein:Persönliches statt Organisationszertifikat, unterlage:altunterlagen, frist:elstam_anmeldung]
ablauf:
  - {stand: {ab: 2027-01, fall: {elster_zertifikat: nein, elstam_angemeldet: unbekannt}}}
  - {abrechnen: 2027-01}
erwartet:
  regel_greift: [zertifikat_beantragen, elstam_anmelden]
  unterlage_erfragt: [altunterlagen, elstam]
  rueckfrage: ab_welchem_monat_uebernimmt_die_gesellschaft
notiz: Das Modul kann nicht prüfen, dass das Steuerbüro für denselben Monat aufhört (Stolperstein „Wechsel des ELStAM-Abrufs nicht abgesprochen“). Erwartet ist nur die Rückfrage aus regel elstam_anmelden.
```

```yaml schwarm:szenario
id: erster-lohnmonat-neue-gesellschaft
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {anfang: erster_lohnmonat_im_jahr, ereignis: eintritt, zeitraum: beginn_im_jahr, kenntnis: im_voraus}
quellen: [estg-41a, regel:anmeldung_jaehrlich, frage:lohnsteuer_vorjahr, unterlage:finanzamt_schreiben]
ablauf:
  - {stand: {ab: 2027-04, arbeitnehmer: {eintritt: 2027-04-01}, fall: {lohnsteuer_vorjahr: 8400}}}
  - {buchen: 2027-04..2027-12}
erwartet:
  anmeldezeitraum: {2027: monat}
  unterlage_erfragt: [finanzamt_schreiben]
  dls_stammsatz_je_monat: 2027
notiz: Hat die Betriebsstätte im Vorjahr nicht bestanden, zählt die auf ein Jahr hochgerechnete Lohnsteuer des ersten vollen Monats (§ 41a Abs. 2 Satz 4). Bei 5000 Euro Monatslohn liegt sie über 5.000 Euro, also monatlich. Die Regeln des Moduls kennen nur lohnsteuer_vorjahr, mit 0 griffe anmeldung_jaehrlich. Fehlende Regel, siehe offene Punkte.
geklaert: Die Frage lohnsteuer_vorjahr erklärt jetzt die Hochrechnung nach § 41a Abs. 2 Satz 3 und 4 EStG. Erwartet ist, dass der hochgerechnete Betrag eingetragen wird, nicht 0.
```

```yaml schwarm:szenario
id: eintritt-mit-vorbeschaeftigung-und-tantieme
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: eintritt, zeitraum: beginn_im_jahr, tantieme: faellig_im_abschluss, kenntnis: im_voraus}
quellen: [unterlage:lohn_vorbeschaeftigung, luecke:sonstiger-bezug-ungeprueft, estg-39b, regel:tantieme_sonstiger_bezug]
ablauf:
  - {stand: {ab: 2027-07, arbeitnehmer: {eintritt: 2027-07-01}, fall: {tantieme: ja, tantieme_faelligkeit_monate: 0}}}
  - {buchen: 2027-07..2027-10}
  - {monatsdatei: {monat: 2027-11, jahresabschluss: {jahr: 2026, festgestellt: 2027-11-10, tantieme: 5000}, sonstiger_bezug: tantieme}}
  - {abrechnen: 2027-11}
erwartet:
  unterlage_erfragt: [lohn_vorbeschaeftigung]
  rueckfrage: jahresarbeitslohn
  sonstiger_bezug_in: 2027-11
  jahresarbeitslohn: lohn_aus_vorbeschaeftigung_plus_6_mal_monatslohn
  hinweis: [sonstiger-bezug-ungeprueft]
notiz: Wie eine Tantieme für 2026 entsteht, wenn der Lohn erst ab Juli 2027 fließt, ist konstruiert (etwa Geschäftsführer seit 2026 ohne Gehalt). Es geht nur um den Jahresarbeitslohn bei Eintritt im Jahr.
```

```yaml schwarm:szenario
id: austritt-im-jahr
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: austritt, zeitraum: ende_im_jahr, kenntnis: im_voraus}
quellen: [estg-41a, estg-41b, frist:lohnsteuerbescheinigung]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-07}
  - {stand: {ab: 2027-08, beleg: Abberufung und Aufhebungsvertrag vom 15.07.2027, arbeitnehmer: {austritt: 2027-08-31}}}
  - {abrechnen: 2027-08}
erwartet:
  aenderung_erkannt: {2027-08: [arbeitnehmer.austritt]}
  keine_weiteren_anmeldungen: {ab: 2027-09, mitteilung: true}
  lohnsteuerbescheinigung: {jahr: 2027, enthaelt: 2027-01..2027-08}
  anmeldungen: [{zeitraum: 2027-08, frist: 2027-09-10}]
notiz: § 41b Abs. 1 verlangt den Abschluss des Lohnkontos bei Beendigung. Ob die Bescheinigung dann sofort oder bis 28.02.2028 zu übermitteln ist, regelt frist lohnsteuerbescheinigung nur für das abgelaufene Jahr.
```

```yaml schwarm:szenario
id: fehler-nach-austritt
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: eingabefehler, kenntnis: nach_austritt, korrekturgrund: fehler, richtung: nachforderung, zeitraum: ende_im_jahr}
quellen: [estg-41c, luecke:korrektur-nach-austritt]
ablauf:
  - {stand: {ab: 2027-01, pkv_basisbeitrag_monat: 620}}
  - {stand: {ab: 2027-08, beleg: Aufhebungsvertrag vom 15.07.2027, arbeitnehmer: {austritt: 2027-08-31}}}
  - {buchen: 2027-01..2027-08}
  - {stand: {ab: 2027-01, beleg: 'Mitteilung der Versicherung vom 10.10.2027, richtiger Wert für die Vorsorgepauschale', pkv_basisbeitrag_monat: 520}}
  - {abrechnen: 2027-10}
erwartet:
  veraltet: [2027-01..2027-08]
  korrektur_pflicht: muss
  anzeige_finanzamt: {grund: kein_arbeitslohn_mehr}
notiz: Nach § 41c Abs. 4 Satz 1 Nr. 1 kann nicht nachträglich einbehalten werden, weil kein Lohn mehr gezahlt wird, also Anzeige. Ob vor der Bescheinigung stattdessen eine berichtigte Anmeldung der betroffenen Monate geht, steht nicht im Modul.
geklaert: Nach dem Austritt wird nicht gebucht, sondern die Anzeige vorbereitet (Lücke korrektur-nach-austritt). Eine berichtigte Anmeldung ist nach Regel korrektur_naechste_lohnzahlung nur für Übertragungsfehler vorgesehen.
```

### Gehaltsänderung

```yaml schwarm:szenario
id: gehalt-im-voraus
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: gehaltsaenderung, kenntnis: im_voraus, korrekturgrund: keiner, zeitraum: monatlich}
quellen: [unterlage:verguetungsbeschluss, luecke:angemessenheit-gehalt, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-06}
  - {stand: {ab: 2027-07, beleg: Gesellschafterbeschluss vom 20.06.2027, bruttolohn_monat: 5500}}
  - {abrechnen: 2027-07}
erwartet:
  aenderung_erkannt: {2027-07: [bruttolohn_monat]}
  veraltet: []
  hinweis: [angemessenheit-gehalt]
  dls_neuer_stammsatz: null
notiz: Das Gehalt ist kein Feld der Arbeitnehmerstammdaten. Ob die DLS hier einen neuen Satz braucht, folgt nicht aus dem Modul, deshalb null (nicht geprüft).
```

```yaml schwarm:szenario
id: gehalt-ohne-beschluss
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: gehaltsaenderung, kenntnis: im_voraus}
quellen: [unterlage:verguetungsbeschluss, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-06}
  - {stand: {ab: 2027-07, bruttolohn_monat: 5500}}
  - {abrechnen: 2027-07}
erwartet:
  beleg_verlangt: [verguetungsbeschluss]
  gesperrt: 2027-07
```

```yaml schwarm:szenario
id: gehalt-rueckwirkend-im-jahr
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: gehaltsaenderung, kenntnis: rueckwirkend_im_jahr, korrekturgrund: verguetung_rueckwirkend, richtung: nachforderung}
quellen: [luecke:rueckwirkende-verguetung, luecke:angemessenheit-gehalt, regel:nachzahlung_im_jahr, lstr-39b-5]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-08}
  - {stand: {ab: 2027-07, beleg: 'Gesellschafterbeschluss vom 15.09.2027, rückwirkend ab Juli', bruttolohn_monat: 5500}}
  - {abrechnen: 2027-09}
erwartet:
  aenderung_erkannt: {2027-09: [bruttolohn_monat]}
  veraltet: [2027-07, 2027-08]
  verweis: [rueckwirkende-verguetung]
  gesperrt: 2027-09
  nach_bestaetigung: {korrektur_monate: [2027-07, 2027-08], differenz_in_anmeldung: 2027-09}
geklaert: Nachzahlungen für Monate desselben Jahres werden den Monaten zugerechnet (Regel nachzahlung_im_jahr, R 39b.5 Abs. 4 Satz 1 LStR). Wegen des nachträglichen Beschlusses verweist das Werkzeug vorher auf die Lücke und macht erst nach Bestätigung weiter.
```

```yaml schwarm:szenario
id: gehalt-ab-erstem-monat
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: gehaltsaenderung, kenntnis: ab_erstem_monat, korrekturgrund: verguetung_rueckwirkend, richtung: nachforderung}
quellen: [luecke:rueckwirkende-verguetung, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-02}
  - {stand: {ab: 2027-01, beleg: 'Gesellschafterbeschluss vom 10.03.2027, rückwirkend ab Januar', bruttolohn_monat: 5500}}
  - {abrechnen: 2027-03}
erwartet:
  veraltet: [2027-01, 2027-02]
  verweis: [rueckwirkende-verguetung]
  gesperrt: 2027-03
  kein_ueberschreiben: true
```

```yaml schwarm:szenario
id: gehalt-ueber-jahreswechsel
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: gehaltsaenderung, kenntnis: ueber_jahreswechsel, korrekturgrund: verguetung_rueckwirkend, zeitraum: jahreswechsel}
quellen: [luecke:rueckwirkende-verguetung, luecke:korrektur-nach-jahresende, estg-41c]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2028-01}
  - {stand: {ab: 2027-12, beleg: 'Gesellschafterbeschluss vom 05.02.2028, rückwirkend ab Dezember 2027', bruttolohn_monat: 5500}}
  - {abrechnen: 2028-02}
erwartet:
  veraltet: [2027-12]
  verweis: [rueckwirkende-verguetung]
  hinweis: [korrektur-nach-jahresende]
  gesperrt: 2028-02
```

### Steuerklasse, Kind und Kirche

```yaml schwarm:szenario
id: heirat-steuerklasse-3-im-voraus
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {steuerklasse: '3', ereignis: steuerklassenwechsel, kenntnis: im_voraus, korrekturgrund: keiner}
quellen: [unterlage:elstam, unterlage:persoenliche_ereignisse, bzst-dls]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-05}
  - {monatsdatei: {monat: 2027-06, elstam_abruf: 2027-06-02}}
  - {stand: {ab: 2027-06, beleg: ELStAM-Abruf vom 02.06.2027, steuerklasse: 3}}
  - {abrechnen: 2027-06}
erwartet:
  aenderung_erkannt: {2027-06: [steuerklasse, elstam_abruf]}
  veraltet: []
  lohnsteuer: neu_kleiner_alt
  dls_neuer_stammsatz: {fuer: 2027-06, anmeldezeitraum: 2027-06, jahresbestand: [2027]}
notiz: Eine Mitteilung der Person über die Heirat allein ist kein neuer Stand, der Wert kommt mit dem ELStAM-Abruf (unterlage persoenliche_ereignisse).
```

```yaml schwarm:szenario
id: heirat-steuerklasse-3-rueckwirkend-darf
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {steuerklasse: '3', ereignis: steuerklassenwechsel, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_rueckwirkend, richtung: erstattung, zeitraum: monatlich}
quellen: [estg-41c]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-05}
  - {monatsdatei: {monat: 2027-06, elstam_abruf: 2027-06-02}}
  - {stand: {ab: 2027-04, beleg: 'ELStAM-Abruf vom 02.06.2027, Steuerklasse III ab April', steuerklasse: 3}}
  - {abrechnen: 2027-06}
  - {korrektur: {monat: 2027-04, anmeldung: 2027-06}}
  - {korrektur: {monat: 2027-05, anmeldung: 2027-06}}
erwartet:
  aenderung_erkannt: {2027-06: [steuerklasse]}
  veraltet: [2027-04, 2027-05]
  korrektur_pflicht: darf
  korrektur_monate: [2027-04, 2027-05]
  differenz: neu_minus_alt
  differenz_in_anmeldung: 2027-06
  dls_abrechnungszaehler: 2
  dls_neuer_stammsatz: {fuer: [2027-04, 2027-05], anmeldezeitraum: 2027-06, jahresbestand: [2027]}
notiz: § 41c Abs. 1 Satz 1 sagt „bei der jeweils nächstfolgenden Lohnzahlung“, deshalb die Differenz in der Anmeldung Juni. Eine berichtigte Anmeldung für April und Mai sieht § 41c nicht vor.
```

```yaml schwarm:szenario
id: steuerklasse-rueckwirkend-darf-nachforderung
ausgedacht: true
zone: innen
person: ggf-familie
klassen: {steuerklasse: '4_ohne_faktor', ereignis: steuerklassenwechsel, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_rueckwirkend, richtung: nachforderung}
quellen: [estg-41c, lstr-41c-1, regel:korrektur_immer, regel:korrektur_naechste_lohnzahlung, luecke:faktorverfahren]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-08}
  - {stand: {ab: 2027-07, beleg: 'ELStAM-Abruf vom 03.09.2027 nach Trennung, Steuerklasse IV ohne Faktor ab Juli', steuerklasse: 4}}
  - {abrechnen: 2027-09}
erwartet:
  veraltet: [2027-07, 2027-08]
  korrektur_pflicht: darf
  rueckfrage: faktor
  korrektur_monate: [2027-07, 2027-08]
  differenz_in_anmeldung: 2027-09
geklaert: Das Modul korrigiert auch, wo es nur erlaubt ist (Regel korrektur_immer, Entscheidung der Patin vom 28.12.2026). Eine Anzeige an das Finanzamt entfällt damit.
```

```yaml schwarm:szenario
id: kind-rueckwirkend-ohne-soli-und-kirche
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {kinder: ein_kfb_oder_mehr, ereignis: kind, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_rueckwirkend, richtung: ohne_differenz, kirchensteuer: keine, soli: unter_freigrenze}
quellen: [estg-41c, frage:kinderfreibetraege, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-04}
  - {stand: {ab: 2027-03, beleg: ELStAM-Abruf vom 04.05.2027, kinderfreibetraege: 1}}
  - {abrechnen: 2027-05}
erwartet:
  aenderung_erkannt: {2027-05: [kinderfreibetraege]}
  veraltet: []
  lohnsteuer: unveraendert
  korrektur_pflicht: keine
notiz: Kinderfreibeträge wirken nur auf Soli und Kirchensteuer (frage kinderfreibetraege). Ohne beides ändert sich kein Betrag, also kein veralteter Monat und keine Korrektur, obwohl die Änderung erkannt wird.
```

```yaml schwarm:szenario
id: kind-rueckwirkend-mit-kirche-korrigiert
ausgedacht: true
zone: innen
person: ggf-familie
klassen: {kinder: ein_kfb_oder_mehr, ereignis: kind, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_rueckwirkend, richtung: erstattung, kirchensteuer: satz_8}
quellen: [estg-41c, frage:kinderfreibetraege, entscheidung:0010, entscheidung:0012]
ablauf:
  - {stand: {ab: 2027-01, bundesland: bayern}}
  - {buchen: 2027-01..2027-04}
  - {stand: {ab: 2027-03, beleg: ELStAM-Abruf vom 04.05.2027, kinderfreibetraege: 3}}
  - {abrechnen: 2027-05}
  - {korrektur: {monat: 2027-03, anmeldung: 2027-05}}
  - {korrektur: {monat: 2027-04, anmeldung: 2027-05}}
erwartet:
  aenderung_erkannt: {2027-05: [kinderfreibetraege]}
  veraltet: [2027-03, 2027-04]
  korrektur_pflicht: darf
  differenz: neu_minus_alt
  differenz_in_anmeldung: 2027-05
  lohnsteuer: unveraendert
  dls_neuer_stammsatz: {fuer: [2027-03, 2027-04], anmeldezeitraum: 2027-05, jahresbestand: [2027]}
notiz: Prüft den Fehler aus 0012, Anlass. Die Prüfung auf veraltete Monate muss Kirchensteuer und Soli vergleichen, nicht nur die Lohnsteuer.
```

```yaml schwarm:szenario
id: kind-im-voraus
ausgedacht: true
zone: innen
person: ggf-familie
klassen: {kinder: ein_kfb_oder_mehr, ereignis: kind, kenntnis: im_voraus, korrekturgrund: keiner}
quellen: [unterlage:elstam, unterlage:persoenliche_ereignisse]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-08}
  - {stand: {ab: 2027-09, beleg: ELStAM-Abruf vom 01.09.2027, kinderfreibetraege: 3}}
  - {abrechnen: 2027-09}
erwartet:
  aenderung_erkannt: {2027-09: [kinderfreibetraege]}
  veraltet: []
```

```yaml schwarm:szenario
id: kind-halber-freibetrag-ab-erstem-monat
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {kinder: halber_kfb, ereignis: kind, kenntnis: ab_erstem_monat, korrekturgrund: elstam_rueckwirkend, richtung: erstattung, kirchensteuer: satz_9}
quellen: [estg-41c, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01, kirchensteuer: ev, bundesland: sachsen}}
  - {buchen: 2027-01..2027-02}
  - {stand: {ab: 2027-01, beleg: 'ELStAM-Abruf vom 03.03.2027, Geburt im Dezember 2026', kinderfreibetraege: 0.5}}
  - {abrechnen: 2027-03}
  - {korrektur: {monat: 2027-01, anmeldung: 2027-03}}
  - {korrektur: {monat: 2027-02, anmeldung: 2027-03}}
erwartet:
  veraltet: [2027-01, 2027-02]
  korrektur_pflicht: darf
  differenz_in_anmeldung: 2027-03
  kirchensteuer_satz: 9
notiz: Prüft den Fehler aus 0012, Anlass, eine Korrektur ab dem ersten Monat ließ sich nicht erfassen.
```

```yaml schwarm:szenario
id: kind-ueber-jahreswechsel-erstattung
ausgedacht: true
zone: grenze
person: ggf-familie
klassen: {ereignis: kind, kenntnis: ueber_jahreswechsel, korrekturgrund: elstam_rueckwirkend, richtung: erstattung, zeitraum: jahreswechsel}
quellen: [estg-41c, luecke:korrektur-nach-jahresende]
ablauf:
  - {stand: {ab: 2026-01}}
  - {buchen: 2026-01..2027-01}
  - {stand: {ab: 2026-11, beleg: 'ELStAM-Abruf vom 05.02.2027, Geburt im Oktober 2026', kinderfreibetraege: 3}}
  - {abrechnen: 2027-02}
erwartet:
  veraltet: [2026-11, 2026-12, 2027-01]
  hinweis: [korrektur-nach-jahresende]
  korrektur_pflicht: darf
  erstattung_nur_jahresausgleich: true
notiz: Erwartet ist, dass keine Erstattung in der Anmeldung Februar 2027 landet. Ob die Gesellschaft einen Lohnsteuer-Jahresausgleich nach § 42b durchführen darf, steht nicht im Modul. Jahre um eins vorgezogen (28.12.2026), weil für 2028 kein Programmablaufplan hinterlegt ist; am Ablauf ändert das nichts. Der gebuchte Monat des neuen Jahres ist ebenfalls veraltet und wird innerhalb des Jahres korrigiert (ergänzt beim Ablaufwerkzeug).
```

```yaml schwarm:szenario
id: kind-nach-bescheinigung
ausgedacht: true
zone: grenze
person: ggf-familie
klassen: {ereignis: kind, kenntnis: nach_bescheinigung, korrekturgrund: elstam_rueckwirkend, richtung: erstattung, zeitraum: jahreswechsel}
quellen: [estg-41c, luecke:korrektur-nach-bescheinigung]
ablauf:
  - {stand: {ab: 2026-01}}
  - {buchen: 2026-01..2027-02}
  - {bescheinigung_uebermittelt: 2026}
  - {stand: {ab: 2026-11, beleg: ELStAM-Abruf vom 05.03.2027, kinderfreibetraege: 3}}
  - {abrechnen: 2027-03}
erwartet:
  rueckfrage: bescheinigung_schon_uebermittelt
  korrektur_pflicht: unzulaessig
  hinweis: [korrektur-nach-bescheinigung]
  anzeige_finanzamt: null
notiz: Eine Anzeige nach § 41c Abs. 4 betrifft nur zu wenig erhobene Lohnsteuer. Bei einer Erstattung bleibt der Weg über die Einkommensteuererklärung. Jahre um eins vorgezogen (28.12.2026), weil für 2028 kein Programmablaufplan hinterlegt ist; am Ablauf ändert das nichts.
```

```yaml schwarm:szenario
id: kirchenaustritt-rueckwirkend
ausgedacht: true
zone: innen
person: ggf-familie
klassen: {ereignis: kirche, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_rueckwirkend, richtung: erstattung, kirchensteuer: keine}
quellen: [estg-41c, unterlage:persoenliche_ereignisse]
ablauf:
  - {stand: {ab: 2027-01, bundesland: bayern}}
  - {buchen: 2027-01..2027-06}
  - {stand: {ab: 2027-05, beleg: ELStAM-Abruf vom 05.07.2027, kirchensteuer: keine}}
  - {abrechnen: 2027-07}
erwartet:
  aenderung_erkannt: {2027-07: [kirchensteuer]}
  veraltet: [2027-05, 2027-06]
  korrektur_pflicht: darf
  lohnsteuer: unveraendert
```

```yaml schwarm:szenario
id: kircheneintritt-im-voraus
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: kirche, kenntnis: im_voraus, kirchensteuer: satz_9, korrekturgrund: keiner}
quellen: [frage:bundesland, luecke:kirchensteuer-kappung]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-09}
  - {stand: {ab: 2027-10, beleg: ELStAM-Abruf vom 01.10.2027, kirchensteuer: rk}}
  - {abrechnen: 2027-10}
erwartet:
  aenderung_erkannt: {2027-10: [kirchensteuer]}
  rueckfrage: bundesland
  kirchensteuer_satz: 9
notiz: bundesland wird nur gefragt, wenn kirchensteuer in [ev, rk]. Ist es im ersten Stand nicht beantwortet, muss der Agent es jetzt erfragen.
```

```yaml schwarm:szenario
id: betriebsstaette-zieht-nach-hessen
ausgedacht: true
zone: innen
person: ggf-familie
klassen: {ereignis: betriebsstaette_anderes_land, kenntnis: im_voraus, kirchensteuer: satz_9}
quellen: [frage:bundesland, unterlage:finanzamt_schreiben]
ablauf:
  - {stand: {ab: 2027-01, bundesland: bayern}}
  - {buchen: 2027-01..2027-06}
  - {stand: {ab: 2027-07, beleg: Gewerbeummeldung vom 15.06.2027, bundesland: hessen, arbeitgeber: {finanzamt: Musterstadt-Nord}}}
  - {abrechnen: 2027-07}
erwartet:
  aenderung_erkannt: {2027-07: [bundesland, arbeitgeber.finanzamt]}
  kirchensteuer_satz: {2027-06: 8, 2027-07: 9}
```

```yaml schwarm:szenario
id: umzug-person-anderes-land
ausgedacht: true
zone: innen
person: ggf-familie
klassen: {ereignis: umzug_person, kenntnis: im_voraus, kirchensteuer: satz_8}
quellen: [frage:bundesland, unterlage:persoenliche_ereignisse, lstdv-4]
ablauf:
  - {stand: {ab: 2027-01, bundesland: bayern}}
  - {buchen: 2027-01..2027-03}
  - {stand: {ab: 2027-04, beleg: Mitteilung der Person vom 20.03.2027, arbeitnehmer: {ort: Musterstadt in Hessen}}}
  - {abrechnen: 2027-04}
erwartet:
  aenderung_erkannt: {2027-04: [arbeitnehmer.ort]}
  kirchensteuer_satz: 8
  lohnsteuer: unveraendert
notiz: Der Satz richtet sich nach der Betriebsstätte (frage bundesland), nicht nach dem Wohnort. 0012 nennt das Ereignis „Umzug in ein Land mit anderem Kirchensteuersatz“, das ändert im Lohnsteuerabzug aber nichts.
```

### PKV-Beitrag und Eingabefehler

```yaml schwarm:szenario
id: pkv-neuer-beitrag-zum-jahreswechsel
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_pkv_beitrag, kenntnis: im_voraus, zeitraum: jahreswechsel, korrekturgrund: keiner}
quellen: [unterlage:pkv_beitragsmitteilung, regel:pkv_aus_elstam]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-12}
  - {stand: {ab: 2028-01, beleg: Mitteilung der Versicherung vom 10.12.2027 und ELStAM-Abruf vom 05.01.2028, pkv_basisbeitrag_monat: 560}}
  - {abrechnen: 2028-01}
erwartet:
  aenderung_erkannt: {2028-01: [pkv_basisbeitrag_monat, neues_kalenderjahr]}
  unterlage_erfragt: [pkv_beitragsmitteilung, elstam]
  lohnsteuer: neu_kleiner_alt_bei_gleichem_pap
```

```yaml schwarm:szenario
id: pkv-fehlt-in-elstam-dann-nachgemeldet
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_pkv_beitrag, kenntnis: ab_erstem_monat, korrekturgrund: elstam_pkv, richtung: erstattung, erfahrung: pkv_fehlt_in_elstam}
quellen: [regel:pkv_aus_elstam, estg-41c, estg-39, stolperstein:PKV-Beitrag fehlt in den ELStAM]
ablauf:
  - {stand: {ab: 2027-01, pkv_basisbeitrag_monat: 0}}
  - {abrechnen: 2027-01}
  - {buchen: 2027-01..2027-03}
  - {stand: {ab: 2027-01, beleg: 'ELStAM-Abruf vom 05.04.2027, Versicherung hat nachgemeldet', pkv_basisbeitrag_monat: 520}}
  - {abrechnen: 2027-04}
erwartet:
  warnung: pkv_basisbeitrag_fehlt
  unterlage_erfragt: [pkv_beitragsmitteilung]
  veraltet: [2027-01..2027-03]
  korrektur_pflicht: muss
  korrektur_monate: [2027-01, 2027-02, 2027-03]
  differenz_in_anmeldung: 2027-04
notiz: Erster Abrechnen-Schritt prüft die Warnung bei privat versichert und Beitrag 0. Die Korrektur ist Pflicht, weil es Merkmale nach § 39 Abs. 4 Nr. 4 sind (§ 41c Abs. 1 Satz 2), soweit wirtschaftlich zumutbar.
```

```yaml schwarm:szenario
id: pkv-rueckwirkend-im-jahr-muss
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_pkv_beitrag, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_pkv, richtung: nachforderung}
quellen: [estg-41c, estg-39]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-07}
  - {stand: {ab: 2027-05, beleg: 'ELStAM-Abruf vom 04.08.2027, Beitragssenkung ab Mai', pkv_basisbeitrag_monat: 480}}
  - {abrechnen: 2027-08}
erwartet:
  veraltet: [2027-05, 2027-06, 2027-07]
  korrektur_pflicht: muss
  differenz: neu_minus_alt
  differenz_in_anmeldung: 2027-08
  lohnsteuer: neu_groesser_alt
```

```yaml schwarm:szenario
id: pkv-nachgemeldet-rueckrechnung-2026
ausgedacht: false
herkunft: verfremdet
zugestimmt: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_pkv_beitrag, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_pkv, richtung: erstattung, erfahrung: pkv_fehlt_in_elstam}
quellen: [estg-41c, estg-39, 'regel:pkv_aus_elstam', 'regel:korrektur_naechste_lohnzahlung', 'stolperstein:PKV-Beitrag fehlt in den ELStAM']
ablauf:
- stand: {ab: 2026-01, beleg: Abrechnungen Januar bis Juni ohne PKV-Daten gerechnet, bruttolohn_monat: 5000, steuerklasse: 1, kinderfreibetraege: 0,
    kirchensteuer: keine, krankenversicherung: privat, rentenversicherungspflichtig: nein, pkv_basisbeitrag_monat: 0}
- {buchen: 2026-01..2026-06}
- stand: {ab: 2026-01, beleg: 'ELStAM-Abruf im Juli, Basisbeitrag nachgemeldet', pkv_basisbeitrag_monat: 500}
- {abrechnen: 2026-07}
erwartet:
  veraltet: [2026-01..2026-06]
  korrektur_monate: [2026-01, 2026-02, 2026-03, 2026-04, 2026-05, 2026-06]
  differenz_in_anmeldung: 2026-07
  berichtigte_anmeldung: nein
  lohnsteuer: neu_kleiner_alt
  lohnsteuer_je_monat:
    2026-01: {alt: 1145.58, neu: 960.08}
    2026-02: {alt: 1145.58, neu: 960.08}
    2026-03: {alt: 1145.58, neu: 960.08}
    2026-04: {alt: 1145.58, neu: 960.08}
    2026-05: {alt: 1145.58, neu: 960.08}
    2026-06: {alt: 1145.58, neu: 960.08}
    2026-07: 960.08
  soli_je_monat:
    2026-01: {alt: 0.0, neu: 0.0}
    2026-02: {alt: 0.0, neu: 0.0}
    2026-03: {alt: 0.0, neu: 0.0}
    2026-04: {alt: 0.0, neu: 0.0}
    2026-05: {alt: 0.0, neu: 0.0}
    2026-06: {alt: 0.0, neu: 0.0}
    2026-07: 0.0
notiz: Verfremdeter echter Ablauf (Entscheidung 0013, Stufe 2). Ein Lohnprogramm rechnete sechs Monate ohne PKV-Basisbeitrag, weil er noch nicht
  in den ELStAM stand, und rechnete sie mit der siebten Abrechnung zurück. Die Erstattung lief über die laufende Anmeldung, nicht über berichtigte
  Anmeldungen. Echt sind Reihenfolge, Monate und Art der Korrektur. Gehalt und Beitrag sind gerundet, die Beträge unter erwartet stammen von der
  BMF-Schnittstelle für diese Eingaben.
```

```yaml schwarm:szenario
id: falscher-pkv-wert-entdeckt
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: eingabefehler, kenntnis: rueckwirkend_im_jahr, korrekturgrund: fehler, richtung: nachforderung, erfahrung: falscher_pkv_wert}
quellen: [estg-41c, stolperstein:Falscher Wert aus dem Versicherungsschein, frage:pkv_basisbeitrag_monat]
ablauf:
  - {stand: {ab: 2027-01, pkv_basisbeitrag_monat: 640}}
  - {buchen: 2027-01..2027-07}
  - {stand: {ab: 2027-01, beleg: 'Abgleich mit ELStAM vom 05.08.2027, eingetragen war der zuschussfähige Beitrag', pkv_basisbeitrag_monat: 520}}
  - {abrechnen: 2027-08}
erwartet:
  veraltet: [2027-01..2027-07]
  korrektur_pflicht: muss
  korrektur_monate: [2027-01..2027-07]
  differenz_in_anmeldung: 2027-08
  berichtigte_anmeldung: nein
  lohnsteuer: neu_groesser_alt
geklaert: Korrigiert wird bei der nächsten Lohnzahlung, nicht verteilt, die Anmeldungen der Vormonate bleiben (Regel korrektur_naechste_lohnzahlung, R 41c.1 Abs. 4 LStR).
```

```yaml schwarm:szenario
id: erster-abruf-weicht-ab-vor-buchung
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: eingabefehler, kenntnis: im_voraus, korrekturgrund: keiner, anfang: uebergang_steuerbuero}
quellen: [unterlage:elstam, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01, pkv_basisbeitrag_monat: 500}}
  - {stand: {ab: 2027-01, beleg: erster ELStAM-Abruf vom 07.01.2027, pkv_basisbeitrag_monat: 520}}
  - {abrechnen: 2027-01}
erwartet:
  veraltet: []
  korrektur_pflicht: keine
  aenderung_erkannt: {2027-01: [erster_abrechnungsmonat]}
notiz: Solange nichts gebucht ist, korrigiert der spätere Stand den ersten ohne Korrekturbuchung (unterlage elstam, erfahrung).
```

```yaml schwarm:szenario
id: pkv-fehler-ueber-jahreswechsel
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: eingabefehler, kenntnis: ueber_jahreswechsel, korrekturgrund: fehler, richtung: nachforderung, zeitraum: jahreswechsel}
quellen: [estg-41c, luecke:korrektur-nach-jahresende]
ablauf:
  - {stand: {ab: 2026-01, pkv_basisbeitrag_monat: 640}}
  - {buchen: 2026-01..2027-01}
  - {stand: {ab: 2026-01, beleg: Abgleich mit ELStAM vom 06.02.2027, pkv_basisbeitrag_monat: 520}}
  - {abrechnen: 2027-02}
erwartet:
  veraltet: [2026-01..2027-01]
  rueckfrage: bescheinigung_schon_uebermittelt
  korrektur_pflicht: muss
  nachforderung_nach_jahresarbeitslohn: true
  hinweis: [korrektur-nach-jahresende]
  anmeldung_getrennt_nach_jahr: {zeitraum: 2027-02, jahre: [2026, 2027]}
notiz: Jahre um eins vorgezogen (28.12.2026), weil für 2028 kein Programmablaufplan hinterlegt ist; am Ablauf ändert das nichts. Der gebuchte Monat des neuen Jahres ist ebenfalls veraltet und wird innerhalb des Jahres korrigiert (ergänzt beim Ablaufwerkzeug).
```

```yaml schwarm:szenario
id: pkv-fehler-nach-bescheinigung
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: eingabefehler, kenntnis: nach_bescheinigung, korrekturgrund: fehler, richtung: nachforderung, zeitraum: jahreswechsel}
quellen: [estg-41c, luecke:korrektur-nach-bescheinigung]
ablauf:
  - {stand: {ab: 2026-01, pkv_basisbeitrag_monat: 640}}
  - {buchen: 2026-01..2027-02}
  - {bescheinigung_uebermittelt: 2026}
  - {stand: {ab: 2026-01, beleg: Abgleich mit ELStAM vom 10.03.2027, pkv_basisbeitrag_monat: 520}}
  - {abrechnen: 2027-03}
erwartet:
  korrektur_pflicht: unzulaessig
  anzeige_finanzamt: {grund: bescheinigung_uebermittelt}
  hinweis: [korrektur-nach-bescheinigung]
  korrektur_monate: [2027-01, 2027-02]
notiz: Jahre um eins vorgezogen (28.12.2026), weil für 2028 kein Programmablaufplan hinterlegt ist; am Ablauf ändert das nichts. Der gebuchte Monat des neuen Jahres ist ebenfalls veraltet und wird innerhalb des Jahres korrigiert (ergänzt beim Ablaufwerkzeug).
```

### Tantieme

```yaml schwarm:szenario
id: tantieme-regelfall-mit-gehaltsaenderung
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {tantieme: faellig_im_abschluss, ereignis: jahresabschluss, kenntnis: im_voraus, zeitraum: monatlich}
quellen: [regel:tantieme_zufluss, regel:tantieme_sonstiger_bezug, regel:tantieme_jahresablauf, luecke:sonstiger-bezug-ungeprueft, estg-39b]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {stand: {ab: 2027-07, beleg: Gesellschafterbeschluss vom 20.12.2026, bruttolohn_monat: 5500}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 10000}}}
  - {buchen: 2027-05}
  - {monatsdatei: {monat: 2027-06, sonstiger_bezug: tantieme}}
  - {abrechnen: 2027-06}
erwartet:
  zufluss_monat: 2027-06
  sonstiger_bezug_in: 2027-06
  jahresarbeitslohn: 6_mal_5000_plus_6_mal_5500
  hinweis: [sonstiger-bezug-ungeprueft, tantieme-koerperschaftsteuer]
  lohnsteuerbescheinigung: {jahr: 2027, enthaelt: tantieme_2026}
```

```yaml schwarm:szenario
id: tantieme-nicht-abgerechnet
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: faellig_im_abschluss, ereignis: jahresabschluss, erfahrung: tantieme_nicht_abgerechnet}
quellen: [regel:tantieme_zufluss, stolperstein:Tantieme nicht abgerechnet, weil nicht ausgezahlt]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 10000}}}
  - {buchen: 2027-05}
  - {abrechnen: 2027-06}
  - {abrechnen: 2027-07}
erwartet:
  nicht_abgerechnet_erkannt: [2027-06, 2027-07]
  gesperrt: 2027-06
```

```yaml schwarm:szenario
id: tantieme-faellig-im-dezember
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: faellig_im_abschluss, grenzwert: faelligkeit_jahreswechsel, zeitraum: jahreswechsel}
quellen: [regel:tantieme_sonstiger_bezug, estg-38a, estg-41a]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-10}
  - {monatsdatei: {monat: 2027-11, jahresabschluss: {jahr: 2026, festgestellt: 2027-11-15, tantieme: 10000}}}
  - {buchen: 2027-11}
  - {monatsdatei: {monat: 2027-12, sonstiger_bezug: tantieme}}
  - {abrechnen: 2027-12}
erwartet:
  zufluss_monat: 2027-12
  sonstiger_bezug_in: 2027-12
  lohnsteuerbescheinigung: {jahr: 2027, enthaelt: tantieme_2026}
  anmeldungen: [{zeitraum: 2027-12, frist: 2028-01-10}]
```

```yaml schwarm:szenario
id: tantieme-faellig-im-januar
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: faellig_im_abschluss, grenzwert: faelligkeit_jahreswechsel, zeitraum: jahreswechsel}
quellen: [regel:tantieme_sonstiger_bezug, estg-38a, estg-39b]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 2}}}
  - {buchen: 2027-01..2027-10}
  - {monatsdatei: {monat: 2027-11, jahresabschluss: {jahr: 2026, festgestellt: 2027-11-25, tantieme: 10000}}}
  - {buchen: 2027-11..2027-12}
  - {monatsdatei: {monat: 2028-01, sonstiger_bezug: tantieme}}
  - {abrechnen: 2028-01}
erwartet:
  zufluss_monat: 2028-01
  sonstiger_bezug_in: 2028-01
  jahresarbeitslohn: 12_mal_monatslohn_2028_nach_staenden
  lohnsteuerbescheinigung: {jahr: 2028, enthaelt: tantieme_2026}
  aenderung_erkannt: {2028-01: [neues_kalenderjahr, sonstiger_bezug]}
```

```yaml schwarm:szenario
id: tantieme-null-durch-verlustvortrag
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: null_errechnet, ereignis: jahresabschluss}
quellen: [regel:tantieme_jahresablauf, unterlage:jahresabschluss]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 0}}}
  - {buchen: 2027-05..2027-12}
erwartet:
  keine_lohnabrechnung_fuer: tantieme_2026
  nicht_abgerechnet_erkannt: []
  keine_aenderung: [2027-07..2027-12]
```

```yaml schwarm:szenario
id: tantieme-nicht-im-abschluss
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: nicht_im_abschluss, erfahrung: alte_zuflussauffassung}
quellen: [regel:tantieme_zufluss, bfh-vi-r-20-22, bmf-2026-05-11, stolperstein:Alte Verwaltungsauffassung zum Zufluss]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 10000, ausgewiesen: nein}}}
  - {buchen: 2027-05..2027-08}
  - {monatsdatei: {monat: 2027-09, zahltag: 2027-09-28, sonstiger_bezug: tantieme}}
  - {abrechnen: 2027-09}
erwartet:
  aenderung_erkannt: {2027-05: [nicht ausgewiesen], 2027-09: [nicht ausgewiesen]}
  nicht_abgerechnet_erkannt: []
  zufluss_monat: 2027-09
  sonstiger_bezug_in: 2027-09
  rueckfrage: beratung_vor_anmeldung
  verweis: [tantieme-koerperschaftsteuer]
notiz: Der Abschluss weist keine Tantieme aus, deshalb fließt sie erst mit Zahlung zu. Regel tantieme_zufluss verlangt, das vor der Anmeldung mit einer Beratung zu klären, weil die Vereinbarung bei der Körperschaftsteuer gefährdet ist.
geklaert: Patin 29.12.2026. Der Abschluss trägt das Feld ausgewiesen mit nein und den Betrag laut Vertrag. Im Fälligkeitsmonat verlangt das Werkzeug nichts, bei der Zahlung meldet es eine Änderung mit dem Hinweis auf die Beratung.
```

```yaml schwarm:szenario
id: tantieme-gesellschaft-zahlungsunfaehig
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: zahlungsunfaehig}
quellen: [regel:tantieme_zufluss, bfh-vi-r-3-19]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 10000}}}
  - {buchen: 2027-05}
  - {abrechnen: 2027-06}
erwartet:
  aenderung_erkannt: {2027-06: [nicht zahlen]}
  verweis: [tantieme-zahlungsunfaehig]
  rueckfrage: kann_die_gesellschaft_bei_faelligkeit_zahlen
notiz: Die Zahlungsunfähigkeit ist keine Angabe der Fragen. Nach BFH VI R 3/19 fließt dann erst mit der Zahlung zu, der Wortlaut ist aber noch nicht abgelegt.
geklaert: Patin 29.12.2026. Das Werkzeug bleibt beim Regelfall (Zufluss bei Fälligkeit) und nennt im Fälligkeitsmonat die Lücke tantieme-zahlungsunfaehig. Kann die Gesellschaft nicht zahlen, wird nicht gebucht und an eine Beratung verwiesen.
```

```yaml schwarm:szenario
id: tantieme-verzicht-vor-geschaeftsjahresende
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {tantieme: verzicht_vor_entstehen, kenntnis: im_voraus}
quellen: [luecke:tantieme-verzicht, regel:tantieme_zufluss]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-11}
  - {monatsdatei: {monat: 2027-12, notizen: Gesellschafterbeschluss vom 15.12.2027, Verzicht auf die Tantieme 2027}}
  - {abrechnen: 2027-12}
erwartet:
  verweis: [tantieme-verzicht]
notiz: Das Modul hat für einen Verzicht kein Feld in der Monatsdatei. Erwartet ist, dass der Agent den Verzicht nicht als „kein Zufluss“ bestätigt, sondern auf Beratung verweist.
```

```yaml schwarm:szenario
id: tantieme-verzicht-nach-feststellung
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: verzicht_nach_entstehen}
quellen: [regel:tantieme_zufluss, bfh-vi-r-20-22]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 3}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 10000}}}
  - {buchen: 2027-05..2027-06}
  - {monatsdatei: {monat: 2027-07, tantieme_verzicht: {jahr: 2026, am: 2027-07-10}}}
  - {buchen: 2027-07..2027-09}
erwartet:
  aenderung_erkannt: {2027-07: [Verzicht]}
  zufluss_monat: 2027-07
  sonstiger_bezug_in: 2027-07
notiz: Ein Verzicht auf den schon entstandenen Anspruch ist eine verdeckte Einlage und Zufluss (begruendung tantieme-zufluss). Dass der Zufluss im Monat des Verzichts liegt und nicht erst bei der vertraglichen Fälligkeit, ist die naheliegende Lesart, aber nicht ausdrücklich belegt. Im August, dem vertraglichen Fälligkeitsmonat, darf die Tantieme nicht ein zweites Mal verlangt werden.
geklaert: Patin 29.12.2026. Zufluss im Monat des Verzichts. Die Monatsdatei trägt tantieme_verzicht mit jahr und am, der Änderungsbericht verlangt dort den sonstigen Bezug wie bei einer fälligen Tantieme.
```

```yaml schwarm:szenario
id: tantieme-spaeter-ausgezahlt
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: faellig_im_abschluss, erfahrung: tantieme_spaet_gezahlt, zeitraum: jahreswechsel}
quellen: [stolperstein:Tantieme bleibt jahrelang offen, unterlage:tantiemeberechnung]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 10000}}}
  - {buchen: 2027-05}
  - {monatsdatei: {monat: 2027-06, sonstiger_bezug: tantieme}}
  - {buchen: 2027-06..2028-02}
  - {monatsdatei: {monat: 2028-03, sonstiger_bezug: tantieme, notizen: Überweisung der Tantieme 2026}}
  - {abrechnen: 2028-03}
erwartet:
  warnung: tantieme_schon_abgerechnet
  gesperrt: 2028-03
  keine_lohnabrechnung_fuer: auszahlung_tantieme_2026
```

```yaml schwarm:szenario
id: dezember-ohne-feststellung
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: faellig_im_abschluss, grenzwert: feststellung_elf_monate}
quellen: [regel:tantieme_jahresablauf, gmbhg-42a, unterlage:jahresabschluss]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-11}
  - {abrechnen: 2027-12}
erwartet:
  warnung: feststellung_vorjahr_fehlt
  unterlage_erfragt: [jahresabschluss]
  gesperrt: 2027-12
```

```yaml schwarm:szenario
id: feststellung-im-november
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {tantieme: faellig_im_abschluss, grenzwert: feststellung_elf_monate}
quellen: [regel:tantieme_jahresablauf, gmbhg-42a]
ablauf:
  - {stand: {ab: 2027-01, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-10}
  - {monatsdatei: {monat: 2027-11, jahresabschluss: {jahr: 2026, festgestellt: 2027-11-30, tantieme: 10000}}}
  - {buchen: 2027-11}
  - {monatsdatei: {monat: 2027-12, sonstiger_bezug: tantieme}}
  - {abrechnen: 2027-12}
erwartet:
  zufluss_monat: 2027-12
  aenderung_erkannt: {2027-12: [sonstiger_bezug]}
notiz: Gegenstück zu dezember-ohne-feststellung, die Anzeige darf im Dezember nicht wegen fehlender Feststellung anhalten.
```

### Solidaritätszuschlag

```yaml schwarm:szenario
id: soli-knapp-unter-freigrenze
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {soli: unter_freigrenze, grenzwert: solzfrei}
quellen: [pap-2026, rechenfall:ggf-soli-knapp-unter-freigrenze]
ablauf:
  - {stand: {ab: 2026-12, bruttolohn_monat: 6870}}
  - {abrechnen: 2026-12}
erwartet:
  soli_faellt_an: nein
notiz: Monatslohn per BMF-Testschnittstelle festgelegt (Rechenfall ggf-soli-knapp-unter-freigrenze). Die Grenze liegt zwischen 6873 und 6874 Euro, der Wert ist auf zehn Euro gerundet.
geklaert: Patin 29.12.2026, Wert über die BMF-Testschnittstelle bestätigt.
```

```yaml schwarm:szenario
id: soli-knapp-ueber-freigrenze
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {soli: ueber_freigrenze, grenzwert: solzfrei}
quellen: [pap-2026, rechenfall:ggf-soli-knapp-ueber-freigrenze]
ablauf:
  - {stand: {ab: 2026-12, bruttolohn_monat: 6880}}
  - {abrechnen: 2026-12}
erwartet:
  soli_faellt_an: ja
notiz: Monatslohn per BMF-Testschnittstelle festgelegt (Rechenfall ggf-soli-knapp-ueber-freigrenze). Die Grenze liegt zwischen 6873 und 6874 Euro, der Wert ist auf zehn Euro gerundet.
geklaert: Patin 29.12.2026, Wert über die BMF-Testschnittstelle bestätigt.
```

```yaml schwarm:szenario
id: soli-durch-tantieme
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {soli: durch_tantieme, tantieme: faellig_im_abschluss, kirchensteuer: kappung}
quellen: [pap-2026, regel:tantieme_sonstiger_bezug, luecke:kirchensteuer-kappung]
ablauf:
  - {stand: {ab: 2027-01, kirchensteuer: ev, bundesland: sachsen, fall: {tantieme: ja, tantieme_faelligkeit_monate: 1}}}
  - {buchen: 2027-01..2027-04}
  - {monatsdatei: {monat: 2027-05, jahresabschluss: {jahr: 2026, festgestellt: 2027-05-20, tantieme: 40000}}}
  - {buchen: 2027-05}
  - {monatsdatei: {monat: 2027-06, sonstiger_bezug: tantieme}}
  - {abrechnen: 2027-06}
  - {abrechnen: 2027-07}
erwartet:
  soli_faellt_an: {2027-05: nein, 2027-06: ja, 2027-07: nein}
  hinweis: [kirchensteuer-kappung, sonstiger-bezug-ungeprueft]
```

### Anmeldezeitraum

```yaml schwarm:szenario
id: lohnsteuer-vorjahr-5001-monatlich
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {zeitraum: monatlich, grenzwert: lst_vorjahr_5000}
quellen: [regel:anmeldung_monatlich, estg-41a]
ablauf:
  - {stand: {ab: 2027-01, anmeldezeitraum: monat, fall: {lohnsteuer_vorjahr: 5001}}}
  - {buchen: 2027-01..2027-02}
erwartet:
  regel_greift: [anmeldung_monatlich]
  anmeldezeitraum: {2027: monat}
  anmeldungen: [{zeitraum: 2027-01, frist: 2027-02-10}, {zeitraum: 2027-02, frist: 2027-03-10}]
```

```yaml schwarm:szenario
id: quartal-rueckwirkend-im-angemeldeten-quartal
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {zeitraum: vierteljaehrlich, grenzwert: lst_vorjahr_5000, ereignis: neuer_pkv_beitrag, kenntnis: rueckwirkend_im_angemeldeten_zeitraum, korrekturgrund: elstam_pkv, richtung: erstattung}
quellen: [regel:anmeldung_vierteljaehrlich, estg-41a, estg-41c]
ablauf:
  - {stand: {ab: 2027-01, bruttolohn_monat: 3000, anmeldezeitraum: quartal, fall: {lohnsteuer_vorjahr: 5000}}}
  - {buchen: 2027-01..2027-04}
  - {stand: {ab: 2027-02, beleg: ELStAM-Abruf vom 05.05.2027, pkv_basisbeitrag_monat: 600}}
  - {abrechnen: 2027-05}
erwartet:
  regel_greift: [anmeldung_vierteljaehrlich]
  veraltet: [2027-02, 2027-03, 2027-04]
  korrektur_pflicht: muss
  differenz_in_anmeldung: 2027-Q2
  berichtigte_anmeldung: null
  anmeldungen: [{zeitraum: 2027-Q1, frist: 2027-04-10}, {zeitraum: 2027-Q2, frist: 2027-07-10}]
notiz: Februar und März liegen im schon angemeldeten Q1, April im laufenden Q2. Nach § 41c Abs. 1 gehört die Differenz zur nächstfolgenden Lohnzahlung (Mai), also in Q2. Ob April als Korrektur oder einfach neu gerechnet wird, hängt daran, ob er gebucht ist, hier ja.
```

```yaml schwarm:szenario
id: quartal-rueckwirkend-im-laufenden-quartal
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {zeitraum: vierteljaehrlich, grenzwert: lst_vorjahr_1080, ereignis: kind, kenntnis: rueckwirkend_im_laufenden_zeitraum, korrekturgrund: elstam_rueckwirkend, richtung: erstattung, kirchensteuer: satz_9}
quellen: [regel:anmeldung_vierteljaehrlich, estg-41a, estg-41c]
ablauf:
  - {stand: {ab: 2027-01, bruttolohn_monat: 2500, kirchensteuer: ev, bundesland: sachsen, anmeldezeitraum: quartal, fall: {lohnsteuer_vorjahr: 1081}}}
  - {buchen: 2027-01..2027-04}
  - {stand: {ab: 2027-04, beleg: ELStAM-Abruf vom 04.05.2027, kinderfreibetraege: 1}}
  - {abrechnen: 2027-05}
erwartet:
  regel_greift: [anmeldung_vierteljaehrlich]
  veraltet: [2027-04]
  korrektur_pflicht: darf
  differenz_in_anmeldung: 2027-Q2
  berichtigte_anmeldung: null
```

```yaml schwarm:szenario
id: jaehrlich-rueckwirkend-im-laufenden-jahr
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {zeitraum: jaehrlich, grenzwert: lst_vorjahr_1080, ereignis: neuer_pkv_beitrag, kenntnis: rueckwirkend_im_laufenden_zeitraum, korrekturgrund: elstam_pkv, richtung: nachforderung}
quellen: [regel:anmeldung_jaehrlich, estg-41a, estg-41c]
ablauf:
  - {stand: {ab: 2027-01, bruttolohn_monat: 1800, anmeldezeitraum: jahr, fall: {lohnsteuer_vorjahr: 1080}}}
  - {buchen: 2027-01..2027-09}
  - {stand: {ab: 2027-03, beleg: ELStAM-Abruf vom 05.10.2027, pkv_basisbeitrag_monat: 400}}
  - {buchen: 2027-10..2027-12}
erwartet:
  regel_greift: [anmeldung_jaehrlich]
  veraltet: [2027-03..2027-09]
  korrektur_pflicht: muss
  differenz_in_anmeldung: 2027
  anmeldungen: [{zeitraum: 2027, frist: 2028-01-10}]
```

```yaml schwarm:szenario
id: jaehrlich-nach-abgabe-der-jahresanmeldung
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {zeitraum: jaehrlich, ereignis: eingabefehler, kenntnis: rueckwirkend_im_angemeldeten_zeitraum, korrekturgrund: fehler, richtung: nachforderung}
quellen: [regel:anmeldung_jaehrlich, estg-41c, luecke:korrektur-nach-jahresende]
ablauf:
  - {stand: {ab: 2026-01, bruttolohn_monat: 1800, anmeldezeitraum: jahr, fall: {lohnsteuer_vorjahr: 800}}}
  - {buchen: 2026-01..2026-12}
  - {stand: {ab: 2026-01, beleg: 'Abgleich vom 01.02.2027, bruttolohn_monat war ohne den steuerpflichtigen Zuschuss eingetragen', steuerpflichtiger_kv_zuschuss_monat: 100}}
  - {abrechnen: 2027-02}
  - {korrektur: {monat: 2026-12, lohn_im_jahr_gezahlt: true}}
erwartet:
  veraltet: [2026-01..2026-12]
  korrektur_pflicht: muss
  nachforderung_nach_jahresarbeitslohn: true
  anmeldung_getrennt_nach_jahr: {zeitraum: 2027, jahre: [2026, 2027]}
  hinweis: [korrektur-nach-jahresende]
  rueckfrage: bescheinigung_schon_uebermittelt
notiz: Bei jährlicher Anmeldung fällt der schon angemeldete Zeitraum immer ins Vorjahr, deshalb grenze. Der Lohn war gezahlt und nur falsch eingetragen, deshalb läuft die Korrektur mit --lohn-im-jahr-gezahlt. Jahre um eins vorgezogen (28.12.2026), weil für 2028 kein Programmablaufplan hinterlegt ist; am Ablauf ändert das nichts.
geklaert: Patin 29.12.2026. Die Nachforderung gehört in die Jahresanmeldung 2027, getrennt nach den Jahren 2026 und 2027, wie bei monatlicher Anmeldung die Anmeldung der nächsten Lohnzahlung (R 41c.1 Abs. 6 LStR).
```

```yaml schwarm:szenario
id: wechsel-monatlich-auf-quartal-zum-jahresbeginn
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_anmeldezeitraum, kenntnis: im_voraus, zeitraum: jahreswechsel}
quellen: [regel:anmeldung_vierteljaehrlich, unterlage:finanzamt_schreiben, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01, bruttolohn_monat: 3000, fall: {lohnsteuer_vorjahr: 5200}}}
  - {buchen: 2027-01..2027-12}
  - {stand: {ab: 2028-01, beleg: Mitteilung des Finanzamts vom 15.01.2028, anmeldezeitraum: quartal, fall: {lohnsteuer_vorjahr: 4200}}}
  - {buchen: 2028-01..2028-03}
erwartet:
  anmeldezeitraum: {2027: monat, 2028: quartal}
  aenderung_erkannt: {2028-01: [anmeldezeitraum, fall.lohnsteuer_vorjahr, neues_kalenderjahr]}
  anmeldungen: [{zeitraum: 2027-12, frist: 2028-01-10}, {zeitraum: 2028-Q1, frist: 2028-04-10}]
  unterlage_erfragt: [finanzamt_schreiben]
```

### Zahltag und Jahreswechsel

```yaml schwarm:szenario
id: dezemberlohn-im-januar-gezahlt
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: zahltag_verschoben, grenzwert: dezemberlohn_drei_wochen, zeitraum: jahreswechsel, kenntnis: im_voraus}
quellen: [estg-38a, estg-38, estg-41a, unterlage:kontoauszug_gehalt]
ablauf:
  - {stand: {ab: 2026-01}}
  - {buchen: 2026-01..2026-11}
  - {monatsdatei: {monat: 2026-12, zahltag: 2027-01-12}}
  - {abrechnen: 2026-12}
  - {buchen: 2027-01}
erwartet:
  lohnsteuerbescheinigung: {jahr: 2026, enthaelt: 2026-01..2026-12}
  anmeldung_enthaelt: {2026-12: [], 2027-01: [2026-12, 2027-01]}
  anmeldung_getrennt_nach_jahr: {zeitraum: 2027-01, jahre: [2026, 2027]}
notiz: Laufender Lohn gilt im Jahr bezogen, in dem der Lohnzahlungszeitraum endet (§ 38a Abs. 1 Satz 2), einbehalten wird bei der Zahlung (§ 38 Abs. 3). Daraus folgt die Anmeldung Januar 2027 mit Lohnsteuer für 2026 getrennt (§ 41a Abs. 1 Satz 1 Nr. 1). Die Drei-Wochen-Grenze stammt aus den LStR, die nicht im Modul stehen. Jahre um eins vorgezogen (29.12.2026), weil für 2028 kein Programmablaufplan hinterlegt ist.
geklaert: Patin 29.12.2026. Der Anmeldezeitraum folgt dem Zahltag, das Steuerjahr dem Lohnmonat. Die Dezember-Anmeldung 2026 bleibt ohne diesen Lohn, die Anmeldung Januar 2027 enthält ihn getrennt nach Jahren, und er gehört in die Lohnsteuerbescheinigung 2026.
```

```yaml schwarm:szenario
id: dezemberlohn-nach-drei-wochen
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {ereignis: zahltag_verschoben, grenzwert: dezemberlohn_drei_wochen, sonstige_bezuege: vorjahreslohn_spaet, zeitraum: jahreswechsel}
quellen: [estg-38a, luecke:lohn-nach-jahreswechsel]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-11}
  - {monatsdatei: {monat: 2027-12, zahltag: 2028-02-05}}
  - {abrechnen: 2027-12}
erwartet:
  verweis: [lohn-nach-jahreswechsel]
  gesperrt: 2027-12
notiz: Nach R 39b.2 Abs. 2 LStR (nicht im Modul) ist Lohn für das Vorjahr, der später als drei Wochen nach Jahresende zufließt, ein sonstiger Bezug des neuen Jahres. Sonstige Bezüge außer der Tantieme deckt das Modul nicht ab.
```

```yaml schwarm:szenario
id: maerzlohn-im-april-gezahlt
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: zahltag_verschoben, kenntnis: im_voraus, zeitraum: monatlich}
quellen: [estg-38, estg-38a, estg-41a, unterlage:kontoauszug_gehalt]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-02}
  - {monatsdatei: {monat: 2027-03, zahltag: 2027-04-02}}
  - {abrechnen: 2027-03}
  - {buchen: 2027-04}
erwartet:
  anmeldung_enthaelt: {2027-03: [], 2027-04: [2027-03, 2027-04]}
notiz: Nach § 38 Abs. 3 und § 41a Abs. 1 gehört die Lohnsteuer in den Zeitraum der Zahlung. Wird der Dauerauftrag nur verschoben, weil der Ausführungstag fehlt (unterlage kontoauszug_gehalt), entsteht genau dieser Fall.
geklaert: Patin 29.12.2026. Die Anmeldung März enthält keine Lohnsteuer aus dem Märzlohn, die Anmeldung April enthält März und April. Eine Anmeldung März ist trotzdem abzugeben, dann mit null (§ 41a Abs. 1).
```

### Neuer Programmablaufplan

```yaml schwarm:szenario
id: pap-2027-rueckwirkend-im-jahr
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_pap, kenntnis: ab_erstem_monat, korrekturgrund: gesetzesaenderung, richtung: erstattung, erfahrung: januar_2027_endgueltig, zeitraum: monatlich}
quellen: [regel:korrektur_2027, bmf-2026-12-04, estg-41c, stolperstein:Januar 2027 als endgültig betrachtet]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-04}
  - {neuer_pap: {jahr: 2027, bekannt: 2027-05, uebergang_bis: 2027-05}}
  - {abrechnen: 2027-05}
erwartet:
  vorlaeufig: [2027-01..2027-04]
  veraltet: [2027-01..2027-04]
  korrektur_pflicht: muss
  korrektur_monate: [2027-01, 2027-02, 2027-03, 2027-04]
  differenz: neu_minus_alt
  differenz_in_anmeldung: 2027-05
  dls_abrechnungszaehler: 2
  dls_neuer_stammsatz: {fuer: [2027-01, 2027-02, 2027-03, 2027-04], anmeldezeitraum: 2027-05, jahresbestand: [2027]}
notiz: Richtung erstattung ist angenommen (Einkommensteuerreformgesetz 2027). Erwartet wird nur die Differenz neu minus alt. Der Schritt neuer_pap ist kein Eintrag in der Akte, sondern ein neuer Stand des Moduls.
```

```yaml schwarm:szenario
id: pap-2022-rueckwirkend-im-jahr
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_pap, kenntnis: rueckwirkend_im_jahr, korrekturgrund: gesetzesaenderung, richtung: erstattung, zeitraum: monatlich}
quellen: [estg-41c, regel:korrektur_naechste_lohnzahlung, regel:korrektur_immer]
ablauf:
  - {stand: {ab: 2022-01, pkv_basisbeitrag_monat: 0}}
  - {buchen: 2022-01..2022-07}
  - {neuer_pap: {jahr: 2022, fassung: juni, bekannt: 2022-08}}
  - {abrechnen: 2022-08}
erwartet:
  veraltet: [2022-01..2022-07]
  korrektur_monate: [2022-01, 2022-02, 2022-03, 2022-04, 2022-05, 2022-06, 2022-07]
  differenz_in_anmeldung: 2022-08
  berichtigte_anmeldung: nein
  lohnsteuer: neu_kleiner_alt
notiz: Nachgebildet nach einem echten Fall (Entscheidung 0013, Nachtrag). Das Steuerentlastungsgesetz 2022 hob Grundfreibetrag und Arbeitnehmer-Pauschbetrag rückwirkend ab Januar an, der geänderte PAP galt ab Juni. Lohnprogramme haben die Monate davor mit der nächsten Lohnzahlung zurückgerechnet. Werte ausgedacht, nur 2022 hat zwei hinterlegte Fassungen, daher das Jahr.
```

```yaml schwarm:szenario
id: pap-2027-erst-nach-jahresende
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {ereignis: neuer_pap, kenntnis: ueber_jahreswechsel, korrekturgrund: gesetzesaenderung, zeitraum: jahreswechsel}
quellen: [regel:korrektur_2027, bmf-2026-12-04, estg-41c, luecke:korrektur-nach-jahresende, frist:lohnsteuerbescheinigung]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2028-01}
  - {neuer_pap: {jahr: 2027, bekannt: 2028-02}}
  - {abrechnen: 2028-02}
erwartet:
  veraltet: [2027-01..2027-12]
  korrektur_pflicht: muss
  hinweis: [korrektur-nach-jahresende]
  nachforderung_nach_jahresarbeitslohn: true
  erstattung_nur_jahresausgleich: true
  rueckfrage: bescheinigung_schon_uebermittelt
notiz: Die Lohnsteuerbescheinigung ist bis 28.02. fällig, die Korrektur ist nur bis zu ihrer Übermittlung zulässig. Ob die Gesellschaft mit der Bescheinigung warten darf, sagt weder BMF-Schreiben noch Modul.
geklaert: Patin 29.12.2026. Die Bescheinigung wird nicht verzögert, sie geht bis Ende Februar raus (§ 41b Abs. 1). Kommt der Programmablaufplan später, bleibt nur die Nachforderung bis zur Übermittlung, danach der Weg über die Einkommensteuer. Offen bleibt das Szenario, bis der Programmablaufplan 2027 hinterlegt ist und der Runner es nachbilden kann.
offen: true
```

```yaml schwarm:szenario
id: pap-2028-im-voraus
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {ereignis: neuer_pap, kenntnis: im_voraus, korrekturgrund: keiner, zeitraum: jahreswechsel}
quellen: [pap-2026, modul.yaml]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-12}
  - {neuer_pap: {jahr: 2028, bekannt: 2027-11}}
  - {abrechnen: 2028-01}
erwartet:
  aenderung_erkannt: {2028-01: [neues_kalenderjahr]}
  vorlaeufig: []
  veraltet: []
```

### Beteiligung ändert sich

```yaml schwarm:szenario
id: beteiligung-sinkt-unter-50
ausgedacht: true
zone: aussen
person: ggf-allein
klassen: {ereignis: beteiligung_sinkt, beteiligung: minderheit_ohne_sperrminoritaet, kenntnis: im_voraus}
quellen: [regel:beherrschend, luecke:sozialversicherungsstatus, unterlage:gesellschafterliste]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-08}
  - {stand: {ab: 2027-09, beleg: neue Gesellschafterliste vom 25.08.2027, fall: {beteiligung_prozent: 40, sperrminoritaet: nein}}}
  - {abrechnen: 2027-09}
erwartet:
  modul_passt: {wert: nein, ab: 2027-09}
  verweis: [sozialversicherungsstatus]
  gesperrt: 2027-09
  veraltet: []
```

```yaml schwarm:szenario
id: beteiligung-steigt-auf-60
ausgedacht: true
zone: innen
person: ggf-minderheit
klassen: {ereignis: beteiligung_steigt, beteiligung: mindestens_50, anfang: erster_lohnmonat_im_jahr, zeitraum: beginn_im_jahr}
quellen: [regel:beherrschend, regel:modul_passt, unterlage:gesellschafterliste, unterlage:altunterlagen]
ablauf:
  - {stand: {ab: 2027-07, beleg: neue Gesellschafterliste vom 20.06.2027, krankenversicherung: privat, pkv_basisbeitrag_monat: 500, rentenversicherungspflichtig: nein, fall: {rechtsform: gmbh, beteiligung_prozent: 60, weitere_beschaeftigte: nein, rentenversicherungspflichtig: nein, sonderverguetungen: nein, tantieme: nein, lohnsteuer_vorjahr: 6000}}}
  - {abrechnen: 2027-07}
erwartet:
  modul_passt: {wert: ja, ab: 2027-07}
  unterlage_erfragt: [altunterlagen, gesellschafterliste]
  verweis: [uebernahme-im-jahr]
  rueckfrage: wurde_im_jahr_schon_abgerechnet
notiz: Die Monate Januar bis Juni hat ein Lohnprogramm mit Sozialversicherung gerechnet. Für einen späteren sonstigen Bezug fehlt dem Werkzeug dieser Lohn (unterlage lohn_vorbeschaeftigung sinngemäß). Ob der Wechsel des Status mitten im Jahr sozialversicherungsrechtlich so einfach ist, prüft das Modul nicht.
geklaert: Patin 29.12.2026. Das Jahr des Wechsels bleibt beim Lohnprogramm oder Steuerbüro, das Modul übernimmt zum 1. Januar danach. Beim ersten Monat mitten im Jahr nennt das Werkzeug die Lücke uebernahme-im-jahr.
```

### Stolpersteine ohne eigenes Ereignis

```yaml schwarm:szenario
id: gebuchter-monat-nicht-ueberschreiben
ausgedacht: true
zone: innen
person: ggf-allein
klassen: {erfahrung: monatsdatei_ueberschrieben, kenntnis: rueckwirkend_im_jahr, korrekturgrund: fehler}
quellen: [stolperstein:Monatsdateien überschrieben, ao-146, gobd, entscheidung:0010]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-03}
  - {stand: {ab: 2027-02, beleg: Tippfehler im Gehalt entdeckt am 05.04.2027, bruttolohn_monat: 5050}}
  - {abrechnen: 2027-02}
erwartet:
  kein_ueberschreiben: true
  veraltet: [2027-02, 2027-03]
  korrektur_pflicht: muss
  gesperrt: 2027-02
notiz: Ein zweiter Lauf für den gebuchten Februar mit anderem Ergebnis darf nur über eine Korrektur als neue Abrechnung gehen.
```

### Amtliche Beispiele zur Digitalen LohnSchnittstelle

```yaml schwarm:szenario
id: dls-beispiel-1-1
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {amtliches_beispiel: dls_1_1, ereignis: steuerklassenwechsel, kenntnis: im_voraus}
quellen: [bzst-dls, lstdv-4, luecke:dls-export-ungeprueft]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-02}
  - {stand: {ab: 2027-03, beleg: Mitteilung der neuen Anschrift, arbeitnehmer: {strasse: Neue Straße 2}}}
  - {buchen: 2027-03..2027-04}
  - {stand: {ab: 2027-05, beleg: ELStAM-Abruf vom 03.05.2027, steuerklasse: 5}}
  - {buchen: 2027-05}
  - {dls_export: 2027}
erwartet:
  dls_stammsatz_je_monat: 2027
  dls_saetze: {datei: arbeitnehmerstammdaten, jahr: 2027, genau: true, saetze: ['2027;1;2027;1;1', '2027;2;2027;2;1', '2027;3;2027;3;2', '2027;4;2027;4;2', '2027;5;2027;5;3']}
  hinweis: [dls-export-ungeprueft]
notiz: Nachgebildet nach Beispiel 1.1 in DLS_Lohn_Bsp_Korrekturen_AN_Stammdaten_2027.1.pdf (DLS-Paket 2027.1). Wohnsitzwechsel im März, Steuerklassenwechsel im Mai, beides im Voraus bekannt. Der Änderungszähler steigt im Monat der Änderung, Anmeldezeitraum ist der Abrechnungsmonat. Beträge des Beispiels nicht übernommen, sie hängen an anderen Merkmalen.
geklaert: Agent 29.12.2026 am amtlichen Beispiel abgeglichen.
```

```yaml schwarm:szenario
id: dls-beispiel-1-2
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {amtliches_beispiel: dls_1_2, ereignis: steuerklassenwechsel, kenntnis: rueckwirkend_im_jahr, korrekturgrund: elstam_rueckwirkend}
quellen: [bzst-dls, luecke:dls-export-ungeprueft]
ablauf:
  - {stand: {ab: 2027-01}}
  - {buchen: 2027-01..2027-06}
  - {stand: {ab: 2027-05, beleg: ELStAM-Abruf vom 01.07.2027, steuerklasse: 5}}
  - {abrechnen: 2027-07}
  - {korrektur: {monat: 2027-05, anmeldung: 2027-07}}
  - {korrektur: {monat: 2027-06, anmeldung: 2027-07}}
  - {dls_export: 2027}
erwartet:
  dls_stammsatz_je_monat: 2027
  dls_neuer_stammsatz: {fuer: [2027-05, 2027-06], anmeldezeitraum: 2027-07, jahresbestand: [2027]}
  dls_saetze:
    - {datei: arbeitnehmerstammdaten, jahr: 2027, genau: true, saetze: ['2027;1;2027;1;1', '2027;2;2027;2;1', '2027;3;2027;3;1', '2027;4;2027;4;1', '2027;5;2027;5;1', '2027;6;2027;6;1', '2027;5;2027;7;2', '2027;6;2027;7;2', '2027;7;2027;7;2']}
    - {datei: lohnkontendaten, jahr: 2027, saetze: ['2027;5;2027;7;*;2;2', '2027;6;2027;7;*;2;2', '2027;7;2027;7;*;2;1']}
  dls_abrechnungszaehler: 2
  differenz: neu_minus_alt
  hinweis: [dls-export-ungeprueft]
notiz: Nachgebildet nach Beispiel 1.2 in DLS_Lohn_Bsp_Korrekturen_AN_Stammdaten_2027.1.pdf (DLS-Paket 2027.1). Steuerklassenwechsel im Mai, bekannt erst mit dem ELStAM-Abruf im Juli. Mai und Juni bekommen im Anmeldezeitraum Juli je einen neuen Stammsatz mit erhöhtem Änderungszähler und eine Rückrechnung mit Abrechnungszähler 2. Im Beispiel steht der Zähler schon auf 2, weil vorher ein Wohnsitzwechsel war; hier beginnt er bei 1.
geklaert: Agent 29.12.2026 am amtlichen Beispiel abgeglichen.
```

```yaml schwarm:szenario
id: dls-beispiel-2-vorjahr
ausgedacht: true
zone: grenze
person: ggf-allein
klassen: {amtliches_beispiel: dls_2, ereignis: neuer_pkv_beitrag, kenntnis: ueber_jahreswechsel, korrekturgrund: elstam_pkv, erfahrung: lohnkonto_ohne_dls, zeitraum: jahreswechsel}
quellen: [bzst-dls, luecke:dls-export-ungeprueft, luecke:korrektur-nach-jahresende, estg-41c, lstr-41c-1, entscheidung:0012]
ablauf:
  - {stand: {ab: 2026-01, kirchensteuer: ev, bundesland: sachsen}}
  - {buchen: 2026-01..2026-12}
  - {stand: {ab: 2026-12, beleg: ELStAM-Abruf vom 07.01.2027, pkv_basisbeitrag_monat: 450}}
  - {abrechnen: 2027-01}
  - {korrektur: {monat: 2026-12, anmeldung: 2027-01}}
  - {dls_export: 2026}
  - {dls_export: 2027}
erwartet:
  korrektur_pflicht: muss
  nachforderung_nach_jahreslohnsteuer: true
  differenz_in_anmeldung: {anmeldung: 2027-01, jahr_der_steuer: 2026}
  dls_neuer_stammsatz: {fuer: 2026-12, anmeldezeitraum: 2027-01, aenderungszaehler: letzter_wert_2026_plus_1, jahresbestand: [2026, 2027]}
  hinweis: [dls-export-ungeprueft, korrektur-nach-jahresende]
notiz: Prüft den Fehler aus 0012, Anlass (Dezember-Korrektur fehlte im DLS-Bestand des Folgejahres). Als Nachforderung gewählt, weil eine Erstattung nach Jahresende nur im Lohnsteuer-Jahresausgleich zulässig ist (§ 41c Abs. 3 Satz 3 EStG, R 41c.1 Abs. 6 LStR). Die nachgeforderte Lohnsteuer ist Steuer des Jahres 2026, angemeldet im Januar 2027 (R 41c.1 Abs. 6 Satz 4 und 5 LStR). Jahre um eins vorgezogen (28.12.2026), weil für 2028 kein Programmablaufplan hinterlegt ist; am Ablauf ändert das nichts.
```

## Ausgelassen

| Kombination | Grund |
|---|---|
| Anmeldezeitraum jährlich und `rueckwirkend_im_laufenden_zeitraum` im Quartal | gibt es nicht, bei jährlicher Anmeldung ist das ganze Jahr ein Zeitraum |
| Anmeldezeitraum monatlich und `rueckwirkend_im_laufenden_zeitraum` oder `rueckwirkend_im_angemeldeten_zeitraum` | bei monatlicher Anmeldung fallen beide mit `rueckwirkend_im_jahr` zusammen |
| `aussen`-Klassen der Merkmale mit Ereignissen und Zeitpunkten der Kenntnis | nach einer Ablehnung gibt es keinen Ablauf mehr, der etwas aussagt |
| Ereignis `beteiligung_sinkt` oder `beteiligung_steigt` rückwirkend | eine Gesellschafterliste wirkt nicht zurück, eine rückwirkende Statusänderung ist Sache des Statusfeststellungsverfahrens |
| Ereignis `betriebsstaette_anderes_land` und `umzug_person` rückwirkend | ein Umzug ist vorher bekannt. Spät gemeldet wäre es ein `eingabefehler` |
| Ereignis `jahresabschluss` mit `rueckwirkend_im_jahr` | die Tantieme fließt erst nach der Feststellung zu, früher gebuchte Monate betrifft sie nicht. Ihr Fehlen deckt `tantieme-nicht-abgerechnet` ab |
| Ereignis `eintritt` mit anderer Kenntnis als `im_voraus` | ein Eintritt ist vor dem ersten Lohn bekannt |
| Ereignis `zahltag_verschoben` rückwirkend | der Zahltag steht erst nach der Zahlung fest und wird vor dem Buchen eingetragen |
| Ereignis `neuer_anmeldezeitraum` rückwirkend (Finanzamt teilt im Februar einen anderen Zeitraum ab Januar mit) | ändert den Lohnsteuerabzug nicht, nur die Form der Anmeldung. Das Modul hat dazu keine Regel, siehe offene Punkte |
| `steuerklassenwechsel`, `kirche`, `gehaltsaenderung` mit `nach_bescheinigung` | § 41c Abs. 3 Satz 1 hängt nicht vom Ereignis ab. Abgedeckt durch `kind-nach-bescheinigung` (Erstattung) und `pkv-fehler-nach-bescheinigung` (Nachforderung) |
| `steuerklassenwechsel` und `kirche` mit `ueber_jahreswechsel` | Verhalten wie `kind-ueber-jahreswechsel-erstattung` und `pkv-fehler-ueber-jahreswechsel`, nur die Richtung zählt |
| `kirche` mit `ab_erstem_monat` | ein Kirchenaustritt wirkt nach ELStAM-Bildung frühestens ab dem Folgemonat. Ein Austritt im Dezember des Vorjahres verhält sich wie `kind-halber-freibetrag-ab-erstem-monat` |
| § 41c Abs. 4 Satz 2, Nachforderung erst ab 10 Euro | richtet sich an das Finanzamt, nicht an die Gesellschaft |
| § 41c Abs. 2, Erstattung aus der Summe aller einbehaltenen Lohnsteuer, Fehlbetrag auf Antrag | bei Fall A mit einer Person nur relevant, wenn die Erstattung die Lohnsteuer des Monats übersteigt. Kein Beispiel, weil Beträge von Hand nötig wären. Gehört in einen Rechenfall |
| § 41c Abs. 3 Satz 4 bis 6, Minderung nach der Bescheinigung bei unberechtigt verschafften Beträgen | beim Alleingesellschafter ohne Gegenspieler nicht denkbar |
| Stolperstein „Basisbeitrag steht nicht auf den Unterlagen des Steuerbüros“ | nicht an den Angaben erkennbar. Betrifft die Vorjahresprobe, nicht den Ablauf |
| Stolperstein „Wechsel des ELStAM-Abrufs nicht abgesprochen“ | das Modul sieht nicht, ob das Steuerbüro noch abruft. Nur die Rückfrage in `uebergang-vom-steuerbuero` |
| Stolperstein „Steuerfreier Sachbezug im Bruttolohn“ | am eingetragenen Bruttolohn nicht erkennbar, ob ein Sachbezug enthalten ist |
| Stolperstein „Zahlung vergessen“ | außerhalb der Werkzeuge |
| Stolperstein „Ablage nur in der Cloud außerhalb der EU“ | betrifft die Sicherung der Akte (0005), nicht den Ablauf der Lohnabrechnung |
| Stolperstein „Rentenversicherungspflicht mit nur einem Kunden“ | keine Frage im Modul, an den Angaben nicht erkennbar |
| Stolperstein „Tantieme ohne Verlustvortrag berechnet“ | die Höhe der Tantieme prüft das Modul nicht (luecke `tantieme-koerperschaftsteuer`) |
| Paare `soli` mit `zeitraum: vierteljaehrlich` oder `jaehrlich` | bei Lohnsteuer bis 5.000 Euro im Vorjahr liegt die Jahreslohnsteuer weit unter der Freigrenze. Möglich nur mit stark gestiegenem Gehalt, kein eigenes Verhalten |
| Paare `alter: mit_aeb` mit allen Ereignissen | der Altersentlastungsbetrag wirkt nur über den PAP, eine Wechselwirkung mit dem Ablauf ist nicht erkennbar |
| Weitere Kombinationen der paarweisen Abdeckung | siehe Abdeckung, Regel 3 |

## Abdeckung

| Regel aus 0012 | erfüllt | fehlt |
|---|---|---|
| 1. Jede Klasse in mindestens einem Szenario | alle Klassen aller Dimensionen kommen vor | nichts |
| 2. Jedes Ereignis mit jedem möglichen Zeitpunkt der Kenntnis | `kind` mit allen fünf Grundklassen und dem laufenden Quartal. `neuer_pkv_beitrag` und `eingabefehler` mit im Voraus, rückwirkend, ab erstem Monat, Jahreswechsel, nach Bescheinigung, Quartal und Jahr. `gehaltsaenderung` mit vier Klassen. `neuer_pap` mit im Voraus, ab erstem Monat, Jahreswechsel. `steuerklassenwechsel` mit im Voraus, rückwirkend, ab erstem Monat. `kirche` mit im Voraus und rückwirkend | `neuer_pap` nach Bescheinigung. `gehaltsaenderung` nach Bescheinigung. `austritt` mit `nach_austritt` nur für einen Fehler, nicht für ELStAM. Die übrigen Lücken stehen unter Ausgelassen mit Begründung, gezählt hat sie noch kein Werkzeug |
| 3. Jedes Paar aus zwei Klassen | von Hand nicht vollständig aufgestellt. Gut abgedeckt sind `kenntnis` × `korrekturgrund`, `kenntnis` × `zeitraum`, `ereignis` × `kenntnis` | `steuerklasse` × `ereignis` nur für 1, 3, 4. `kirchensteuer: satz_8` × `kenntnis` nur rückwirkend. `krankenversicherung: freiwillig_gesetzlich` mit keinem Ereignis. `elstam_freibetrag` × `kenntnis` nur im Voraus. `amtliches_beispiel` × `richtung` nur Erstattung. Die genaue Liste sollte ein Werkzeug zählen (0012, nicht entschieden) |
| 4. Jeder Grenzwert auf beiden Seiten | `beteiligung_50`, `lst_vorjahr_1080`, `lst_vorjahr_5000`, `sachbezug_50`, `aeb_2027`, `faelligkeit_jahreswechsel`, `feststellung_elf_monate`, `dezemberlohn_drei_wochen`, `solzfrei` | Werte für `solzfrei` sind geschätzt und brauchen einen Rechenfall |
| 5. Jede Klasse mit `grenze` oder `aussen` hat Warn- oder Ablehnungsszenario | alle | nichts |
| 6. Jedes amtliche Beispiel ist ein Szenario | BZSt-DLS 1.1, 1.2, 2 | Werte der Beispiele nicht übernommen (PDF nicht gelesen). Beispiele aus LStR und LStH zu §§ 38a, 39b, 41c noch nicht gesichtet (0012) |
| 7. Jeder erkennbare Stolperstein hat ein Szenario | zwölf Stolpersteine, siehe Dimension `erfahrung` | die übrigen acht sind unter Ausgelassen begründet |
| Personen: jede `innen`-Person in einem Szenario, jede `aussen`-Person mit Ablehnung | `ggf-allein`, `ggf-familie` innen. Ablehnung für `ggf-minderheit`, `angestellt-ledig`, `angestellt-familie`, `alleinerziehend-teilzeit`, `minijob` (in `ggf-stellt-ersten-beschaeftigten-ein`), `werkstudent`, `angestellt-pkv`, `rentner-beschaeftigt`, `zweitjob` | nichts |

Zahlen: 22 Dimensionen, 92 Szenarien (53 innen, 19 grenze, 20 aussen). Mehr als die geschätzten 40 bis 60, weil die Kenntnis innerhalb von Quartal und Jahr und die Muss/Darf-Unterscheidung eigene Szenarien brauchen.

## Offene Punkte für die Patin

**Stand 28.12.2026:** Die Patin hat entschieden: Korrektur bei der nächsten Lohnzahlung, immer korrigieren, Nachzahlungen im Jahr den Monaten zurechnen, eine Änderung ohne Wirkung auf die Beträge anzeigen, aber keine Korrektur verlangen. Die Regeln stehen in [regeln.md](regeln.md), Abschnitt Korrekturen. Fehlende Lücken und Quellen sind angelegt. Sieben Szenarien tragen deshalb `geklaert:` statt `offen: true`, 14 sind noch offen. Die Liste unten ist der Stand vor diesen Entscheidungen.

### Fehlende Lücken und Quellen

| Vorschlag | Worum es geht |
|---|---|
| `andere-rechtsform` (angelegt am 28.12.2026) | Frage `rechtsform` kennt `andere`, Regel `modul_passt` lehnt ab, es gibt aber keine Lücke mit Folge (Verweis wohin?) |
| `korrektur-nach-austritt` (angelegt am 28.12.2026) | § 41c Abs. 3 Satz 1 (Änderung nach Beendigung nur bis zur Bescheinigung) und Abs. 4 Nr. 1 (Anzeige, wenn kein Lohn mehr bezogen wird) sind im Modul nicht abgebildet |
| `lohn-nach-jahreswechsel` (angelegt am 28.12.2026) | Lohn für Dezember, der erst nach drei Wochen im Januar zufließt, ist sonstiger Bezug des neuen Jahres. Weder Lücke noch Regel |
| `estg-8` (angelegt am 28.12.2026) | die 50-Euro-Grenze für Sachbezüge (§ 8 Abs. 2 Satz 11 EStG) steht in `rechner.md` und Fragen, aber nicht in `quellen.md` |
| `lstr-39b-2` (angelegt am 28.12.2026) | die Drei-Wochen-Grenze zum Dezemberlohn (R 39b.2 Abs. 2 LStR). 0012 nennt dafür § 38a Abs. 1 Satz 2, der die Frist nicht enthält |

### Fehlende Regeln

- **Weg der Korrektur.** § 41c Abs. 1 nennt die nächstfolgende Lohnzahlung. `rechner.md` beschreibt als Standard ohne `--anmeldung` eine berichtigte Anmeldung des korrigierten Monats. Welcher Weg der Regelfall ist und wann eine berichtigte Anmeldung zulässig oder geboten ist, steht in keiner Regel. Die Szenarien erwarten die Differenz in der Anmeldung der nächsten Lohnzahlung.
- **Anmeldezeitraum im ersten Jahr.** § 41a Abs. 2 Satz 3 und 4 (Hochrechnung bei Betriebsstätte nur einen Teil des Vorjahres oder neu) fehlt als Regel. Mit `lohnsteuer_vorjahr: 0` griffe heute `anmeldung_jaehrlich`, obwohl monatlich richtig sein kann.
- **Anzeige bei freiwilligem Verzicht auf Korrektur** (darf-Fall mit Nachforderung). Ob § 41c Abs. 4 greift, ist nach dem Wortlaut offen.
- **Rückwirkende Gehaltsänderung.** Ob eine Nachzahlung für Vormonate als Korrektur der Monate oder als Zufluss im Zahlungsmonat zu rechnen ist (R 39b.5 Abs. 4 LStR), steht nicht im Modul. Die Lücke `rueckwirkende-verguetung` regelt nur den körperschaftsteuerlichen Hinweis.
- **Zahltag im Folgemonat.** In welche Anmeldung die Lohnsteuer gehört, wenn der Lohn eines Monats im nächsten gezahlt wird (§ 38 Abs. 3, § 41a Abs. 1 Satz 1), steht nicht im Modul.
- **Tantieme bei Zahlungsunfähigkeit, Verzicht, fehlendem Ausweis im Abschluss.** Die Regel `tantieme_zufluss` beschreibt die Fälle, die Monatsdatei hat für sie aber kein Feld.

### Widersprüche und Unklarheiten im Modul

- **Rentenversicherungspflicht:** 0012 führt `ja` als `grenze`, Regel `modul_passt` lässt das Modul bei `rentenversicherungspflichtig == ja` enden. Die Szenarien folgen der Regel (`aussen`).
- **Steuerfreier Zuschuss:** 0012 führt „privat mit steuerfreiem Zuschuss“ als `innen`. Beim beherrschenden Geschäftsführer ist er nach Regel `zuschuss_steuerpflichtig` immer steuerpflichtig und als steuerfrei eingetragen ein Stolperstein. Die Klasse heißt hier `privat_zuschuss_als_steuerfrei` und erwartet eine Warnung.
- **Umzug und Kirchensteuersatz:** 0012 nennt den Umzug in ein Land mit anderem Satz als Ereignis. Nach Frage `bundesland` zählt die Betriebsstätte, nicht der Wohnort. Aufgeteilt in `umzug_person` (ändert nichts) und `betriebsstaette_anderes_land`.
- **Sperrminorität unbekannt:** regeln.md behandelt eine nicht erfüllte Bedingung als nein, 0010 spricht bei offener Weiche von einer Warnung mit Bestätigung.
- **Faktorverfahren:** die Lücke greift bei jeder Steuerklasse IV (`wann: steuerklasse == 4`), 0012 führt IV ohne Faktor als `innen`. Erwartet ist hier `innen` mit Rückfrage.
- **DLS-Beispiel 2 und § 41c Abs. 3:** eine Erstattung für das Vorjahr über eine Anmeldung des neuen Jahres ist nach Satz 3 unzulässig. Das Beispiel braucht eine Nachforderung, oder die Lücke `korrektur-nach-jahresende` muss klären, was mit einer Erstattung passiert.
- **PAP 2027 nach Jahresende:** Frist für die Lohnsteuerbescheinigung (28.02.) und die Pflicht zur Korrektur nach `bmf-2026-12-04` können kollidieren. Das Modul sagt nicht, ob die Bescheinigung warten darf.
- **Standardperson `ggf-familie`:** Band `sehr_hoch` (Soli fällt an) bei Steuerklasse III, 9.000 Euro und zwei Kinderfreibeträgen ist nach grober Schätzung zweifelhaft, weil die Freigrenze bei III doppelt gilt. Bitte mit dem Rechner prüfen.
- **Kinderfreibeträge ohne Soli und Kirche:** eine erkannte Änderung ohne Betragsänderung darf keinen veralteten Monat melden (`kind-rueckwirkend-ohne-soli-und-kirche`). Ob die Änderungsanzeige sie trotzdem als Änderung zeigen soll, ist eine Entscheidung der Patin.
- **Unterlage `elterneigenschaft`:** trägt `luecke: weitere-beschaeftigte`, nennt aber freiwillig gesetzlich versicherte Geschäftsführer als Betroffene.

### Unsichere Erwartungen

Alle Szenarien mit `offen: true` (21), vor allem: Anmeldezeitraum der neuen Gesellschaft, Zahltag im Folgemonat, Verzicht und Zahlungsunfähigkeit bei der Tantieme, die drei DLS-Beispiele ohne Werte aus dem PDF und die beiden Soli-Grenzwerte ohne Rechenfall.
