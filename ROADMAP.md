# Roadmap

*Stand: Entwurf, Dezember 2026. Der Aufbau hängt an einer Förderung beim Prototype Fund, über die im Frühjahr 2027 entschieden wird. Ohne Förderung geht es weiter, nur langsamer.*

## Vor der Förderung und mit ihr

Wir arbeiten schon vor einer Förderung weiter. Der Lohnsteuer-Anmeldung liegt ein eigener Bedarf zugrunde, und ob ein Format trägt, zeigt sich erst an einem echten Vorgang. Diese Arbeit ist unbezahlt. Gefördert würde ab Juni 2027 der nächste Schritt: von einem einzelnen Vorgang zu einem Kern, auf dem viele Vorgänge entstehen, gebaut und gepflegt von vielen Beitragenden.

Bis dahin ist alles Beta. Die Versionen 0.x sind nutzbar, und es kann vorher schon viel umgesetzt sein. Format, Werkzeuge und Schnittstellen dürfen sich aber noch ändern, ohne dass alte Fassungen weiter gepflegt werden, und jedes Ergebnis prüfst du selbst. Mit der Version 1.0 im November 2027 geht das Projekt in einen stabilen Betrieb über: Das Format ist festgelegt, Änderungen kommen mit Versionsnummer und Vorlauf, Wächter melden Änderungen an Gesetzen und Formularen, und jeder Vorgang hat eine Patin oder einen Paten. Wie erprobt ein einzelnes Modul ist, zeigt daneben weiter sein [Reifegrad](KONZEPT.md#reifegrade).

| Bereich | Schon da (Stand Dezember 2026) | Was die Förderung hinzufügt |
|---|---|---|
| Modulformat | erster Entwurf, 14 schriftliche Entscheidungen, erprobt an einer Meldung für Unternehmen | stabile Fassung, erprobt an Anträgen mit Nachweisen, Formularen je Bundesland und Berechnung über GETTSIM |
| Vorgänge | Lohnsteuer-Anmeldung für Geschäftsführer der eigenen GmbH oder UG, Testversion 0.2.0 | Elterngeld, Wohngeld und Künstlersozialabgabe für deutlich größere Gruppen, mit Fachpartnern geprüft |
| Werkzeuge | Prüfskript, Herkunft jeder Zahl bis zur Quelle, Szenarien als Testfälle, Skill `schwarm` | gemeinsamer Kern für alle Module, MCP-Server, Formularkatalog für 16 Bundesländer, Wächter für Gesetze und Formulare |
| Beiträge | Meldungen und echte Fälle über den Skill vorbereiten, Prüfung vor dem Absenden | Beitragsweg mit Prüf-Agent und Patenschaften, Beratungsstellen als Partner, Version 1.0 an echten Fällen geprüft |

## Warum diese drei Vorgänge zuerst

| Vorgang | Für wen | Art | Rolle |
|---|---|---|---|
| **Elterngeld** | junge Eltern, mittlere Einkommen, viele, die schon mit KI-Assistenten arbeiten | Antrag | erstes Referenzmodul, tief ausgebaut |
| **Wohngeld** | Haushalte mit wenig Einkommen | Antrag, Weiterleistung meist nach zwölf Monaten | zweites Referenzmodul |
| **Künstlersozialabgabe** | Unternehmen, die Kunstschaffende beauftragen | jährliche Meldung bis 31. März | drittes Modul, kleiner |

Die Auswahl deckt drei Gruppen der Gesellschaft und zwei Arten von Vorgängen ab. Elterngeld und Wohngeld vereinen alle Bausteine, die auch andere Vorgänge haben: Bedingungen, Berechnung, Nachweise, Formulare je Ort, Fristen. Trägt das Format hier, trägt es auch bei einfacheren Vorgängen.

Wohngeld und Künstlersozialabgabe kommen regelmäßig wieder. Wer einen Vorgang jedes Jahr durchläuft, bringt beim zweiten Mal Erkenntnisse zurück ins Projekt.

## Phasen

### Jetzt bis Mai 2027: Grundlage

- Vision, Werte und Konzept offen zur Diskussion stellen (dieses Repository)
- weitere Tests mit GETTSIM: Bisher stimmt ein Musterhaushalt beim Wohngeld auf den Euro mit dem Rechner des Bauministeriums überein, ein Musterfall beim Elterngeld bis auf wenige Cent mit der gesetzlichen Formel
- Entwurf des Modulformats, Entscheidungen dazu schriftlich festhalten
- Format und Werkzeuge an einem ersten echten Vorgang erproben, der [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/) (Entwurf, seit Dezember 2026 mit dem eigenen Agenten nutzbar)
- Gespräche mit Beratungsstellen und Fachleuten

### Juni bis November 2027: Aufbau (geplante Förderung)

| Monat | Meilenstein |
|---|---|
| Juni 2027 | Kern mit Werkzeugen für Formulare, Dokumente und Berechnung, Modulformat veröffentlicht, 20 Testfälle laufen |
| Juli 2027 | Elterngeld als erstes Modul mit Skill und Prüfungen, MCP-Server lokal nutzbar, erste Fachpartner prüfen mit |
| August 2027 | Formularkatalog für 16 Bundesländer, Wächter für Gesetze und Formulare laufen |
| September 2027 | Wohngeld, Dienst in der EU, Skill zum Erschließen neuer Felder |
| Oktober 2027 | Künstlersozialabgabe, Lernschleife und Beitragsweg offen, erste Beiträge von außen |
| November 2027 | Version 1.0, an echten Fällen geprüft, fünf Mitwirkende von außen |

### Dezember 2027 bis März 2028: Verankern (Second Stage)

Den Aufbau der Community leitet Etienne Petermann.

| Monat | Meilenstein |
|---|---|
| Dezember 2027 | Beitragsweg öffentlich, Ansprache von Communities und Beratungsstellen |
| Januar 2028 | Patenschaften eingeführt, feste Vereinbarungen mit ersten Fachpartnern |
| Februar 2028 | Verpackungsregister und Kinderzuschlag, erste Vorgänge von außen |
| März 2028 | Anbindung an verbreitete Chat-Anwendungen, Trägermodell beschlossen |

### Später, wenn das Projekt wächst

Ohne festen Termin. Anlass ist eine bewilligte Förderung oder deutlich mehr Beteiligung.

- [ ] eigene E-Mail-Adresse für das Projekt, damit auch Menschen ohne GitHub-Konto Fehler melden und Fälle beisteuern können. Dazu gehört, wer sie liest und wie lange Nachrichten aufbewahrt werden.

### Danach

- jeder neue Vorgang kommt aus der Community, bis hin zur Dokumentation in der Landwirtschaft
- Träger, der Infrastruktur und Koordination dauerhaft sichert
