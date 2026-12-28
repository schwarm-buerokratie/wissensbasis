# Konzept: Lohnabrechnung einer kleinen Gesellschaft selbst machen

- **Schritt:** 2 Konzept (siehe [MODULWEG.md](../MODULWEG.md))
- **Stand:** 24.12.2026, Rechtslage zum Jahreswechsel 2026/2027
- **Art:** Bündel aus wiederkehrenden Meldungen
- **Status der Inhalte:** recherchiert, nicht fachlich geprüft. Keine Steuer- oder Rechtsberatung.

## Vorgang und Zielgruppe

Eine GmbH oder UG mit wenigen Beschäftigten rechnet ihre Löhne selbst ab, statt ein Steuerbüro zu beauftragen. Dazu gehören die monatliche Lohnsteuer-Anmeldung, die Meldungen und Beiträge an die Sozialversicherung, die Unfallversicherung und die Jahresarbeiten.

Zielgruppe sind Gründerinnen und Gründer mit bis zu etwa fünf Beschäftigten, oft nur der Gesellschafter-Geschäftsführer selbst und ein Minijob. Viele zahlen dafür monatlich ein Steuerbüro, obwohl die Abrechnung jeden Monat gleich aussieht.

## Darf eine Gesellschaft das selbst?

**Ja, nach dem Wortlaut des Gesetzes.** Das Steuerberatungsgesetz beschränkt nur die Hilfe in *fremden* Steuersachen auf Steuerberater ([§ 2 Abs. 2 StBerG](https://www.gesetze-im-internet.de/stberg/__2.html), [§ 5](https://www.gesetze-im-internet.de/stberg/__5.html)). Wer für die eigene Gesellschaft abrechnet, handelt in eigener Sache. Eine ausdrückliche Aussage einer Kammer oder Behörde dazu haben wir nicht gefunden. Ein Lohnbüro behauptet, auch intern abrechnende Personen bräuchten eine kaufmännische Qualifikation; das stützt der Gesetzestext nicht. Die Qualifikation nach [§ 6 StBerG](https://www.gesetze-im-internet.de/stberg/__6.html) gilt für die Abrechnung *für andere*.

Grenze: Wer für eine zweite Gesellschaft mit abrechnet, auch eine verbundene, handelt in fremder Sache.

**Die Verantwortung bleibt immer bei der Gesellschaft und der Geschäftsführung**, mit oder ohne Steuerbüro:

| Risiko | Grundlage |
|---|---|
| Geschäftsführer haftet persönlich für nicht abgeführte Lohnsteuer bei Vorsatz oder grober Fahrlässigkeit | [§§ 34, 69 AO](https://www.gesetze-im-internet.de/ao_1977/__69.html) |
| Gesellschaft haftet für die Lohnsteuer | [§ 42d EStG](https://www.gesetze-im-internet.de/estg/__42d.html) |
| Vorenthalten von Sozialversicherungsbeiträgen ist strafbar | [§ 266a StGB](https://www.gesetze-im-internet.de/stgb/__266a.html) |
| Beauftragt man Dritte, bleibt man trotzdem meldepflichtig | [§ 95 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__95.html) |
| Säumniszuschlag 1 % je Monat, bei Steuer und Sozialversicherung | [§ 240 AO](https://www.gesetze-im-internet.de/ao_1977/__240.html), [§ 24 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__24.html) |
| Rentenversicherung prüft mindestens alle vier Jahre | [§ 28p SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28p.html) |

## Der entscheidende Unterschied: Steuer und Sozialversicherung

| Seite | Selbst machbar ohne Software? | Weg |
|---|---|---|
| Lohnsteuer (Anmeldung, Bescheinigung, ELStAM) | ja | kostenlos in Mein ELSTER mit Organisationszertifikat |
| Sozialversicherung (Meldungen, Beitragsnachweis, Umlagen) | nein, nur mit systemgeprüftem Werkzeug ([§ 95b SGB IV](https://www.gesetze-im-internet.de/sgb_4/__95b.html)) | Lohnprogramm oder SV-Meldeportal der ITSG |

Das frühere kostenlose sv.net gibt es seit Juli 2024 nicht mehr. Der Nachfolger [SV-Meldeportal](https://info.sv-meldeportal.de/nutzung/) kostet 36 € netto für drei Jahre und eine Betriebsnummer. Es ist eine Ausfüllhilfe und **rechnet nicht**: Beiträge, Umlagen und Lohnsteuer muss man selbst ermitteln. Lohnprogramme für Kleinstbetriebe kosten laut Anbieterseiten etwa 7 bis 26 € im Monat; Preise und Systemprüfung sind vor einer Wahl zu prüfen.

Ungeklärt ist, ob man mit SV-Meldeportal und Mein ELSTER allein die elektronischen Pflichten bei einer Betriebsprüfung erfüllt ([§ 28p Abs. 6a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28p.html), [§ 9 BVV](https://www.gesetze-im-internet.de/beitrvv/__9.html)).

## Der Gesellschafter-Geschäftsführer entscheidet über den Umfang

Ob der Geschäftsführer sozialversicherungspflichtig ist, hängt an seiner Beteiligung ([BSG vom 14.03.2018](https://www.bsg.bund.de/SharedDocs/Pressemitteilungen/DE/2018/2018_14.html)):

- **mehr als 50 %, genau 50 % oder echte Sperrminorität im Gesellschaftsvertrag:** selbständig, keine Sozialversicherung über die Gesellschaft. Eine Sperrminorität nur für einzelne Beschlüsse reicht nicht.
- **sonst:** in der Regel abhängig beschäftigt und versicherungspflichtig.
- **Lohnsteuer fällt in beiden Fällen an** ([§ 1 LStDV](https://www.gesetze-im-internet.de/lstdv/__1.html)).
- Bei der Anmeldung eines geschäftsführenden Gesellschafters beantragt die Krankenkasse von sich aus die Statusfeststellung bei der Rentenversicherung ([§ 7a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__7a.html)).

Daraus ergeben sich drei Fälle mit sehr unterschiedlichem Aufwand:

| Fall | Was anfällt | Werkzeug |
|---|---|---|
| A: nur beherrschender Gesellschafter-Geschäftsführer | Lohnsteuer-Anmeldung, Lohnkonto, Lohnsteuerbescheinigung | Mein ELSTER |
| B: dazu ein Minijob | zusätzlich Meldungen und Beiträge an die Minijob-Zentrale, Umlagen, Unfallversicherung | Mein ELSTER plus SV-Meldeportal oder Lohnprogramm |
| C: sozialversicherungspflichtige Beschäftigte | alles aus der Pflichtenliste unten | Lohnprogramm empfohlen |

## Pflichten im Überblick

| Pflicht | Frist | an | Grundlage |
|---|---|---|---|
| Lohnsteuer-Anmeldung und Zahlung | 10. des Folgemonats; vierteljährlich bei 1.080 bis 5.000 € Vorjahressteuer, jährlich darunter | Finanzamt | [§ 41a EStG](https://www.gesetze-im-internet.de/estg/__41a.html) |
| ELStAM abrufen | bei Beschäftigungsbeginn | Finanzverwaltung | [§ 39e EStG](https://www.gesetze-im-internet.de/estg/__39e.html) |
| Lohnkonto führen | laufend, 6 Jahre aufbewahren | intern | [§ 41 EStG](https://www.gesetze-im-internet.de/estg/__41.html), [§ 4 LStDV](https://www.gesetze-im-internet.de/lstdv/__4.html) |
| Lohnsteuerbescheinigung | bis Ende Februar | Finanzverwaltung | [§ 41b EStG](https://www.gesetze-im-internet.de/estg/__41b.html) |
| Betriebsnummer | vor der ersten SV-Meldung | Bundesagentur für Arbeit | [§ 18i SGB IV](https://www.gesetze-im-internet.de/sgb_4/__18i.html) |
| Anmeldung, Abmeldung, Jahresmeldung | binnen 6 Wochen; Jahresmeldung bis 15.02. | Krankenkasse oder Minijob-Zentrale | [§§ 6, 8, 10 DEÜV](https://www.gesetze-im-internet.de/de_v/__6.html) |
| Beitragsnachweis | 2 Arbeitstage vor Fälligkeit | Einzugsstelle | [§ 28f SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28f.html) |
| Beiträge und Umlagen U1, U2, Insolvenzgeld | drittletzter Bankarbeitstag des Monats | Einzugsstelle | [§ 23 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__23.html), [AAG](https://www.gesetze-im-internet.de/aufag/__7.html) |
| Unternehmen bei der Berufsgenossenschaft | 1 Woche nach Beginn | Berufsgenossenschaft | [§ 192 SGB VII](https://www.gesetze-im-internet.de/sgb_7/__192.html) |
| UV-Jahresmeldung und digitaler Lohnnachweis | 16.02. | Einzugsstelle, Berufsgenossenschaft | [§ 28a SGB IV](https://www.gesetze-im-internet.de/sgb_4/__28a.html), [§ 99 SGB IV](https://www.gesetze-im-internet.de/sgb_4/__99.html) |
| Entgeltabrechnung an Beschäftigte | bei Zahlung | Beschäftigte | [§ 108 GewO](https://www.gesetze-im-internet.de/gewo/__108.html) |

## Zum Jahreswechsel 2027

- Lohnsteuer: Das Einkommensteuerreformgesetz 2027 war Anfang Dezember noch im Verfahren. Bis auf Weiteres wird nach den Programmablaufplänen 2026 gerechnet und später korrigiert ([BMF-Schreiben vom 04.12.2026](https://www.bundesfinanzministerium.de/Content/DE/Downloads/Steuern/Steuerarten/Lohnsteuer/Programmablaufplan/2026-12-04-berechnung-ermittlung-LSt-ab-Januar-2027.pdf?__blob=publicationFile&v=3)).
- Minijob-Grenze 633 € (2026: 603 €), Pauschalbeitrag zur Krankenversicherung bei gewerblichen Minijobs laut Minijob-Zentrale 17,5 % statt 13 %. Beides noch nicht am Original geprüft.
- Beitragsbemessungsgrenzen: Renten- und Arbeitslosenversicherung 8.850 €, Krankenversicherung 6.375 € im Monat ([Bundesregierung](https://www.bundesregierung.de/breg-de/aktuelles/beitragsbemessungsgrenzen-2027-2454638)).

## Vorgeschlagener Zuschnitt

> Detailplanung für Fall B und C, mit geändertem Zuschnitt nach [Entscheidung 0004](../entscheidungen/0004-rechtsgebiet-und-patenschaft.md): [Sozialversicherung in der Lohnabrechnung](lohnabrechnung-sozialversicherung.md) (29.12.2026).

Statt eines großen Moduls drei Module, die aufeinander aufbauen:

1. **Lohnsteuer-Anmeldung** (Fall A): Lohnsteuer ermitteln, Anmeldung in Mein ELSTER vorbereiten, Lohnkonto, Lohnsteuerbescheinigung. Kleinster Schritt, den eine Person sofort selbst einreichen kann. Rechnen über die amtlichen Programmablaufpläne des BMF, nicht über das Sprachmodell.
2. **Minijob** (Fall B): Meldungen und Beiträge an die Minijob-Zentrale über das SV-Meldeportal, Umlagen, Unfallversicherung.
3. **Sozialversicherungspflichtige Beschäftigung** (Fall C), erst wenn 1 und 2 erprobt sind.

Gemeinsame Bausteine, die dabei entstehen: Profil „Unternehmen“ (Betriebsnummer, Finanzamt, Berufsgenossenschaft) und Profil „Beschäftigung“ (Art, Entgelt, Steuermerkmale).

## Grenzen

- Statusfragen (Gesellschafter-Geschäftsführer, Scheinselbständigkeit) beurteilt das Modul nicht abschließend. Es erklärt die Kriterien und verweist auf das Statusfeststellungsverfahren.
- Dienstwagen, Sachbezüge, steuerfreie Zuschläge, betriebliche Altersversorgung: zunächst ausgeschlossen, Verweis an Steuerbüro.
- Angemessenheit des Geschäftsführergehalts (verdeckte Gewinnausschüttung): nicht Teil der Lohnabrechnung, nur als Hinweis.
- Der Agent reicht nichts ein. Die Person überträgt selbst in Mein ELSTER und im SV-Meldeportal.

## Offene Punkte

- Ausdrückliche Bestätigung einer Steuerberaterkammer oder Behörde, dass die eigene Abrechnung ohne Qualifikation zulässig ist.
- Reicht der Weg ohne Lohnprogramm bei einer Betriebsprüfung (elektronische Entgeltunterlagen)?
- Endgültige Lohnsteuer-Programmablaufpläne 2027 und eine mögliche Anhebung der Minijob-Pauschsteuer.
- Rentenversicherungspflicht eines selbständigen Gesellschafter-Geschäftsführers als arbeitnehmerähnlicher Selbständiger ([§ 2 SGB VI](https://www.gesetze-im-internet.de/sgb_6/__2.html)).
- Wer wird Fachbegleiterin oder Fachbegleiter? Naheliegend: ein Lohnbüro oder eine Steuerberaterin, die den Weg gegenprüft.
