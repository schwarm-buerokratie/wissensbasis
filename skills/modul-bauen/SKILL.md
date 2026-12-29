---
name: modul-bauen
description: Ein neues Modul der Schwarm-Bürokratie erschließen, mit der Modulpatin oder dem Modulpaten zusammen. Führt vom Modulwunsch über Konzept und Quellenrecherche zum Modul nach Vorlage, mit Regeln, Testfällen, gegebenenfalls einem Rechner nach amtlicher Vorschrift und Stolpersteinen aus dem eigenen Vorgang. Trennt dabei die Fallakte mit echten Angaben vom öffentlichen Modul. Nutzen, wenn jemand ein Modul anlegen, ein Konzept schreiben, Quellen für einen Vorgang sammeln oder ein Modul auf den nächsten Reifegrad bringen will.
---

# Ein Modul bauen

*Erster Entwurf vom Dezember 2026, abgeleitet aus dem Modul [`lohnsteuer-anmeldung`](../../module/lohnsteuer-anmeldung/). Wird nach dessen erster echter Anmeldung (Februar 2027) überarbeitet.*

Du arbeitest der Modulpatin zu. Sie ist ein Mensch, baut das Modul entlang ihres eigenen Vorgangs und entscheidet, was hineinkommt. Du recherchierst, schreibst Entwürfe, legst Dateien an und lässt die Prüfungen laufen. Du nimmst keine Konzepte an, gibst keine Pull Requests frei und reichst nichts bei einer Behörde ein.

Den Weg mit Rollen und Fristen beschreibt [MODULWEG.md](../../MODULWEG.md), das Format [Entscheidung 0001](../../entscheidungen/0001-modulformat-erster-entwurf.md). Lies beide, bevor du anfängst.

## 0. Fallakte klären

Die Patin baut das Modul an ihrem eigenen Vorgang. Ihre echten Angaben, Bescheide und Belege gehören in ihre Fallakte, nie ins Repository ([Entscheidung 0003](../../entscheidungen/0003-modul-und-fallakte.md)):

```bash
uv run werkzeuge/akte.py ort      # wo liegen die Akten?
uv run werkzeuge/akte.py liste    # gibt es schon eine?
```

Die Akte zum Vorgang legst du an, sobald das Modul eine `akte-vorlage/` hat oder auf eine gemeinsame Vorlage zeigt (Schritt 4): `uv run werkzeuge/akte.py neu <modul-id> <kurzname>`. Lohnmodule teilen sich die Lohnakte je Arbeitgeber: `uv run werkzeuge/akte.py neu lohn <kurzname>` ([Entscheidung 0014](../../entscheidungen/0014-lohnakte-je-arbeitgeber.md)). Bis dahin sammelst du Notizen zum echten Fall in einem Ordner am Aktenort, nicht im Repository.

## 1. Wunsch und Konzept

