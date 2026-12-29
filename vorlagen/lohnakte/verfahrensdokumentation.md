# Verfahrensdokumentation Lohnabrechnung

Vorlage der Lohnakte (`vorlagen/lohnakte`, Entscheidung 0014). Ausfüllen, wo `<...>` steht, und bei jeder Änderung am Verfahren unten einen Eintrag ergänzen. Aufbewahren: 10 Jahre (§ 147 Abs. 1 Nr. 1, Abs. 3 AO). Grundlage: GoBD Rz. 151 bis 155.

## 1. Allgemeines

| | |
|---|---|
| Arbeitgeber | <Name der Gesellschaft>, Steuernummer <...>, Betriebsstättenfinanzamt <...> |
| Beschäftigte | <Zahl> Personen unter `personen/<personalnummer>/`, etwa die beherrschende Gesellschafterin oder der beherrschende Gesellschafter-Geschäftsführer, nicht sozialversicherungspflichtig |
| Verantwortlich | <Name>, Geschäftsführung. Rechnet, prüft und meldet selbst |
| Gültig ab | <Datum> |
| Vorher | <z. B. Abrechnung durch ein Steuerbüro bis 31.12.JJJJ> |

## 2. Anwenderdokumentation: Ablauf je Monat

1. ELStAM in Mein ELSTER prüfen (Arbeitgeberbereich). Bei einer Änderung einen neuen Stand mit `ab` und `beleg` anhängen: Angaben zur Gesellschaft in `angaben/arbeitgeber.yaml`, Angaben zur Person in `personen/<nr>/angaben/stammdaten.yaml`. Alte Stände bleiben stehen.
2. Je Person die Monatsdatei `personen/<nr>/angaben/JJJJ-MM.yaml` mit Monat und Zahltag anlegen, dazu nur, was diesen Monat betrifft (Tantieme, Datum eines neuen ELStAM-Abrufs).
3. Je Person `uv run werkzeuge/lohnbelege.py personen/<nr>/angaben/JJJJ-MM.yaml personen/<nr>/belege/JJJJ` im Repository `wissensbasis` aufrufen. Das Skript führt die Stände des Arbeitgebers und der Person mit der Monatsdatei zusammen, rechnet nach dem amtlichen Programmablaufplan, hängt die Buchung an das Lohnjournal an und legt die verwendeten Angaben als `JJJJ-MM_angaben.yaml` neben die Belege. Danach schreibt es die Ausfüllhilfe der Lohnsteuer-Anmeldung über alle Personen nach `belege/JJJJ/` (neu erzeugen mit `uv run werkzeuge/lohnanmeldung.py <akte> JJJJ-MM`).
4. Gehalt in Höhe der Auszahlung laut Verdienstabrechnung überweisen.
5. Werte der Ausfüllhilfe in Mein ELSTER übertragen, Lohnsteuer-Anmeldung bis zum 10. des Folgemonats absenden und die Steuer zahlen.
6. Übertragungsprotokoll aus ELSTER als PDF nach `belege/JJJJ/` der Lohnakte legen.
7. Akte versionieren und sichern (Abschnitt 4).

Korrekturen: Ein gebuchter Monat wird nie überschrieben. Ändert sich ein Betrag, wird mit `--korrektur` die Differenz als neue Abrechnung angehängt. Die Ausfüllhilfe zeigt dann, ob eine berichtigte Anmeldung nötig ist.

Jahresende: Lohnsteuerbescheinigung bis Ende Februar des Folgejahres in Mein ELSTER übermitteln, Werte aus `lohnkonto-JJJJ.md`. Danach `uv run werkzeuge/lohn_dls.py <akte> JJJJ` aufrufen; der Export über alle Personen landet unter `dls/JJJJ/`.

## 3. Technische Systemdokumentation

| Baustein | Was | Wo |
|---|---|---|
| Rechner | `werkzeuge/lohnsteuer.py`, aus dem Programmablaufplan des BMF erzeugt | Repository `schwarm-buerokratie/wissensbasis` |
| Buchen | `werkzeuge/lohnbelege.py`, `werkzeuge/lohnkonto.py`, `werkzeuge/lohnanmeldung.py` | ebenda |
| Export Außenprüfung | `werkzeuge/lohn_dls.py`, Digitale LohnSchnittstelle | ebenda |
| Meldung | Mein ELSTER mit Organisationszertifikat der Gesellschaft | elster.de |
| Akte | Ordner `<Pfad>` als Git-Repository | <Rechner> |

Die Programmversion (Git-Commit des Repositorys) steht in jeder Zeile von Lohnjournal und Stammdaten in der Spalte `programm`.

Lohnarten (fest, innerhalb eines Jahres unverändert):

