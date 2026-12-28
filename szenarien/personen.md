# Standardpersonen

Ausgedachte Beschäftigte, die als Ausgangszustand für Szenarien dienen ([Entscheidung 0012](../entscheidungen/0012-szenarien.md), Nachtrag). Sie gelten für alle Module. Ein Szenario nennt `person: <id>` statt alle Stammdaten aufzuzählen und ändert von dort aus mit Ereignissen.

Die Personen decken bewusst mehr ab als heute ein Modul rechnet. Jede trägt je Modul ihre Zone. Eine Person mit `aussen` liefert dort ein Ablehnungsszenario und steht bereit, sobald ein Modul sie abdeckt, etwa eines für Arbeitgeber mit Beschäftigten.

Alle Werte sind ausgedacht und rund. Gesetzliche Grenzen stehen hier nur als Name, nicht als Betrag, weil sie sich jährlich ändern. Den Betrag liefert das Modul für das Jahr des Szenarios.

## Gehaltsbänder

| Band | Bedeutung |
|---|---|
| `minijob` | bis zur Geringfügigkeitsgrenze |
| `uebergang` | im Übergangsbereich (Midijob) |
| `mittel` | darüber, unter der Beitragsbemessungsgrenze der Krankenversicherung |
| `hoch` | über der Versicherungspflichtgrenze der Krankenversicherung, unter der Freigrenze des Solidaritätszuschlags |
| `sehr_hoch` | Solidaritätszuschlag fällt an |

## Personen

```yaml schwarm:person
id: ggf-allein
kurz: Alleingesellschafter, ledig, privat versichert
rolle: ggf
ausgedacht: true
merkmale: {steuerklasse: 1, kinderfreibetraege: 0, kirchensteuer: keine, kirchensteuersatz: 9, krankenversicherung: privat, sozialversicherung: frei, alter: 38, arbeitszeit: vollzeit, band: hoch}
beispielwerte: {bruttolohn_monat: 5000, pkv_basisbeitrag_monat: 520}
typische_ereignisse: [gehaltsaenderung, tantieme, heirat, neuer_pkv_beitrag]
zone: {lohnsteuer-anmeldung: innen}
```

```yaml schwarm:person
id: ggf-familie
kurz: Gesellschafter-Geschäftsführer mit Familie, Kirchenmitglied, Land mit 8 % Kirchensteuer
rolle: ggf
ausgedacht: true
merkmale: {steuerklasse: 3, kinderfreibetraege: 2, kirchensteuer: ev, kirchensteuersatz: 8, krankenversicherung: privat, sozialversicherung: frei, alter: 45, arbeitszeit: vollzeit, band: hoch}
hinweis: Bei Steuerklasse 3 mit zwei Kinderfreibeträgen fällt auch bei 15.000 € im Monat noch kein Solidaritätszuschlag an (mit dem Rechner geprüft). Soli entsteht hier erst mit einer Tantieme.
beispielwerte: {bruttolohn_monat: 9000, pkv_basisbeitrag_monat: 1100}
typische_ereignisse: [tantieme, kind, kirchenaustritt, umzug_anderes_land]
zone: {lohnsteuer-anmeldung: innen}
```

```yaml schwarm:person
id: ggf-minderheit
kurz: Mitgesellschafter mit 30 % ohne Sperrminorität, sozialversicherungspflichtig
rolle: ggf
ausgedacht: true
merkmale: {steuerklasse: 1, kinderfreibetraege: 0, kirchensteuer: keine, krankenversicherung: gesetzlich, sozialversicherung: pflichtig, alter: 33, arbeitszeit: vollzeit, band: mittel}
beispielwerte: {bruttolohn_monat: 4000}
typische_ereignisse: [beteiligung_steigt, gehaltsaenderung]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [sozialversicherungsstatus]}
```

```yaml schwarm:person
id: angestellt-ledig
kurz: Vollzeitkraft, ledig, kinderlos, gesetzlich pflichtversichert (der Normalfall)
rolle: angestellt
ausgedacht: true
merkmale: {steuerklasse: 1, kinderfreibetraege: 0, kirchensteuer: keine, krankenversicherung: gesetzlich, sozialversicherung: pflichtig, kinderlosenzuschlag_pv: ja, alter: 29, arbeitszeit: vollzeit, band: mittel}
beispielwerte: {bruttolohn_monat: 3500}
typische_ereignisse: [heirat, gehaltsaenderung, kirchenaustritt, krankheit_ueber_sechs_wochen, austritt]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

```yaml schwarm:person
id: angestellt-familie
kurz: Vollzeitkraft, verheiratet, beide berufstätig, zwei Kinder, katholisch
rolle: angestellt
ausgedacht: true
merkmale: {steuerklasse: 4, kinderfreibetraege: 1, kirchensteuer: rk, kirchensteuersatz: 9, krankenversicherung: gesetzlich, sozialversicherung: pflichtig, kinder_unter_25: 2, alter: 41, arbeitszeit: vollzeit, band: mittel}
beispielwerte: {bruttolohn_monat: 4200}
typische_ereignisse: [steuerklassenwechsel, elternzeit, teilzeit, kind_wird_25]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