1. **Wunsch suchen.** Gibt es in den Discussions unter „Modulwünsche“ schon einen Thread zum Vorgang? Wenn nicht, schreib mit der Patin einen Entwurf. Gepostet wird er von ihr selbst.
2. **Konzept schreiben.** Kopiere [`konzept-vorlage.md`](konzept-vorlage.md) nach `konzepte/<thema>.md` und fülle es mit der Patin aus: Vorgang und Zielgruppe, rechtlicher Rahmen, Zuschnitt (welche Fälle, welche nicht), Grenzen, Quellen, offene Punkte, Zeitplan. Muster: [`konzepte/lohnabrechnung-kleine-gesellschaft.md`](../../konzepte/lohnabrechnung-kleine-gesellschaft.md).
3. **Zuschnitt eng halten.** Ein Modul deckt lieber einen häufigen Fall vollständig ab als viele halb. Der Lohnsteuer-Zuschnitt heißt „nur der beherrschende Gesellschafter-Geschäftsführer bekommt Lohn“, alles andere steht unter `grenzen`.
4. **Zeitplan.** Meilensteine folgen den sechs Schritten aus [KONZEPT.md](../../KONZEPT.md#was-ein-modul-dem-agenten-gibt) (Passt der Fall, Angaben sammeln, Belege, Prüfen, Vorausfüllen, Übergeben) und dem eigenen Vorgang: „Erste Anmeldung bis 10.02., bis dahin muss der Rechner stehen.“ Wartezeiten auf Bescheide gehören mit Datum hinein.

Das Konzept geht als Pull Request ein und wird im Thread des Wunsches besprochen. Das Kernteam nimmt es an. Erst dann beginnt der Bau.

## 2. Quellen recherchieren

Was ein Sprachmodell über Recht sagt, ist eine Vermutung, bis es mit Fundstelle und Fassung belegt ist. Rangfolge:

| Rang | Quelle | Beispiel | Verwendung |
|---|---|---|---|
| 1 | Gesetz und Verordnung mit Fassung | gesetze-im-internet.de, NeuRIS | Beleg |
| 2 | Amtliche Formulare, Merkblätter, maschinenlesbare Vorgaben der Behörde | Programmablaufplan des BMF als XML | Beleg, bei Rechnungen die Grundlage des Codes |
| 3 | Verwaltungsanweisungen | BMF-Schreiben, Richtlinien, Fachliche Weisungen | Beleg |
| 4 | Rechtsprechung der obersten Gerichte | BFH, BSG, BVerwG | Beleg |
| 5 | Fachportale und Kommentare | Haufe, DATEV, Fachverlage | nur Zweitquelle, zum Finden und Gegenlesen |
| 6 | Anbieterseiten, Foren, Blogs | | nur Hinweis, nie Beleg |

- Jede Quelle kommt als `schwarm:quelle`-Block nach `quellen.md`, mit `art` aus der Rangfolge und einer festen Fassung. Jede Regel und jede Frist nennt ihre Quellen.
- Den Wortlaut legst du ab: `uv run werkzeuge/quelle_sichern.py module/<modul-id> --alle`. Gesetze kommen aus der XML-Fassung von gesetze-im-internet.de mit dem letzten eingearbeiteten Änderungsgesetz, BMF-Schreiben und Urteile als Text, Behördenseiten nur als Hash, Fachliteratur gar nicht ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md), Zitierform). Zitate in Regeln und Begründungen prüft `pruefen.py` gegen diesen Wortlaut.
- Öffne jede URL selbst, bevor du sie einträgst. Suchergebnisse liefern oft veraltete Pfade (beim Programmablaufplan führte die gefundene Adresse ins Leere, die gültige stand erst auf der Seite des BMF).
- Steht eine Änderung bevor (neues Jahr, Gesetz im Verfahren), trag die Seite unter `beobachten` in `modul.yaml` ein und schreib in die Stolpersteine, was bis dahin gilt.
- Recherche darf parallel laufen, etwa mit Hilfsagenten. Das Urteil, welche Quelle trägt, fällst du selbst und legst es der Patin vor.

## 3. Werkzeuge wählen

Nach dem Grundsatz „Ohne Bezahlsoftware“ im [Manifest](../../MANIFEST.md) setzt ein Modul zuerst auf kostenlose amtliche Wege (Mein ELSTER, Online-Dienste der Behörde) und offene Werkzeuge. Prüf das schon im Konzept. Braucht der Vorgang doch ein kostenpflichtiges Programm, steht die Begründung im Konzept und in `grenzen`. Steht nichts dagegen, trägt `modul.yaml` die Zeile `werkzeuge: kostenlos`.

## 4. Modul nach Vorlage anlegen

```bash
cp -R skills/modul-bauen/vorlage module/<modul-id>
```

Dann in allen Dateien `neues-modul` durch die id ersetzen und die Platzhalter füllen. Die id ist kurz, kleingeschrieben, mit Bindestrichen, und beschreibt den Vorgang (`lohnsteuer-anmeldung`, nicht `lohn`).