| Nr. | Lohnart | Steuerlich |
|---|---|---|
| 1000 | Gehalt | laufender Arbeitslohn |
| 1010 | Zuschuss Krankenversicherung | laufender Arbeitslohn, steuerpflichtig |
| 1100 | Sachbezug bis 50 Euro | steuerfrei, § 8 Abs. 2 Satz 11 EStG |
| 8000 | PKV-Basisbeitrag | Rechengröße für die Vorsorgepauschale |
| 9000, 9010, 9020, 9021 | Lohnsteuer, Soli, Kirchensteuer ev und rk | Abzüge, Kennzahlen 42, 49, 61, 62 |
| 9100 | Abzug Sachbezug | Nettoabzug, wird nicht ausgezahlt |
| 9900 | Auszahlungsbetrag | |

## 4. Betriebsdokumentation: Unveränderbarkeit, Sicherung, Zugriff

- **Unveränderbarkeit:** Lohnjournal und Stammdaten werden nur angehängt. Jede Zeile trägt eine Prüfsumme über ihren Inhalt und die Vorzeile. `uv run werkzeuge/lohnbelege.py --pruefen personen/<nr>/belege/JJJJ` deckt Änderungen auf. Zusätzlich wird die Akte nach jedem Lauf in Git committet; die Historie zeigt jede Änderung an jeder Datei mit Zeitpunkt. Git allein verhindert keine Änderung, darum Siegel mit Zeitstempel und eine Kopie außerhalb des eigenen Zugriffs (siehe Sicherung).
- **Sicherung** (Entscheidung 0005): nach jedem Monatslauf wird die Akte gesiegelt (SHA-256 je Beleg, Zeitstempel nach RFC 3161) und als mit age verschlüsseltes `git bundle` gesichert, beides mit `uv run werkzeuge/akte.py sichern <akte>`. Ziele stehen in `akte.yaml` unter `sicherung.ziele`, jeder Upload mit Prüfwert und `VersionId` in `siegel.log`. Weg: <Standardweg: verschlüsselte Kopie auf Datenträger A im Haus und Datenträger B außer Haus unter <Ort>, nie gleichzeitig angeschlossen; optional jährlich M-DISC> <oder Komfortweg zusätzlich: Objektspeicher <Anbieter>, Region <Deutschland/EU>, Object Lock im Compliance-Modus bis 31.12. des zehnten Folgejahres, Upload nur ohne Überschreiben>. Speicherort im Inland oder in der EU (§ 146 Abs. 2 AO). Ein gehosteter Git-Dienst ist kein Sicherungsort, weil sich dort die Historie überschreiben lässt.
- **Schlüssel:** age-Schlüssel und Zugangsdaten liegen in <Passwortmanager oder verschlüsselter Ablage> und als Ausdruck unter <zweiter Ort>, nie in der Akte.
- **Prüfung der Sicherung:** einmal jährlich `uv run werkzeuge/akte.py wiederherstellen <akte> --schluessel <datei>`: holt das letzte Bündel, prüft es gegen das Siegel (Prüfwert, bei Objektspeichern `VersionId`), entschlüsselt, `git bundle verify` und vergleicht die gesiegelten Belege. `uv run werkzeuge/akte.py pruefen <akte>` prüft zwischendurch Siegel, Prüfsummenketten, Zeitstempel und das Alter der letzten Sicherung. Ergebnis steht in `siegel.log`, Auffälligkeiten in `verlauf.md`.
- **Arbeitsnotizen** liegen in `notizen/`, sind nicht aufbewahrungspflichtig und nicht Teil der Sicherung.
- **Zugriff:** nur die verantwortliche Person. Rechner mit Festplattenverschlüsselung und Passwort.
- **Belege von außen** (ELStAM-Ausdrucke, Mitteilungen der Krankenversicherung, Übertragungsprotokolle) liegen im Ursprungsformat, meist PDF, in `belege/unterlagen/` (Gesellschaft) oder `personen/<nr>/belege/unterlagen/` (Person).
- **Aufbewahrung:** alles zum Lohn mindestens 10 Jahre ab Ende des Kalenderjahres; vor dem Löschen prüfen, ob eine Steuerfestsetzung noch offen ist (§ 147 Abs. 3 Satz 5 AO).
- **Datenzugriff bei Prüfung:** Export nach Abschnitt 2, Jahresende, auf Datenträger oder als verschlüsselte Datei an die prüfende Person.

## 5. Internes Kontrollsystem

- Vor dem Absenden: Kennzahl 83 in ELSTER mit der Ausfüllhilfe vergleichen.
- Einmal jährlich: Summen in den `lohnkonto-JJJJ.md` der Personen gegen die übermittelten Anmeldungen und den Kontoauszug der Gesellschaft abgleichen.
- Neue Version des Programmablaufplans oder der DLS: Rechenfälle und Tests im Repository laufen lassen (`uv run werkzeuge/pruefen.py module/lohnsteuer-anmeldung`).

## Änderungen an diesem Verfahren

| Datum | Änderung |
|---|---|
| <Datum> | erstellt |