```yaml schwarm:person
id: alleinerziehend-teilzeit
kurz: Alleinerziehend mit einem Kind, Teilzeit im Übergangsbereich
rolle: angestellt
ausgedacht: true
merkmale: {steuerklasse: 2, kinderfreibetraege: 0.5, kirchensteuer: keine, krankenversicherung: gesetzlich, sozialversicherung: pflichtig, kinder_unter_25: 1, alter: 34, arbeitszeit: teilzeit, band: uebergang}
beispielwerte: {bruttolohn_monat: 1600}
typische_ereignisse: [stundenerhoehung_ueber_uebergangsbereich, kind_zieht_aus, krankheit_kind]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

```yaml schwarm:person
id: minijob
kurz: Geringfügig beschäftigt, Pauschalsteuer, Hauptberuf woanders
rolle: minijob
ausgedacht: true
merkmale: {pauschalsteuer: ja, krankenversicherung: gesetzlich, rentenversicherung_befreit: ja, alter: 52, arbeitszeit: stundenweise, band: minijob}
beispielwerte: {bruttolohn_monat: 400}
typische_ereignisse: [grenze_ueberschritten, zweiter_minijob, befreiung_widerrufen]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

```yaml schwarm:person
id: werkstudent
kurz: Werkstudent, 20 Stunden, studentisch versichert
rolle: werkstudent
ausgedacht: true
merkmale: {steuerklasse: 1, kinderfreibetraege: 0, kirchensteuer: keine, krankenversicherung: studentisch, sozialversicherung: nur_rentenversicherung, alter: 23, arbeitszeit: teilzeit, band: uebergang}
beispielwerte: {bruttolohn_monat: 1300}
typische_ereignisse: [semesterferien_vollzeit, exmatrikulation, uebernahme_vollzeit]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

```yaml schwarm:person
id: angestellt-pkv
kurz: Angestellte Fachkraft über der Versicherungspflichtgrenze, privat versichert mit Arbeitgeberzuschuss
rolle: angestellt
ausgedacht: true
merkmale: {steuerklasse: 1, kinderfreibetraege: 0, kirchensteuer: ev, kirchensteuersatz: 9, krankenversicherung: privat, steuerfreier_kv_zuschuss: ja, sozialversicherung: pflichtig_ohne_kv, alter: 36, arbeitszeit: vollzeit, band: hoch}
beispielwerte: {bruttolohn_monat: 7000, pkv_basisbeitrag_monat: 600}
typische_ereignisse: [gehalt_sinkt_unter_grenze, neuer_pkv_beitrag, heirat]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

```yaml schwarm:person
id: rentner-beschaeftigt
kurz: Altersrentner, der weiterarbeitet, mit Altersentlastungsbetrag
rolle: rentner
ausgedacht: true
merkmale: {steuerklasse: 1, kinderfreibetraege: 0, kirchensteuer: keine, krankenversicherung: gesetzlich, sozialversicherung: rentner, altersentlastungsbetrag: ja, alter: 68, arbeitszeit: teilzeit, band: mittel}
beispielwerte: {bruttolohn_monat: 2200}
typische_ereignisse: [verzicht_rv_freiheit, austritt]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

```yaml schwarm:person
id: zweitjob
kurz: Nebenjob über der Geringfügigkeitsgrenze neben einer Hauptbeschäftigung, Steuerklasse 6
rolle: angestellt
ausgedacht: true
merkmale: {steuerklasse: 6, kinderfreibetraege: 0, kirchensteuer: keine, krankenversicherung: gesetzlich, sozialversicherung: pflichtig, alter: 31, arbeitszeit: stundenweise, band: uebergang}
beispielwerte: {bruttolohn_monat: 900}
typische_ereignisse: [hauptjob_endet, wird_hauptarbeitgeber]
zone: {lohnsteuer-anmeldung: aussen}
luecken: {lohnsteuer-anmeldung: [weitere-beschaeftigte]}
```

## Ereignisse im Arbeitsleben

Vorrat für Szenarien, über alle Personen. Welche davon ein Modul abdeckt, steht in seinen Dimensionen.

| Bereich | Ereignisse |
|---|---|
| Familie | Heirat, Trennung, Geburt, Kind wird 25 oder zieht aus, Tod des Ehepartners |
| Steuermerkmale | Steuerklassenwechsel, Kirchenein- oder -austritt, Umzug in ein anderes Land, Freibetrag in den ELStAM |
| Arbeit | Gehaltsänderung, Wechsel Voll- und Teilzeit, Elternzeit, Krankheit über sechs Wochen, Kurzarbeit |
| Versicherung | Wechsel zwischen gesetzlicher und privater Krankenversicherung, neuer PKV-Beitrag, Befreiung von der Rentenversicherung |
| Beginn und Ende | Eintritt im Lauf des Jahres, Austritt, Wechsel der Rolle (Minijob wird Teilzeit, Werkstudent wird Vollzeit), Renteneintritt |
| Gesellschaft | Beteiligung ändert sich, erster weiterer Beschäftigter, Tantieme |