| Datei | Was du hineinschreibst |
|---|---|
| `modul.yaml` | Steckbrief, `reifegrad: 1`, `patin`, `konzept`, `diskussion`, `grenzen`, `beobachten` |
| `README.md` | für Menschen, einfache Sprache: worum es geht, für wen, was das Modul tut, Statuszeile mit Reifegrad |
| `fragen.md` | erst die Ausschlussfragen („Passt der Fall?“), dann die Angaben. Je Frage ein Feld, mit `erklaerung` in einfacher Sprache und dem Ort, wo die Person den Wert findet, und `ebene` (`stamm` oder `monat`, [Entscheidung 0010](../../entscheidungen/0010-angaben-mit-gueltigkeit.md)) |
| `regeln.md` | Regeln mit `wenn`, `status`, `belege` oder `begruendung`, `wenn_ja`, `wenn_nein`. `belegt` nur, wenn der Satz so in der Quelle steht, mit Fundstelle und Zitat. Die erste Regel heißt `modul_passt` und fasst die Ausschlussfragen zusammen. Regeln, die über den Zweig entscheiden, tragen `rolle: weiche`, brauchen `wenn_nein`, dürfen nicht `vermutet` sein und brauchen Testfälle mit ja und mit nein ([Entscheidung 0008](../../entscheidungen/0008-relevante-regeln-finden.md)). Eine Priorität vergibst du nicht |
| `begruendungen.md` | je ausgelegter oder vermuteter Regel eine Begründung in Schritten, jeder mit Beleg, Verweis oder als Schluss, Ungeprüftes unter `offen` |
| `fristen-nachweise.md` | Fristen mit Folge bei Versäumnis, Nachweise mit Aufbewahrungsfrist |
| `unterlagen.md` | je Unterlage, die der Agent von der Person oder aus einer Quelle braucht, ein Block `schwarm:unterlage`: für wen (`gilt_fuer`), welche Angaben daraus kommen (`wofuer`), wie sie kommt (`zufuehrung`: `person`, `abruf_persoenlich`, `abruf_offen`), wie oft (`takt`), dazu die Erfahrung aus dem eigenen Vorgang unter `erfahrung` mit `herkunft: erfahrung` ([Entscheidung 0011](../../entscheidungen/0011-unterlagen.md)) |
| `quellen.md` | siehe Schritt 2 |
| `stolpersteine.md` | siehe Schritt 7 |
| `abdeckung.md` | anfangs leer bis auf die Einleitung. Dazu in `modul.yaml` die Liste `abdeckung_merkmale`: welche Merkmale eines echten Falls ohne Beträge zurückfließen dürfen und mit welchen groben Werten ([Entscheidung 0007](../../entscheidungen/0007-abdeckung-aus-echten-faellen.md)). Der eigene Praxisabgleich ist meist der erste Eintrag |
| `luecken.md` | je Eintrag aus `grenzen` und je ungeprüftem Weg ein Block `schwarm:luecke` mit `art` (bekannt oder vermutet), `wann` als Bedingung über die Felder aus `fragen.md` (oder `immer`), `was` und `folge` ([Entscheidung 0006](../../entscheidungen/0006-herkunft-und-nachpruefbarkeit.md)). Testfälle nennen unter `luecken`, welche zutreffen |
| `rechner.md` | nur wenn das Modul Beträge braucht, siehe Schritt 5 |
| `SKILL.md` | Ablauf für den Agenten der Nutzenden, Schritt 0 ist immer die Fallakte. Wer den Vorgang bisher anders erledigt hat, bekommt vor dem ersten echten Lauf die Vorjahresprobe angeboten |
| `testfaelle/` | siehe Schritt 6 |
| `akte-vorlage/` | Aufbau der Fallakte: `akte.yaml` mit Status, nächster Frist, Abschnitt `betrieb:` für verknüpfte Betriebsunterlagen ([Entscheidung 0009](../../entscheidungen/0009-akte-und-betrieb.md)) und Abschnitt `sicherung:`, `verlauf.md`, Unterordner für Angaben, Belege (aufbewahrungspflichtig) und Notizen (löschbar). Erzeugt der Vorgang aufbewahrungspflichtige Unterlagen, gehört eine Verfahrensdokumentation mit Abschnitt Sicherung dazu ([Entscheidung 0005](../../entscheidungen/0005-akte-sichern.md)). Teilen sich mehrere Module eine Akte, liegt die Vorlage unter `vorlagen/<name>/` und `modul.yaml` nennt sie mit `akte: <name>` statt eines eigenen `akte-vorlage/` (heute nur `lohnakte`, [Entscheidung 0014](../../entscheidungen/0014-lohnakte-je-arbeitgeber.md)) |

Felder heißen auf Deutsch in `snake_case` und sagen, was sie enthalten (`beteiligung_prozent`, `lohnsteuer_vorjahr`). Ein `ja`/`nein` ist eine Frage vom Typ `auswahl` mit `optionen: [ja, nein]`.

## 5. Rechnen

Regeln ergeben nur ja oder nein. Sobald ein Vorgang Beträge braucht (Steuer, Leistungshöhe, Beitrag), gehört die Rechnung in einen Rechner im Kern ([Entscheidung 0002](../../entscheidungen/0002-rechner-im-kern.md)):

1. **Amtliche Rechenvorschrift suchen,** am besten maschinenlesbar. Für die Lohnsteuer veröffentlicht das BMF den Programmablaufplan als XML. Daraus wurde der Code mit einem offenen Generator erzeugt (`werkzeuge/pap/`), statt ihn von Hand oder vom Sprachmodell nachzuschreiben. Gibt es eine gepflegte offene Umsetzung (GETTSIM für Sozialleistungen), wird sie angebunden.
2. **Rechner in `werkzeuge/`,** eingetragen unter `rechner` in `modul.yaml`. Er liest eine YAML-Datei aus der Akte und gibt die Werte so aus, wie sie ins Formular gehören.
3. **Rechenfälle in `rechenfaelle/`,** ausgedacht, mit erwarteten Beträgen auf den Cent. Gegenprüfen an einer amtlichen Stelle, wenn es eine gibt (Lohnsteuer: Schnittstelle des BMF-Steuerrechners). Dorthin gehen nur ausgedachte Werte.
4. **Praxisabgleich.** Rechne einen echten Fall nach, am besten frühere Bescheide oder Abrechnungen der Patin, etwa die eines Steuerbüros. Das passiert in der Akte. Ins Modul kommt nur das Ergebnis ohne Zahlen: „Zwölf Monate einer Kanzlei-Abrechnung auf den Cent nachgerechnet.“ Jede Abweichung wird erklärt oder als offen gemeldet, nie weggerechnet. Das ist die erste **Vorjahresprobe** des Moduls: Akte und Angaben aus den heutigen Unterlagen anlegen, ohne auf die alten Ergebnisse zu schauen, dann vergleichen. Ablauf, Ursachen einer Abweichung und was als Abdeckung ins Modul zurückfließt: [Validierung mit Altfällen](../../konzepte/validierung-mit-altfaellen.md). Vorbild ist `werkzeuge/vorjahresprobe.py`: alte Unterlagen erst über strukturierte Quellen oder eine Layout-Vorlage lesen, ein Sprachmodell nur für Dokumente ohne Vorlage.
5. **Programmumfang und Freigabe.** Kopiere [`vorlage/rechner.md`](vorlage/rechner.md) ins Modul. Der Abschnitt „Programmumfang und Grenzen“ sagt an hervorgehobener Stelle, was der Rechner nicht verarbeitet (§ 87c Abs. 2 AO). Unbekannte Felder der Eingabe lösen eine Warnung aus. Vor jeder Freigabe läuft `pruefen.py --protokoll`, das Protokoll wird committet (§ 87c Abs. 3 AO).
6. **Herkunft auf den Belegen.** Erzeugt ein Werkzeug Belege, hängt es den Vermerk aus `werkzeuge/herkunft.py` an. Vorbild ist `werkzeuge/lohnbelege.py`.

Der Agent der Nutzenden rechnet nie selbst und schätzt keine Beträge. Das steht so in der `SKILL.md` des Moduls.

## 6. Testfälle

- Jede Datei in `testfaelle/` trägt `ausgedacht: true`. Ohne diese Zeile schlägt die Prüfung an.
- Für jede Regel mindestens ein Fall mit ja und einer mit nein. Dazu die Grenzfälle: genau 50 %, genau am Schwellenwert, eine Frage nicht beantwortet.
- Die Fälle beschreiben typische Menschen, keine echten. Leite sie nicht aus dem Fall der Patin ab, indem du nur den Namen änderst.
- Mach eine Gegenprobe: Ändere ein erwartetes Ergebnis absichtlich, die Prüfung muss fehlschlagen. Dann zurückändern.

```bash
uv run werkzeuge/pruefen.py module/<modul-id>
```

Das Skript prüft Format, Verweise, alle Regeln gegen alle Testfälle, die Rechenfälle und ob etwas nach Personendaten aussieht.

## 7. Stolpersteine aus dem eigenen Vorgang

Die wertvollsten Inhalte entstehen, wenn die Patin ihren Vorgang mit dem Modul durchläuft. Halte unterwegs in `verlauf.md` der Akte fest, wo es hakt. Danach verallgemeinerst du:

1. Was ist passiert? (in der Akte, mit allen Details)
2. Wem passiert das auch? (die Gruppe, ohne die Person)
3. Woran erkennt man es, und was ist richtig? (die Regel, ohne Zahlen des Falls)
4. Wo steht es? (Quelle)

Beispiel: In der Akte steht, dass die Mitteilung der Krankenversicherung zwei Beträge nennt und der falsche genommen wurde. Im Modul steht der Stolperstein „Falscher Wert aus dem Versicherungsschein“: Es gibt einen zuschussfähigen und einen steuerlich absetzbaren Beitrag, für den Geschäftsführer zählt nur der zweite. Kein Betrag, kein Name, keine Versicherung.

Aus einem Stolperstein wird oft eine Frage mit besserer `erklaerung` oder ein Testfall. Ändere dann auch diese.

## 8. Akte und Modul getrennt halten

| Gehört in die Akte | Gehört ins Modul |
|---|---|
| Namen, Anschriften, Steuer-ID, Steuernummer, IBAN, Versicherungsnummer | Felder, die danach fragen |
| echte Beträge, Bescheide, Abrechnungen, Schriftverkehr | Regeln, Rechner, ausgedachte Fälle |
| Verlauf des eigenen Vorgangs | Stolpersteine, verallgemeinert |
| Entwürfe für Nachrichten an Behörden oder Kanzleien | Vorlagen ohne Angaben einer Person |

Auch Discussions, Issues und Commit-Nachrichten sind öffentlich. Ein Update im Thread sagt „Rechner stimmt mit zwölf Monaten einer Kanzlei-Abrechnung überein“, nicht welche Beträge. Im Zweifel in die Akte.

## 9. Abschließen und veröffentlichen

1. `pruefen.py` meldet OK. Die Hinweise zur Herkunft (`--hinweise`) sind abgearbeitet oder im PR begründet.
2. Ein Mensch, der die Regeln nicht geschrieben hat, liest sie gegen den abgelegten Wortlaut, am besten in der Lesefassung: `uv run werkzeuge/lesefassung.py module/<modul-id>` erzeugt `lesefassung.html` mit jeder Regel, ihrer Begründung und den Zitaten samt markierter Stelle im Wortlaut. Er trägt sich danach unter `geprueft` ein: `{von: <github-name>, am: <datum>, gegen: <quelle-id>, schnappschuss: <erste zwölf Zeichen des sha256>}`. Ändert sich der Wortlaut, meldet `pruefen.py` den Vermerk als veraltet.
3. Statuszeile im `README.md` des Moduls und Zeile in `module/README.md` mit Reifegrad und Stand.
4. Eintrag in `CHANGELOG.md` unter „Unveröffentlicht“.
5. Pull Request mit einem Modul je PR. Änderungen am Kern (`werkzeuge/`, Format) gehen getrennt. Schreib hinein, wofür KI-Werkzeuge genutzt wurden ([CONTRIBUTING.md](../../CONTRIBUTING.md)).
6. Update im Thread des Moduls bei jedem Meilenstein, spätestens alle 30 Tage. Die Patin postet es selbst oder gibt deinen Entwurf frei.

**Reifegrad 2** ist erreicht, wenn Regeln mit Testfällen und eine Formularausgabe stehen, eine Patin eingetragen ist und mindestens ein echter Vorgang damit vorbereitet wurde. **Reifegrad 3,** wenn ein Vorgang bis zum Bescheid oder zur Bestätigung durchlaufen ist und die Erfahrungen eingearbeitet sind ([KONZEPT.md](../../KONZEPT.md#reifegrade)).
