# Konzept: Fallakten DSGVO- und GoBD-konform speichern

- **Stand:** 25.12.2026, Rechtslage zum Jahreswechsel 2026/2027, Preise abgerufen am 25.12.2026
- **Anlass:** Die Fallakte zur Lohnabrechnung der eigenen UG liegt als lokales Git-Repository ohne Sicherung. In ihrer Verfahrensdokumentation ist Abschnitt 4 „Sicherung“ offen. Die Frage stellt sich bei jeder Akte, die länger als ein paar Monate leben muss.
- **Bezug:** [Entscheidung 0003](../entscheidungen/0003-modul-und-fallakte.md) (Fallakte außerhalb des Repositorys), Konzept „Welche Daten sieht der Agent?“ (PR #7, Grundsatz „sensibilisieren, nicht erzwingen“), Aufbewahrung im Modul `lohnsteuer-anmeldung` (PR #6), [Manifest](../MANIFEST.md) („Ohne Bezahlsoftware“)
- **Status der Inhalte:** recherchiert, nicht fachlich geprüft. Keine Rechtsberatung. Grundlage für eine Besprechung und eine spätere Entscheidung.

## Kurz gesagt

- **Privatpersonen** brauchen keine GoBD und fallen meist unter die Haushaltsausnahme der DSGVO. Für sie zählt, dass nichts verloren geht und niemand Fremdes mitliest: zwei verschlüsselte Kopien, eine davon außer Haus.
- **Kleinunternehmen** müssen zusätzlich zeigen, dass nichts unbemerkt geändert wurde, und die Unterlagen in Deutschland oder der EU halten. Eine Ablage im Dateisystem reicht dafür allein nicht (GoBD Rz. 110), eine Kombination aus Versionierung, Prüfsummen, gesicherten Kopien und Verfahrensdokumentation schon eher.
- **Empfehlung:** Die Akte bleibt ein lokales Git-Repository mit Prüfsummen. Daraus entsteht nach jedem Monatslauf ein verschlüsseltes Bündel, das an zwei Orte geht: auf einen eigenen Datenträger und in einen EU-Objektspeicher mit Object Lock, der das Bündel bis zum Ende der Aufbewahrungsfrist gegen Löschen sperrt. Kosten für eine kleine Akte: wenige Euro in zehn Jahren. Alle Werkzeuge sind offen und kostenlos, bezahlt wird nur der Speicherplatz.
- **Zwei Wege, immer beide:** Jedes Modul bietet einen offenen, kostenlosen Standardweg (eigene Datenträger) und einen bezahlten Komfortweg (EU-Objektspeicher). Wer den Komfortweg wählt, gibt einen Teil der Sorgfalt an einen Dienst ab, zahlt dafür aber. Später kann ein gemeinnütziger Speicherdienst aus dem Schwarm den Komfortweg günstig anbieten (Abschnitt 3, Ende).
- **Anlauftest statt Dauer-Testbetrieb:** Wer einen Speicher neu einrichtet, prüft ihn einmal mit ausgedachten Daten und kurzer Sperre (Governance-Modus oder Compliance mit wenigen Minuten). Danach gilt für echte Unterlagen der Compliance-Modus. Ein etabliertes Modul braucht keine eigene Testphase ([Entscheidung 0005](../entscheidungen/0005-akte-sichern.md)).

## 1. DSGVO und GoBD: zwei Regelwerke, zwei Ziele

| | DSGVO | GoBD (mit §§ 146, 147 AO) |
|---|---|---|
| Schützt | die Menschen, deren Daten in der Akte stehen | das Steueraufkommen, also die Prüfbarkeit durch das Finanzamt |
| Gilt für | jeden, der personenbezogene Daten verarbeitet, außer für rein persönliche oder familiäre Zwecke ([Art. 2 Abs. 2 lit. c](https://eur-lex.europa.eu/eli/reg/2016/679/oj), Erwägungsgrund 18) | jeden, der nach Steuerrecht Bücher führen oder Aufzeichnungen machen muss, auch Einnahmen-Überschuss-Rechner (GoBD Rz. 115) |
| Will von der Speicherung | so wenig wie nötig, so kurz wie nötig, vertraulich, verfügbar, wiederherstellbar ([Art. 5 Abs. 1 lit. c, e, f](https://eur-lex.europa.eu/eli/reg/2016/679/oj), [Art. 32 Abs. 1](https://eur-lex.europa.eu/eli/reg/2016/679/oj)) | vollständig, lange, unverändert oder mit sichtbarer Änderung, im Ursprungsformat, maschinell auswertbar, in Deutschland oder der EU ([§ 146 Abs. 2, 2a, 4](https://www.gesetze-im-internet.de/ao_1977/__146.html), [§ 147 Abs. 2, 3, 6 AO](https://www.gesetze-im-internet.de/ao_1977/__147.html), GoBD Rz. 58 bis 60, 103 bis 111, 119 bis 135) |
| Dienstleister | Vertrag zur Auftragsverarbeitung ([Art. 28](https://eur-lex.europa.eu/eli/reg/2016/679/oj)), Drittland nur mit Garantien ([Art. 44 ff.](https://eur-lex.europa.eu/eli/reg/2016/679/oj)) | Verantwortung bleibt allein beim Steuerpflichtigen, auch in der Cloud (GoBD Rz. 20, 21); Drittstaat nur mit Bewilligung ([§ 146 Abs. 2b AO](https://www.gesetze-im-internet.de/ao_1977/__146.html)) |
| Folge bei Verstoß | Bußgeld, Schadenersatz, Ärger mit Betroffenen | Verwerfen der Buchführung, Schätzung ([§§ 158, 162 AO](https://www.gesetze-im-internet.de/ao_1977/__162.html)) |

**Wo sie in dieselbe Richtung ziehen.** Beide wollen, dass Daten nicht verloren gehen, nicht verfälscht werden und nur Berechtigte sie sehen. Verschlüsselung, Zugriffsschutz, getestete Sicherungen und eine Beschreibung des Verfahrens erfüllen beide zugleich (Art. 32 DSGVO, GoBD Rz. 100, 103, 151 bis 155).

**Wo sie gegeneinander ziehen und wie man das auflöst:**

| Spannung | Auflösung |
|---|---|
| Aufbewahren gegen Löschen | Die DSGVO tritt zurück, solange ein Gesetz das Aufbewahren verlangt ([Art. 17 Abs. 3 lit. b](https://eur-lex.europa.eu/eli/reg/2016/679/oj), Rechtsgrundlage Art. 6 Abs. 1 lit. c). Nach Ablauf der Frist muss dann aber wirklich gelöscht werden, auch in Sicherungen. Die Frist verlängert sich, solange eine Steuerfestsetzung offen ist ([§ 147 Abs. 3 Satz 5 AO](https://www.gesetze-im-internet.de/ao_1977/__147.html)). § 35 BDSG hilft bei digitalen Akten nicht, er gilt nur für nicht automatisierte Verarbeitung und für vertragliche Fristen. |
| Unveränderbarkeit gegen Berichtigung | § 146 Abs. 4 AO verbietet nur Änderungen, nach denen der ursprüngliche Inhalt nicht mehr feststellbar ist. Art. 16 DSGVO erlaubt die Berichtigung „auch mittels einer ergänzenden Erklärung“. Beides passt zusammen, wenn eine Korrektur als neuer Eintrag angehängt wird, so wie es das Lohnjournal schon tut. |
| Alles aufheben gegen Datenminimierung | Aufbewahrungspflichtig sind nur die Unterlagen nach § 147 Abs. 1 AO. Notizen, Agenten-Protokolle und Entwürfe gehören nicht in das gesperrte Archiv. Was nicht aufbewahrt werden muss, ist vom Prüfzugriff auszunehmen (GoBD Rz. 172). Die Akte sollte deshalb trennen zwischen `belege/` (aufbewahrungspflichtig) und Arbeitsdateien. |
| Unveränderbare Kopie gegen Löschpflicht | Ein Speicher, der niemand löschen kann, darf nur bis zum Fristende sperren. Object Lock mit einem Ablaufdatum je Jahrgang passt dazu genau; eine Sperre „für immer“ nicht. Für Medien, die sich nicht löschen lassen (gebrannte Disc), bleibt nur Vernichten oder das Löschen des Schlüssels. |

### Privatpersonen

- **DSGVO:** In eigenen Angelegenheiten gilt die Haushaltsausnahme. Pflichten entstehen nicht, Vorsicht bleibt sinnvoll, weil die Daten im Fall eines Verlusts trotzdem schaden.
- **GoBD:** gilt nicht. Aufbewahrungspflichten gibt es nur in Sonderfällen: Rechnungen über Handwerker- oder Bauleistungen am Grundstück 2 Jahre ([§ 14b Abs. 1 Satz 5 UStG](https://www.gesetze-im-internet.de/ustg_1980/__14b.html)), Unterlagen bei Überschusseinkünften über 500.000 € (ab 2027 über 750.000 €) 6 Jahre ([§ 147a AO](https://www.gesetze-im-internet.de/ao_1977/__147a.html)). Daneben lohnt es sich, Bescheide und Belege so lange aufzuheben, wie ein Bescheid noch geändert werden kann.
- **Folgerung:** Wählen kann die Person frei, auch einen Speicher in der Schweiz oder mit Ende-zu-Ende-Verschlüsselung ohne Vertrag.

### Kleine Unternehmen

- **DSGVO:** gilt voll, auch bei einer Ein-Personen-GmbH für die eigenen Lohndaten. Wer Speicher bei einem Dienstleister nutzt, braucht einen Vertrag zur Auftragsverarbeitung. Ob das auch bei Daten gilt, die vor dem Hochladen verschlüsselt werden, ist nicht abschließend geklärt: Die Datenschutzkonferenz sah 2014 den Personenbezug durch Verschlüsselung „regelmäßig nicht“ entfallen ([Orientierungshilfe Cloud Computing](https://www.datenschutzkonferenz-online.de/media/oh/20141009_oh_cloud_computing.pdf)), der EuGH hat 2025 für pseudonymisierte Daten auf die Sicht des Empfängers abgestellt ([C-413/23 P, Rn. 86](https://eur-lex.europa.eu/legal-content/DE/TXT/?uri=CELEX:62023CJ0413)). Praktisch einfach: einen Anbieter mit Vertrag wählen, dann stellt sich die Frage nicht.
- **GoBD:** gilt voll, die Größe des Unternehmens wird aber bei der Bewertung berücksichtigt (Rz. 15, 100, 151). Eine Befreiung für Kleinunternehmen gibt es nicht.
- **Aufbewahrungsfristen** ([§ 147 Abs. 3 AO](https://www.gesetze-im-internet.de/ao_1977/__147.html), Beginn mit Ende des Kalenderjahres nach Abs. 4): Bücher, Aufzeichnungen und Verfahrensdokumentation 10 Jahre, Buchungsbelege 8 Jahre (seit 01.01.2025, [Art. 97 § 19a EGAO](https://www.gesetze-im-internet.de/aoeg_1977/art_97__19a.html)), Briefe und sonstige Unterlagen 6 Jahre. Lohnkonto bis Ende des sechsten Folgejahres ([§ 41 Abs. 1 Satz 9 EStG](https://www.gesetze-im-internet.de/estg/__41.html)).
- **Speicherort:** Deutschland; andere EU-Staaten ohne Antrag, wenn der Datenzugriff voll möglich bleibt (§ 146 Abs. 2a AO); Drittstaaten, auch Schweiz und USA, nur mit Bewilligung des Finanzamts (Abs. 2b).
- **Neu ab 01.01.2027:** § 147 Abs. 2 AO wird neu gefasst (Gesetz vom 21.12.2026, BGBl. 2026 I Nr. 412, gelesen bei [buzer.de](https://www.buzer.de/gesetz/17897/a347930.htm), im BGBl. noch gegenzuprüfen). Künftig dürfen auch Jahresabschlüsse digital aufbewahrt werden; die Daten müssen während der ganzen Frist verfügbar, unverzüglich lesbar und maschinell auswertbar sein. Für eine Fallakte ändert das wenig, bestätigt aber: Die Sicherung muss zehn Jahre lang lesbar bleiben, nicht nur vorhanden sein.

### Was „unveränderbar“ praktisch heißt

GoBD Rz. 110 sagt wörtlich: „Die Ablage von Daten und elektronischen Dokumenten in einem Dateisystem erfüllt die Anforderungen der Unveränderbarkeit regelmäßig nicht, soweit nicht zusätzliche Maßnahmen ergriffen werden, die eine Unveränderbarkeit gewährleisten.“ Als Mittel nennt die Randziffer Hardware (unveränderbare Datenträger), Software (Sicherungen, Sperren, Protokollierung, Versionierung) und Organisation (Zugriffsrechte). Rz. 111 ergänzt, dass auch die Änderungshistorie nicht nachträglich veränderbar sein darf.

Die Bundessteuerberaterkammer nennt in ihren FAQ zur digitalen Aufbewahrung (Stand 19.03.2026, Frage 1.2.20 und 1.2.21, nach dem AWV-Leitfaden) als ausreichendes Beispiel „eine Kombination aus regelmäßigen Sicherungen, Zugriffsschutzmechanismen, Kopien auf nur einmal beschreibbaren Datenträgern, Entzug von Schreibrechten sowie insbesondere eine Verfahrensdokumentation“ ([BStBK-FAQ](https://www.bstbk.de/downloads/bstbk/steuerrecht-und-rechnungslegung/fachinfos/BStBK_FAQ_allgemein_digitale_Aufbewahrung_end.pdf)). Das ist der Maßstab, an dem sich dieses Konzept ausrichtet.

Zu Git oder Prüfsummenketten gibt es keine Aussage von Finanzverwaltung, Kammern oder Fachliteratur, weder dafür noch dagegen. Die Finanzverwaltung erteilt ohnehin keine Testate (Rz. 180). Unsere Einschätzung: Git und die Prüfsummenkette im Lohnjournal machen Änderungen sichtbar, verhindern sie aber nicht. Wer das Repository besitzt, kann die Historie neu schreiben. Tragfähig wird das erst, wenn der Stand außerhalb der eigenen Kontrolle festgehalten wird: eine Kopie, die man selbst nicht ändern kann, oder ein Zeitstempel von Dritten.

**Ist Object Lock Pflicht?** Nein. Die GoBD verlangen ein Ergebnis, keine Technik: Der ursprüngliche Inhalt muss feststellbar bleiben (§ 146 Abs. 4 AO), Änderungen dürfen nicht unbemerkt möglich sein, und die Unterlagen müssen über die ganze Frist vollständig vorhanden sein. Prüfsummen und Zeitstempel decken nur den zweiten Punkt ab. Sie zeigen eine Änderung an, verhindern aber nicht, dass alle Kopien gelöscht oder überschrieben werden (eigener Fehler, fehlerhaftes Skript, Erpressungssoftware). Dafür braucht es mindestens eine Kopie außerhalb des unmittelbaren Zugriffs. Drei gleichwertige Wege:

| Mittel | Wer das Löschen verhindert |
|---|---|
| Object Lock im Compliance-Modus | der Anbieter, technisch |
| M-DISC oder andere einmal beschreibbare Scheibe | das Medium |
| Festplatte außer Haus, nie gleichzeitig mit den anderen Kopien angeschlossen | die Organisation, beschrieben in der Verfahrensdokumentation |

Object Lock ist damit eine Zusatzabsicherung und der stärkste Nachweis, weil ein Dritter ihn garantiert. Der Standardweg ohne Sperre ist vertretbar, wenn Prüfsummen, Zeitstempel und eine nicht ständig erreichbare Kopie zusammenkommen und das in der Verfahrensdokumentation steht. Bei einer Außenprüfung zählt das Gesamtbild; kritisch wird es, wenn Unterlagen fehlen oder ihre Echtheit nicht mehr belegbar ist.

## 2. Variante eigene Datenträger

### Bausteine

| Baustein | Was es leistet | Grenzen |
|---|---|---|
| **3-2-1-Regel**: 3 Kopien, 2 Medienarten, 1 außer Haus | schützt gegen Defekt, Diebstahl, Brand, Ransomware | Die Regel stammt aus der Fotografie (Peter Krogh, 2005); das BSI nennt sie für Organisationen ([Hilfsmittel zu BSI-Standard 200-4](https://www.bsi.bund.de/SharedDocs/Downloads/DE/BSI/Grundschutz/Hilfsmittel/Standard200_4_BCM/Standard_200-4_Vorschlaege_zu_BC_Strategien.pdf?__blob=publicationFile&v=5)). Die erweiterte Form 3-2-1-1-0 verlangt zusätzlich eine Kopie offline oder unveränderbar und eine geprüfte Wiederherstellung. |
| **Verschlüsselung** | Vertraulichkeit bei Verlust des Datenträgers (Art. 32, Art. 34 Abs. 3 lit. a DSGVO) | Passwort weg heißt Daten weg. Für das Finanzamt muss die Akte entschlüsselt bereitstehen (GoBD Rz. 134). |
| **Prüfsummen, Git** | macht jede Änderung sichtbar, `git fsck` und `lohnbelege.py --pruefen` finden sie | verhindert nichts, solange der Prüfwert nicht extern liegt |
| **Einmal beschreibbare Medien** (M-DISC, BD-R) | Inhalt nicht mehr änderbar, stärkster „Hardware“-Schutz für Laien | Disc kann vernichtet und neu gebrannt werden. Brenner nötig, Markt schrumpft (Sony hat 2025 die BD-R-Produktion eingestellt, Verbatim liefert weiter). Löschen nach Fristende nur durch Vernichten. |
| **NAS mit WORM** (z. B. Synology WriteOnce, QNAP WORM) | Sperre, die auch der Administrator nicht aufheben kann | teuer, Einrichtung anspruchsvoll, steht meist im selben Haus |
| **Schreibschutz im Dateisystem** (`chflags uchg`, `chattr +i`, Schalter am USB-Stick) | gegen Versehen | nicht gegen Absicht, mit Adminrechten aufhebbar |

### Werkzeuge zur Verschlüsselung

| Werkzeug | offen | Plattformen | Lesbarkeit in 10 Jahren |
|---|---|---|---|
| FileVault, APFS verschlüsselt | nein | macOS | hängt an Apple |
| BitLocker To Go | nein | Windows, Einrichten erst ab Pro | hängt an Microsoft |
| [LUKS](https://manpages.debian.org/unstable/cryptsetup-bin/cryptsetup-luksHeaderBackup.8.en.html) | ja | Linux | gut, Header sichern |
| [VeraCrypt](https://veracrypt.jp/en/Home.html) | ja | Windows, macOS, Linux | gut; auditiert 2016 (Quarkslab) und 2020 (Fraunhofer SIT für das BSI) |
| [Cryptomator](https://docs.cryptomator.org/security/architecture/) | ja | Desktop und mobil | gut, verschlüsselt Datei für Datei |
| [restic](https://restic.readthedocs.io/), [Borg](https://borgbackup.readthedocs.io/), [Kopia](https://kopia.io/) | ja | alle (Borg vor allem Unix) | gut, wenn das Programm mit archiviert wird; prüfen mit `check --read-data` |
| [age](https://age-encryption.org/) (verschlüsselt einzelne Dateien) | ja | alle | gut, einfaches Format |

Für eine Akte, die auf mehreren Systemen lesbar bleiben soll, sind die offenen, plattformübergreifenden Werkzeuge die bessere Wahl. FileVault auf dem Arbeitsrechner bleibt trotzdem sinnvoll, als Schutz des Originals.

### Haltbarkeit über 10 Jahre

| Medium | Angabe | Einordnung |
|---|---|---|
| Festplatte (HDD) | 1,36 % Ausfälle pro Jahr im Betrieb ([Backblaze Drive Stats 2025](https://www.backblaze.com/blog/backblaze-drive-stats-for-2025/)) | für stromlose Lagerung gibt es keine belastbare Zahl |
| SSD | Datenerhalt stromlos mindestens 1 Jahr bei 30 °C am Ende der Lebensdauer (JEDEC JESD218) | neue SSDs halten meist länger, als einzige Kopie im Schrank trotzdem ungeeignet |
| USB-Stick, SD-Karte | keine belastbaren Angaben | nie als einzige Kopie |
| M-DISC | „mehrere hundert Jahre“ laut Hersteller nach beschleunigter Alterung ([Verbatim](https://verbatim.com/subcat/optical-media/m-disc/m-disc-bd-r/?con=699)) | Herstellerversprechen, Rezeptur 2022 geändert |
| Band (LTO) | 30 Jahre und mehr | Laufwerk ab etwa 8.000 €, für 10 GB unverhältnismäßig |

Daraus folgt: Kein Medium hält sicher zehn Jahre ohne Pflege. Einmal im Jahr die Prüfsummen lesen, alle vier bis fünf Jahre auf neue Datenträger umkopieren.

### Kosten und Aufwand

| Aufbau | Kosten 10 Jahre (grob, Preise 2026 stark gestiegen) | Aufwand |
|---|---|---|
| zwei externe Festplatten, verschlüsselt, eine außer Haus, Tausch nach 5 Jahren | 300 bis 500 €, mit vorhandenen Datenträgern fast nichts | Einrichtung 2 bis 4 Stunden, monatlich 15 Minuten Platte tauschen oder anstecken |
| dazu jährlich eine M-DISC | plus 180 bis 300 € (Brenner und Rohlinge) | 30 Minuten im Jahr |
| NAS mit WORM | 800 bis 1.500 € inklusive Strom | hoch, eher für Betriebe mit IT-Kenntnis |

### Bewertung

- **DSGVO:** gut. Keine Dritten, kein Vertrag, Verschlüsselung schützt bei Verlust.
- **GoBD:** erreichbar, aber an Disziplin gebunden. Der Schutz gegen unbemerkte Änderung entsteht aus Git, Prüfsummen, einer Kopie außer Haus und der Verfahrensdokumentation. Echte Unveränderbarkeit gibt es nur mit einmal beschreibbaren Medien oder einem WORM-NAS. Die Kopie außer Haus muss in Deutschland oder der EU liegen (Bankschließfach, Familie, Büro).
- **Schwachstellen in der Praxis:** Sicherung nie getestet, Passwort nur im verschlüsselten Bestand notiert, alle Kopien im selben Raum, Platte dauerhaft angesteckt und von Ransomware mitverschlüsselt, Synchronisation oder RAID für eine Sicherung gehalten, niemand außer der Person selbst kann die Akte öffnen.

## 3. Variante kostengünstige Online-Dienste

Preise vom 25.12.2026, 10-Jahres-Wert als heutiger Preis mal 120 Monate. Alle Dienste sind kostenpflichtige, geschlossene Dienste, sofern nicht anders vermerkt. Mit **(ungeprüft)** markierte Angaben stammen nur aus Suchergebnissen.

### a) Objektspeicher mit Object Lock in der EU

Object Lock ist ein Standard der S3-Schnittstelle: Eine Datei wird beim Hochladen mit einem Datum versehen, bis zu dem sie niemand löschen oder überschreiben kann. Im **Compliance-Modus** gilt das auch für den Kontoinhaber und den Anbieter-Support; das Datum lässt sich verlängern, nicht verkürzen. Im **Governance-Modus** kann ein besonders berechtigter Zugang die Sperre aufheben.

| Dienst | Preis | 10 GB über 10 Jahre | Standort, Sitz | AVV | Object Lock | Insolvenzrisiko |
|---|---|---|---|---|---|---|
| [IONOS Object Storage](https://cloud.ionos.de/storage/object-storage) | 0,007 €/GB/Monat netto, kein Grundpreis | 8,40 € | Deutschland (auch ES, USA wählbar), Sitz DE | ja, [Teil der AGB](https://www.ionos.de/hilfe/index.php?id=3212) (Geltung für IONOS Cloud prüfen) | [Compliance und Governance](https://docs.ionos.com/cloud/backup-and-storage/ionos-object-storage/settings/object-lock), bei Anlage des Buckets | gering, börsennotiert |
| [OVHcloud](https://www.ovhcloud.com/de/public-cloud/prices/) 1-AZ | ca. 0,0084 €/GiB brutto | 10,13 € | mehrere EU-Regionen, Sitz FR | [Anhang zu den AGB](https://www.ovhcloud.com/de/terms-and-conditions/privacy-policy/) | [Compliance und Governance](https://docs.ovhcloud.com/en/guides/storage-and-backup/object-storage/s3-managing-object-lock) | gering |
| [Scaleway](https://www.scaleway.com/en/pricing/storage/) | ca. 0,016 €/GB (ungeprüft), Erhöhung ab 2027 angekündigt | ca. 19 € | Paris, Amsterdam, Warschau, Sitz FR | DPA vorhanden | ja (ungeprüft) | gering, Iliad-Gruppe |
| [Exoscale](https://www.exoscale.com/pricing/) | 0,0000275 €/GiB/Stunde | 24 € | Zonen u. a. Frankfurt, München, Wien; Schweizer Anbieter | nicht geprüft | ja (ungeprüft) | mittel |
| [STACKIT](https://stackit.de/) | ca. 0,027 €/GB (ungeprüft) | ca. 32 € | DE, AT, Schwarz-Gruppe | nicht geprüft | [ja, je Sperre höchstens 365 Tage](https://docs.stackit.cloud/products/storage/object-storage/basics/object-lock/), verlängerbar | gering |
| [Hetzner Object Storage](https://www.hetzner.com/storage/object-storage/) | Grundpreis 6,49 €/Monat netto inkl. 1 TB | 779 € netto | Falkenstein, Nürnberg, Helsinki | ja, im Kundenkonto | [Compliance und Governance](https://docs.hetzner.com/de/storage/object-storage/howto-protect-objects/protect-object-lock-retention) | gering |
| [Backblaze B2](https://www.backblaze.com/cloud-storage/pricing) EU Central | erste 10 GB frei, danach 6,95 USD/TB | 0 € | Amsterdam, **Sitz USA** | [DPA](https://www.backblaze.com/company/policy/dpa-for-eea-eu-residents) | [Compliance und Governance](https://www.backblaze.com/docs/cloud-storage-object-lock) | mittel; US-Anbieter, Zugriff nach CLOUD Act denkbar |

Auffällig: Abgerechnet nach Verbrauch kostet eine kleine Akte Cent-Beträge. Teuer werden nur Angebote mit Grundpreis oder Mindestmenge (Hetzner, Wasabi mit 1 TB Mindestabnahme).

**Hetzner genauer angesehen** (abgerufen am 25.12.2026): Der Grundpreis von 6,49 €/Monat netto fällt an, sobald ein einziger Bucket existiert, auch leer; eine kleinere Stufe gibt es nicht ([Preise](https://www.hetzner.com/storage/object-storage/)). Object Lock muss beim Anlegen des Buckets aktiviert werden. Die [FAQ](https://docs.hetzner.com/de/storage/object-storage/faq/buckets-objects/) sagt außerdem ausdrücklich: Kündigung ist jederzeit möglich, danach werden alle Daten „unwiederbringlich“ gelöscht, auch gesperrte; und Hetzner bietet keine Produkte an, die für GoBD-konforme Aufbewahrung ausgelegt sind. Technisch ist das Angebot gleichwertig, für eine kleine Akte aber rund hundertmal teurer als die Abrechnung nach Verbrauch. Die günstigere [Storage Box](https://www.hetzner.com/storage/storage-box/) (BX11, 1 TB, 3,20 €/Monat netto, Deutschland oder Finnland, mit rclone, restic, Borg) hat keine Sperrfunktion; Snapshots kann der Nutzer selbst löschen. Sie taugt als verschlüsselte Kopie außer Haus im Standardweg, nicht als Ersatz für Object Lock. Lohnend wird Hetzner erst, wenn der Speicher ohnehin für andere Zwecke gebucht ist. Object Lock schützt bei keinem Anbieter gegen Vertragsende: Bei Zahlungsausfall, Kündigung oder Insolvenz können die Daten trotzdem weg sein. Deshalb braucht jede Cloud-Variante eine eigene Zweitkopie.

Werkzeuge dafür sind offen und kostenlos: [rclone](https://rclone.org/s3/) setzt die Sperre direkt beim Hochladen (`--s3-object-lock-mode`, `--s3-object-lock-retain-until-date`), [Kopia](https://kopia.io/docs/advanced/ransomware-protection/) kann Object Lock selbst verwalten und Fristen verlängern, restic arbeitet auf gesperrten Buckets, kann dort aber nicht aufräumen.

#### Praxistest bei AWS (25.12.2026)

Mit ausgedachten Daten im Konto des Projektpaten durchgespielt, Region Frankfurt. Die Sperre hielt, was sie verspricht: Im Compliance-Modus scheiterten Löschen, Verkürzen und Herabstufen auf Governance auch für den Root-Zugang mit dem Recht, Sperren zu umgehen. Nach Ablauf ließ sich das Objekt löschen. Zwei Befunde sind für jede Umsetzung wichtig:

- **Überschreiben ist trotz Sperre möglich, als neue Version.** Ein Upload unter demselben Namen legt eine neue Version an, die gesperrte bleibt unverändert darunter. Wer nur „die neueste Datei“ abruft, bekommt die neue. Darum gehört die `VersionId` jedes Uploads ins Siegel, und geprüft wird immer gegen Prüfwert und `VersionId`, nie gegen den Dateinamen allein.
- **Überschreiben lässt sich ganz verbieten.** Eine Bucket-Richtlinie, die `s3:PutObject` ohne den Kopf `If-None-Match: *` ablehnt (Bedingung `"Null": {"s3:if-none-match": "true"}`), macht jeden belegten Namen endgültig. Getestet: Ein zweiter Upload ergibt `PreconditionFailed`, ohne den Kopf lehnt die Richtlinie ab, auch für Root. Mit `"StringNotEquals": {"s3:object-lock-mode": "COMPLIANCE"}` lehnt dieselbe Richtlinie außerdem jeden Upload ohne Compliance-Sperre ab, sodass kein Bündel versehentlich ungeschützt landet.

Folge für die Werkzeuge: rclone 1.76 sendet kein `If-None-Match` und scheitert an dieser Richtlinie. In einen so gehärteten Bucket wird mit der AWS-CLI hochgeladen (`aws s3api put-object --if-none-match '*' --object-lock-mode COMPLIANCE --object-lock-retain-until-date … --checksum-algorithm SHA256`), rclone bleibt für Prüfen, Abrufen und ungehärtete Ziele. Weitere Kleinigkeiten aus dem Test: Ein Nutzer, der nur den Archiv-Bucket sehen darf, braucht in rclone `no_check_bucket = true`; ein IAM-Muster `name-*` deckt den Bucket `name` ohne Suffix nicht ab; Uploads in Buckets mit Object Lock brauchen eine Prüfsumme (`--checksum-algorithm`), sonst lehnt S3 sie ab.

#### Große US-Anbieter mit Rechenzentrum in Frankfurt

Wer schon ein Konto bei AWS, Microsoft Azure oder Google Cloud hat, kann dort genauso sperren und spart sich die Anmeldung bei einem neuen Anbieter. Preise in USD netto, Region Frankfurt, abgerufen am 25.12.2026.

| Dienst | Archivklasse je GB/Monat | 10 GB über 10 Jahre plus ein Download | Sperre | mit rclone setzbar | AVV |
|---|---|---|---|---|---|
| [AWS S3](https://aws.amazon.com/s3/pricing/) eu-central-1 | 0,0018 (Glacier Deep Archive, mind. 180 Tage), Standard 0,0245 | ca. 2,40 | [Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html), Compliance und Governance, Datum je Objekt | ja, dieselben Flags wie oben | [automatisch in den Service Terms](https://aws.amazon.com/service-terms/) |
| [Azure Blob Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/access-tiers-overview) Germany West Central | 0,0018 (Archive, mind. 180 Tage), Hot 0,0196 | ca. 2,40 | [Immutable Storage](https://learn.microsoft.com/en-us/azure/storage/blobs/immutable-storage-overview), locked und unlocked, Datum je Version | nein, keine Flags dokumentiert; Sperre über Azure-Werkzeuge | [DPA](https://www.microsoft.com/licensing/docs/view/Microsoft-Products-and-Services-Data-Protection-Addendum-DPA) Teil der Verträge |
| [Google Cloud Storage](https://cloud.google.com/storage/pricing) europe-west3 | 0,0025 (Archive, mind. 365 Tage), Standard 0,023 | ca. 4,70 | [Object Retention Lock](https://docs.cloud.google.com/storage/docs/object-lock) und Bucket Lock | vermutlich über die S3-Schnittstelle, nicht getestet | [CDPA](https://cloud.google.com/terms/data-processing-addendum) Teil des Vertrags |

Für die Sperre haben alle drei Gutachten nach US-Finanzaufsichtsrecht (Cohasset, SEC 17a-4), ein GoBD-Testat habe ich bei keinem gefunden. AWS hat einen [GoBD-Leitfaden](https://aws.amazon.com/de/blogs/germany/leitfaden-zur-gobd-compliance-auf-aws/) ohne Gewähr. Die Archivklassen sind die günstigsten Angebote im ganzen Vergleich, haben aber zwei Haken: Ein Abruf dauert Stunden bis zwei Tage, und wer vor Ablauf der Mindestdauer löscht, zahlt trotzdem. Für eine Akte, die man nur zur Prüfung oder im Schadensfall holt, passt das.

Einordnung:

- **GoBD:** gleichwertig mit den EU-Anbietern, denn für § 146 Abs. 2 AO zählt der Ort der Daten, und der ist Frankfurt.
- **DSGVO:** Der Mutterkonzern sitzt in den USA, US-Behörden können über den CLOUD Act auch auf Daten in Frankfurt zugreifen. Rechtlich trägt derzeit das EU-US Data Privacy Framework, für das alle drei zertifiziert sind. Die Klage dagegen hat das EuG am 03.09.2025 abgewiesen ([T-553/23](https://eur-lex.europa.eu/legal-content/EN/ALL/?uri=CELEX%3A62023TJ0553)), das Rechtsmittel C-703/25 P beim EuGH läuft noch. Fällt das Framework, bleiben Standardvertragsklauseln. Weil die Bündel vor dem Hochladen mit age verschlüsselt werden und der Schlüssel nie beim Anbieter liegt, sieht der Anbieter nur Chiffrat. Serverseitige Verschlüsselung des Anbieters (etwa mit dessen Schlüsselverwaltung) reicht dafür nicht.
- **Bedienung:** Konto, Rechteverwaltung und Abrechnung sind aufwendiger als bei IONOS. Ein eigener Zugang nur für die Akte mit Schreibrecht auf einen Bucket, und eine Budgetwarnung, gehören dazu.
- **Empfehlung:** Wer dort schon ein Konto hat, darf es nehmen, am einfachsten AWS, weil rclone die Sperre direkt setzt. Neu anlegen würde ich für eine Akte keines davon. Souveränitätsangebote (AWS European Sovereign Cloud in Brandenburg seit Januar 2026, Delos Cloud) sind auf Behörden und Konzerne zugeschnitten und hier nicht geprüft.

### b) Cloudspeicher mit Ende-zu-Ende-Verschlüsselung

| Dienst | Preis | 10 Jahre | Standort, Sitz | AVV | Unveränderbarkeit | Hinweis |
|---|---|---|---|---|---|---|
| [Proton Drive](https://proton.me/drive/pricing) | 5 GB frei, 200 GB 47,88 €/Jahr | 0 bzw. 479 € | **Schweiz** | [DPA für Organisationen](https://proton.me/legal/dpa) | Versionen, kein WORM | für Privatpersonen gut; für Bücher eines Unternehmens Drittstaat, also Bewilligung nötig |
| [Filen](https://filen.io/pricing) | 200 GiB 1,99 €/Monat | 239 € | Deutschland, kleine UG | keiner gefunden | nicht geprüft | Clients offen; für Unternehmen ohne AVV schwierig |
| [pCloud](https://www.pcloud.com/cloud-storage-pricing-plans.html) | 500 GB 49,99 €/Jahr, Verschlüsselung extra | 500 bis 1.000 € | Luxemburg wählbar, Sitz Schweiz | nur für Business | kein WORM | Schweizer Vertragspartner bei EU-Speicherort, Einordnung unter § 146 Abs. 2a offen |
| [Tresorit](https://tresorit.com/pricing/personal) | 50 GB 4,79 €/Monat | 575 € | Irland (Azure), DE ab Business | ab Professional | 5 bis 25 Versionen | geschlossen, Export nur über eigene Programme |
| [Internxt](https://internxt.com/pricing) | 1 GB frei, 1 TB einmalig 380 € (Aktion) | 0 bzw. 380 € | Spanien | laut Bedingungen | Papierkorb, Versionen | Clients offen |
| [Hetzner Storage Share](https://www.hetzner.com/storage/storage-share/) (Nextcloud) mit Cryptomator | 4,29 €/Monat netto | 515 € netto | Deutschland | ja | Papierkorb, Versionen, kein WORM | Nextcloud offen |

Diese Dienste sind bequem für Privatpersonen, für die Unveränderbarkeit aber schwächer als Object Lock und teurer, weil sie in großen Paketen verkauft werden.

### c) Git-Hoster

| Angebot | Kosten 10 Jahre | Einordnung |
|---|---|---|
| [Codeberg](https://codeberg.org/Codeberg/org/src/branch/main/TermsOfUse.md) | 0 | **Ungeeignet.** Die Nutzungsbedingungen erlauben private Repositorys nur für freie Software und „really small & personal stuff“, ausdrücklich nicht als persönlichen Cloudspeicher. Kein AVV gefunden. |
| Forgejo auf eigenem kleinen Server, z. B. [Hetzner CX23](https://www.hetzner.com/cloud/cost-optimized/) | ca. 720 € netto | offen und unter eigener Kontrolle, aber kein Schutz gegen Löschen, dazu Pflege des Servers |
| GitHub, GitLab.com | 0 | Anbieter und Speicher in den USA: für Unterlagen eines Unternehmens Drittstaat nach § 146 Abs. 2b AO. Für Privatpersonen möglich, mit Verschlüsselung (z. B. `git-remote-gcrypt`). |

Ein Git-Hoster bringt für eine Akte keinen Vorteil gegenüber einem Objektspeicher. Die Historie bleibt überschreibbar (Force-Push), und die Rechtslage ist schlechter.

### d) Revisionssichere Archivdienste

| Dienst | Preis | 10 Jahre | Testat | Einordnung |
|---|---|---|---|---|
| [einfachArchiv](https://www.einfacharchiv.com/preise) | 150 Dokumente frei, 5.000 Dokumente 9 €/Monat netto | 0 bzw. 900 bis 1.080 € | IDW PS 880 laut Hersteller, Bericht nicht eingesehen | allgemeines Dokumentenarchiv |
| [Lexware Office](https://www.lexware.de/preise/), Belegerfassung | 7,90 €/Monat netto | 948 € | [Testat abrufbar](https://www.lexware.de/gobd-zertifikat/) | auf Belege und Buchhaltung zugeschnitten |
| [ecoDMS](https://www.ecodms.de/en/ecodms-archive/licensing-model-ecodms/official-price-list-of-the-ecodms-license-fee) (lokal installiert) | 148,75 € einmalig je Verbindung | ab 149 € plus Updates | nicht belegt | geschlossene Software auf eigener Hardware |

**Vergleich: [Rechnungskit](https://rechnungskit.de/sicherheit).** Ein Rechnungsprogramm für Onlinehändler (Happy Coffee GmbH, seit September 2026 am Markt, 29 €/Monat netto plus Cent-Beträge je Rechnung). Interessant ist es, weil der Anbieter offenlegt, wie er speichert, und das deckt sich mit der Empfehlung dieses Konzepts: versionierter Objektspeicher bei Hetzner in Falkenstein mit Object Lock, SHA-256 über Original und verschlüsseltes Objekt mit Prüfung bei jedem Abruf, Sperre gegen Ändern und Löschen in der Datenbank, clientseitig verschlüsselte Sicherung an einem zweiten Standort ([Verfahrensdokumentation](https://rechnungskit.de/verfahrensdokumentation), [AVV](https://rechnungskit.de/avv)). Offen bleibt laut eigener Seiten, ob Compliance- oder Governance-Modus gilt; die AGB nennen eine Löschung 90 Tage nach Vertragsende, was zur Aussage „technisch gesperrt, auch für uns“ nicht passt. Kein Testat, kein offener Code, keine Regelung für eine Insolvenz. Eingehende Belege einschließlich Lohnunterlagen lassen sich als PDF oder Bild ablegen, es ist aber kein allgemeines Archiv. Für eine Fallakte kommt es deshalb nicht in Frage, als Muster für `akte.py sichern` und `siegeln` schon. Alle Angaben vom Anbieter, abgerufen am 25.12.2026, nicht im System geprüft.

Ein Testat bescheinigt die Software, nicht die Ordnungsmäßigkeit im Einzelfall; die Verfahrensdokumentation bleibt Pflicht. Diese Dienste lohnen sich, wenn viele Belege von außen kommen und verschlagwortet werden sollen. Für eine Fallakte, die das Projekt selbst strukturiert, sind sie teuer und schaffen eine Abhängigkeit, aus der der Ausstieg schwer ist.

### „Ohne Bezahlsoftware“ und Online-Speicher

Das Manifest verlangt, dass niemand ein Programm kaufen oder abonnieren muss. Alle hier empfohlenen Programme (Git, age, rclone, restic, Kopia, VeraCrypt, Cryptomator) sind offen und kostenlos. Ein Objektspeicher ist kein Programm, sondern Infrastruktur, vergleichbar mit einem Bankschließfach für die Kopie außer Haus. Er ist über einen offenen Standard (S3) erreichbar und jederzeit gegen einen anderen Anbieter tauschbar. Trotzdem bleibt er eine Ausnahme mit Kosten und wird im Modul so gekennzeichnet.

**Entschieden am 25.12.2026:** Es gibt immer zwei Wege nebeneinander.

| Weg | Was | Wer trägt die Sorgfalt |
|---|---|---|
| Standardweg, offen und kostenlos | eigene Datenträger nach 3-2-1, Siegel und Prüfung mit `akte.py`, Verfahrensdokumentation | die Person selbst: Platten tauschen, Prüfung im Jahr, Schlüssel verwahren |
| Komfortweg, bezahlt | zusätzlich EU-Objektspeicher mit Object Lock, angesteuert über offene Werkzeuge | teilweise der Dienst: Sperre gegen Löschen, Kopie außer Haus, Verfügbarkeit |

Kein Modul darf nur den Komfortweg kennen. Die Werkzeuge bleiben in beiden Wegen dieselben, damit ein Wechsel jederzeit möglich ist.

### Ausbaustufe: gemeinnütziger Speicherdienst

Für Menschen ohne technische Erfahrung sind beide Wege noch zu viel Handarbeit. Eine spätere Ausbaustufe der Schwarm-Bürokratie könnte deshalb einen eigenen Speicherdienst unter einem gemeinnützigen Träger anbieten: Speicher mit Object Lock in Deutschland, Upload direkt aus `akte.py sichern`, Preis nahe an den Kosten. Der Dienst sähe nur verschlüsselte Bündel, nie Inhalte.

Was dafür zu klären wäre, bevor jemand baut:

- **Träger:** Verein oder gGmbH, und ob Speicherplatz für Akten Dritter unter einen gemeinnützigen Zweck fällt (§ 52 AO) oder ein wirtschaftlicher Geschäftsbetrieb ist.
- **Rolle nach DSGVO:** Auftragsverarbeiter für Kleinunternehmen, also AVV, Verzeichnis, technische Maßnahmen nach Art. 32. Für Privatpersonen einfacher.
- **Unterbau:** selbst betriebene Hardware oder ein EU-Objektspeicher darunter. Der zweite Weg ist billiger zu starten, der Dienst wäre dann eine dünne Schicht mit eigener AVV-Kette.
- **Dauer:** Ein Speicherdienst für Akten muss länger leben als die längste Frist, also mindestens zehn Jahre. Regelung für Auflösung oder Insolvenz des Trägers vorab festlegen, etwa Rückgabe aller Bündel und Übergabe an einen anderen Träger.
- **Haftung:** Was passiert, wenn ein Bündel verloren geht. Die eigene Kopie der Person bleibt deshalb Pflicht, auch im Komfortweg.

### Anbieter wechseln: Umzug eines gesperrten Archivs

Ein Wechsel, etwa von AWS zu IONOS, ist rechtlich möglich und bei diesem Aufbau einfach. Drei Dinge muss man wissen.

**Was die GoBD verlangen.** Bei Systemwechsel oder Auslagerung muss das alte System nicht weiter vorgehalten werden, wenn die Daten mit Metadaten und Verknüpfungen „quantitativ und qualitativ gleichwertig“ überführt werden und das neue System „die gleichen Auswertungen“ erlaubt; nur das Format darf sich ändern, nicht der Inhalt, und „die vorgenommenen Änderungen sind zu dokumentieren“ (GoBD Rz. 142, sonst Rz. 143: Altsystem bis Fristende vorhalten). Änderungen der Verfahrensdokumentation müssen nachvollziehbar bleiben (Rz. 154). Für unsere Bündel ist das leicht: Umgezogen wird dieselbe Datei, Bit für Bit, im selben Format. Ausgewertet wird sie vorher wie nachher mit Git und age auf dem eigenen Rechner, nicht mit Funktionen des Anbieters. Der Speicher ist hier nur ein Ablageort. Die [BStBK-FAQ](https://www.bstbk.de/downloads/bstbk/steuerrecht-und-rechnungslegung/fachinfos/BStBK_FAQ_allgemein_digitale_Aufbewahrung_end.pdf) (Frage 1.2.35) verlangt für Migrationen eine Einzelfallbetrachtung; eine Aussage zu Prüfsummen oder Cloud-Umzügen gibt es von Verwaltung und Kammern nicht.

**Die Sperre zieht nicht mit.** Object Lock hängt am Objekt beim jeweiligen Anbieter. Beim neuen Anbieter entsteht ein neues Objekt, die Sperre wird dort neu gesetzt. Zwei Fehler sind naheliegend:

- Neue Sperre mit frischen zehn Jahren statt mit dem ursprünglichen Enddatum. Richtig ist das alte Datum je Bündel, gelesen aus dem eigenen `siegel.log` oder per `get-object-retention` beim alten Anbieter.
- Beim alten Anbieter zuerst löschen. Das geht im Compliance-Modus ohnehin nicht. Die alte Kopie bleibt bis zu ihrem Datum gesperrt, eine Lücke im Schutz entsteht also nicht, solange die neue Sperre gesetzt ist, bevor die alte abläuft.

Der Preis dafür: Die alte Kopie kostet weiter Geld, bis sie abläuft. Vorzeitig loswerden lässt sie sich nur über das ganze Konto. Bei AWS ist das Schließen des Kontos laut Doku „the only way“, gelöscht wird nach 90 Tagen ([Kontoschließung](https://docs.aws.amazon.com/accounts/latest/reference/manage-acct-closing.html)). Bei Azure scheitert das Löschen des Speicherkontos, solange ein gesperrter Container darin liegt; bei Google blockiert eine automatische Sperre (Lien) das Löschen des Projekts, bis der Inhaber sie entfernt. Für eine kleine Akte geht es um Cent-Beträge, man lässt die alte Kopie also einfach auslaufen. Für den Umzug heißt das außerdem: Bündel je Jahrgang mit eigenem Datum sperren, nicht alles bis zum spätesten Datum, dann laufen die alten Kopien Jahr für Jahr aus.

Rechtlich muss die alte Kopie nicht bleiben, nach einem gleichwertigen Umzug darf sie weg (Rz. 142). Sie bleibt nur, weil die Sperre im Compliance-Modus es technisch erzwingt. Bezahlt wird dabei nicht im Voraus: Alle genannten Anbieter rechnen monatlich nach tatsächlich belegtem Speicher ab, die Sperre selbst kostet nichts extra. Wer nach drei Jahren umzieht, zahlt für die restlichen Sperrjahre also weiter monatlich, bei 10 GB in Glacier Deep Archive rund 2 Cent im Monat. Bleibt die Rechnung unbezahlt, kann der Anbieter das Konto sperren und kündigen, die Sperre schützt davor nicht. Tipp für AWS: Das Archiv in ein eigenes Konto nur für die Akte legen (über AWS Organizations ohne neue Anmeldung möglich). Dann lässt sich nach einem Umzug genau dieses Konto schließen, ohne die übrigen Dienste zu treffen.

**Was das Recht beim Wechsel hilft.** Der [Data Act](https://eur-lex.europa.eu/legal-content/DE/TXT/HTML/?uri=CELEX:32023R2854) gilt auch für Speicherdienste. Ab dem 12.01.2027 dürfen Anbieter keine Wechselentgelte mehr verlangen, dazu zählen Entgelte für das Herunterladen der Daten (Art. 29, ErwG 88); bis dahin höchstens die eigenen Kosten. Kündigungsfrist höchstens zwei Monate, danach mindestens 30 Tage zum Abholen (Art. 25 Abs. 2). Nach DSGVO braucht der neue Anbieter einen AVV, der alte muss löschen, „sofern nicht“ eine Pflicht zur Speicherung besteht (Art. 28 Abs. 3 lit. g). Die laufende Sperre ist durch die Aufbewahrungspflicht gedeckt, und der alte Anbieter hält nur Chiffrat. Das Verzeichnis der Verarbeitungstätigkeiten bekommt den neuen Empfänger.

#### Nachweis, dass sich nichts geändert hat

Der Nachweis darf nicht beim Anbieter liegen, sonst zieht er nicht mit um. Protokolle des alten Anbieters (etwa AWS CloudTrail) und dessen eigene Prüfsummen bleiben dort. Der Aufbau dieses Konzepts trägt den Nachweis selbst:

1. **Vorher:** Für jede Datei unter `belege/` steht ein SHA-256-Wert im `siegel.log`, für jedes Bündel der Prüfwert des Chiffrats. Beide sind mit einem Zeitstempel nach RFC 3161 bestätigt, der beweist, dass genau dieser Wert vor dem Umzug existierte.
2. **Bestand sichern:** Liste aller Objekte beim alten Anbieter mit Größe, Prüfwert und Sperrdatum exportieren und in die Akte legen. Das belegt, dass dort eine Sperre bestand.
3. **Kopieren und prüfen:** je Bündel die im Siegel notierte Version holen (nicht „die neueste“) und beim neuen Ziel mit Sperre auf das ursprüngliche Datum hochladen, danach `rclone check --download`, das jede Datei auf beiden Seiten liest und vergleicht.
4. **Gegen das Siegel prüfen:** Stichprobe oder alle Bündel vom neuen Anbieter holen, Prüfwert gegen `siegel.log` vergleichen, entschlüsseln, `git bundle verify`, Prüfsummen der Belege gegen das Siegel. Stimmen die Werte, ist bewiesen, dass der Inhalt beim neuen Anbieter derselbe ist wie am Tag des Zeitstempels, egal was dazwischen passiert ist.
5. **Dokumentieren:** Migrationsprotokoll in `verlauf.md` (Datum, alter und neuer Anbieter, Liste der Bündel mit Prüfwert und Sperrdatum, Ergebnis der Prüfung) und neue Fassung von Abschnitt 4 der Verfahrensdokumentation, die alte bleibt in Git sichtbar.

Weil der Nachweis an der Datei hängt und nicht am Speicher, gilt dasselbe für den Umzug von einer Festplatte in die Cloud und zurück. Das ist der eigentliche Vorteil gegenüber einem Archivdienst mit eigenem Format: Dort hängen Nachweis und Auswertung am System, und der Wechsel ist eine echte Migration nach Rz. 142.

## 4. Gegenüberstellung

| | Eigene Datenträger | EU-Objektspeicher mit Object Lock plus eigene Kopie | E2E-Cloudspeicher | Git-Hoster | Revisionssicheres Archiv |
|---|---|---|---|---|---|
| DSGVO | gut, keine Dritten | gut mit AVV und Verschlüsselung vor dem Hochladen | gut für Privat; AVV und Standort je Anbieter prüfen | USA problematisch, Codeberg ungeeignet | gut mit AVV |
| GoBD | erreichbar mit Disziplin, Unveränderbarkeit schwach ohne WORM-Medium | gut: Sperre durch Dritte, Datum je Jahrgang, Löschung nach Fristende | schwach, nur Versionen; Schweiz Drittstaat | schwach, Historie überschreibbar | gut, mit Testat |
| Sicherheit gegen Verlust | gut bei 3-2-1, schwach bei Bequemlichkeit | sehr gut, zwei unabhängige Orte | gut | mittel | gut, aber ein Anbieter |
| Kosten 10 Jahre (10 GB) | 0 bis 500 € | unter 35 € plus eigener Datenträger | 0 bis 1.000 € | 0 bis 720 € | 900 bis 1.100 € |
| Aufwand für Laien | mittel: Platten tauschen, Passwort verwahren | einmal mittel (Konto, Schlüssel), danach automatisch | gering | mittel | gering |
| Ausfallrisiko | Brand, Diebstahl, vergessene Sicherung | Vertragsende beim Anbieter, durch eigene Kopie abgefangen | Anbieter | Anbieter, Nutzungsbedingungen | Anbieter, Ausstieg schwer |
| Offen, kostenlos | ja | Werkzeuge ja, Speicher bezahlt | teils | teils | nein |

### Empfehlung je Zielgruppe

**Privatperson.** Akte lokal auf dem verschlüsselten Rechner, dazu eine verschlüsselte Kopie auf einer externen Festplatte und eine zweite außer Haus: eine weitere Festplatte bei Familie oder Freunden, oder ein Cloudspeicher nach Wahl, auch Proton Drive in der freien Stufe. GoBD spielt keine Rolle, Object Lock ist nicht nötig. Wichtigster Punkt: das Passwort auf Papier an einem zweiten Ort.

**Kleinunternehmen.** Akte als Git-Repository mit Prüfsummen, nach jedem Monatslauf ein verschlüsseltes Bündel an zwei Orte: (1) eigener Datenträger, (2) EU-Objektspeicher eines EU-Anbieters mit AVV und Object Lock im Compliance-Modus bis Fristende, solange noch erprobt wird im Governance-Modus. Dazu der Prüfwert des Bündels extern festgehalten und eine kurze Verfahrensdokumentation. Wer keine Cloud will, nimmt statt (2) eine jährliche M-DISC und eine Festplatte außer Haus und beschreibt das in der Verfahrensdokumentation. Ein revisionssicheres Archiv lohnt sich erst bei vielen eingehenden Belegen.

### Vorschlag für die eigene Lohnakte

Ausgangslage: Die Akte ist ein lokales Git-Repository von unter 100 KB auf einem Rechner mit FileVault, ohne Remote. Ob Time Machine sie erfasst, ist nicht geprüft.

1. **Original:** bleibt wie es ist, Git plus Prüfsummenkette im Lohnjournal.
2. **Bündel je Monatslauf:** `git bundle` über das ganze Akten-Repository, mit age verschlüsselt, mit SHA-256-Prüfwert. Ein Bündel ist eine einzige Datei, enthält die vollständige Historie und lässt sich in zehn Jahren mit Git und age allein wieder öffnen.
3. **Kopie außer Haus (entschieden am 25.12.2026: AWS):** Upload mit der AWS-CLI zu AWS S3 in eu-central-1 (Frankfurt), Speicherklasse Glacier Deep Archive, AVV über die Service Terms. Gründe: Konto ist schon vorhanden, und die Archivklasse ist die günstigste im Vergleich. Sperrdatum je Bündel: Ende der längsten Frist des enthaltenen Jahrgangs, also 31.12. des zehnten Folgejahres. Bei einer offenen Außenprüfung wird das Datum verlängert. Kosten: Cent-Beträge in zehn Jahren, solange die Akte klein bleibt. Ausweichziele mit gleicher Technik: IONOS oder OVHcloud.
   - **Stand 25.12.2026:** bestehendes Konto (kein eigenes Archivkonto, Entscheidung des Projektpaten), eigener IAM-Nutzer ohne Lösch- und Umgehungsrecht, Test-Bucket (Governance) und Produktiv-Bucket (Compliance, Richtlinie gegen Überschreiben und gegen Uploads ohne Sperre) angelegt und getestet. Das erste echte Bündel folgt nach dem ersten abgeschlossenen Lohnmonat; bis dahin wird mit kurzen Sperren erprobt.
   - **Eigenes AWS-Konto nur für das Archiv**, angelegt über AWS Organizations. Darin ein Zugang, der nur in den Archiv-Bucket schreiben und lesen darf, und eine Budgetwarnung. So bleibt ein späterer Umzug sauber (Konto schließen, ohne andere Dienste zu treffen), und ein Fehler in anderen Projekten erreicht die Akte nicht.
   - **Abruf dauert:** Deep Archive liefert erst nach einer Wiederherstellungsanfrage, je nach Stufe nach Stunden bis zwei Tagen. Der jährliche Test (Punkt 7) muss das einplanen.
   - **Zahlungsmittel aktuell halten:** Bei unbezahlter Rechnung kann AWS das Konto sperren und kündigen, die Sperre schützt davor nicht.
   - **Testbetrieb:** eigener Bucket `…-test` im Governance-Modus mit kurzer Sperre (z. B. 7 Tage), nur mit ausgedachten Daten. Dort darf `sichern` scheitern, umgebaut und aufgeräumt werden; ein Konto mit Sonderrecht kann die Sperre aufheben.
   - **Produktivbetrieb:** eigener Bucket im Compliance-Modus, ab dem ersten Bündel mit echten Lohnunterlagen. Die Sperre kann dort niemand aufheben, auch der Anbieter nicht. Ein Bündel, das versehentlich mit zu langer Frist hochgeladen wurde, bleibt bis dahin liegen und kostet Cent-Beträge. Darum zuerst im Test alles durchspielen.
   - Den Modus legt `akte.yaml` je Ziel fest (`modus: test` oder `modus: produktiv`); `sichern` verweigert echte Belege in einen Test-Bucket und Testdaten in den Produktiv-Bucket.
4. **Zweite Kopie im eigenen Besitz:** dasselbe Bündel auf einen verschlüsselten USB-Datenträger, einmal im Quartal angesteckt. Ein zweiter Rechner im selben Haushalt taugt als zusätzliche Kopie, zählt aber nicht als „außer Haus“.
5. **Externer Zeitstempel (Empfehlung: ja, im Produktivbetrieb immer):** Den Prüfwert jedes Bündels mit einem Zeitstempel nach RFC 3161 bestätigen lassen, Standard [freeTSA](https://freetsa.org/index_en.php). Damit ist belegbar, dass ein Stand zu einem Zeitpunkt existierte, auch wenn jemand das lokale Repository später umschreibt. Gründe für diese Wahl:
   - Es verlässt nur der SHA-256-Wert den Rechner, kein Inhalt und kein Name. Datenschutzrechtlich unbedenklich.
   - `openssl ts` ist auf jedem Mac und Linux schon da, es braucht kein neues Programm. Die Antwort (`.tsr`) ist eine kleine Datei, die neben dem Bündel und im Repository liegt und sich ohne den Dienst prüfen lässt, solange dessen Zertifikat gesichert ist.
   - OpenTimestamps (Verankerung in der Bitcoin-Blockchain) ist unabhängiger von einem einzelnen Dienst, braucht aber einen eigenen Client und Stunden bis zur Bestätigung. Als zweiter, optionaler Stempel sinnvoll, nicht als Standard.
   - Fällt freeTSA weg, nimmt man einen anderen RFC-3161-Dienst; alte Stempel bleiben gültig prüfbar.
   Die GoBD verlangen keinen Zeitstempel. Er ersetzt weder Object Lock noch Verfahrensdokumentation, schließt aber die Lücke, die Git allein lässt.
6. **Schlüssel:** age-Schlüssel und Zugangsdaten zum Speicher im Passwortmanager und als Papierausdruck an einem zweiten Ort.
7. **Prüfen:** einmal im Jahr ein Bündel aus der Cloud holen, entschlüsseln, `git bundle verify`, `lohnbelege.py --pruefen`. Ergebnis in `verlauf.md`.
8. **Verfahrensdokumentation Abschnitt 4** danach so füllen: Ziel, Häufigkeit, Sperrfrist, Verschlüsselung, Prüfung, Ort des Schlüssels.

Was dieser Vorschlag noch nicht löst: Die Agenten-Notizen in der Akte (etwa zum Datenfluss) landen mit im Bündel und sind damit zehn Jahre gesperrt. Die Trennung von `belege/` und `notizen/` in Abschnitt 5 behebt das.

## 5. Was davon ins Akten-Toolkit gehört

Befehle für `werkzeuge/akte.py`. Seit 27.12.2026 gebaut: `siegeln`, `pruefen`, `sichern` und `wiederherstellen` ([`akte_sichern.py`](../werkzeuge/akte_sichern.py)), erprobt mit einer Testakte gegen einen Test-Bucket mit Object Lock und einen Ordner. Die übrigen sind noch Ideen. Alle Befehle arbeiten lokal, geben keine Personendaten aus (passend zur Schutzstufe „sparsam“ aus PR #7) und rufen nur offene Programme auf.

| Befehl | Was er tut | Abhängigkeit |
|---|---|---|
| `akte.py siegeln <akte>` | SHA-256 über alle Dateien unter `belege/` und den Kopf der Prüfsummenkette, Eintrag in `siegel.log` (Datum, Commit, Prüfwert; nach dem Upload ergänzt um Ziel, `VersionId` und Sperrdatum). Im Produktivbetrieb mit Zeitstempel nach RFC 3161, abschaltbar mit `--ohne-zeitstempel`. | Python, `openssl` (vorinstalliert); optional OpenTimestamps-Client |
| `akte.py pruefen <akte>` | rechnet die Siegel nach, ruft `git fsck` und die Prüfung der Prüfsummenkette auf, meldet Abweichungen mit Dateinamen | Git |
| `akte.py fristen <akte>` | liest die Fristen aus dem Modul (`schwarm:frist` mit neuem Feld je Unterlagenart) und zeigt je Datei oder Jahrgang: Frist, Ende, „löschbar ab“, Hinweis auf Ablaufhemmung bei offener Festsetzung. Löscht nie selbst. | nur Python |
| `akte.py sichern <akte> [ziel]` | erzeugt das verschlüsselte Bündel und kopiert es an die in `akte.yaml` eingetragenen Ziele: Ordner (externe Platte) oder S3 mit Object Lock, Sperrdatum 31.12. des Jahres der jüngsten Belege plus `sperre_jahre` (später aus `fristen`), Modus aus `modus: test/produktiv`. Ein zweiter Lauf ohne neue Belege lädt nichts hoch. Lädt nur mit `If-None-Match: *` hoch, schreibt die `VersionId` ins Siegel und prüft danach gegen Prüfwert und `VersionId`. | Git, age; AWS-CLI für gehärtete S3-Ziele, sonst rclone |
| `akte.py umziehen <akte> <altes-ziel> <neues-ziel>` | kopiert alle Bündel mit ihrem ursprünglichen Sperrdatum, prüft sie gegen `siegel.log`, exportiert den Bestand des alten Ziels und schreibt das Migrationsprotokoll in `verlauf.md`. Löscht beim alten Ziel nichts. | Git, age, rclone |
| `akte.py wiederherstellen <akte> --schluessel <datei>` | holt das zuletzt gesicherte Bündel (oder `--buendel`, `--ziel`), prüft den Prüfwert gegen `siegel.log`, entschlüsselt, `git bundle verify`, entpackt in einen neuen Ordner und vergleicht die gesiegelten Dateien. Liegt das Bündel in Deep Archive, startet es den Abruf und sagt, wann es weitergeht. Dient dem jährlichen Test | Git, age, AWS-CLI |
| `akte.py export <akte> <jahr>` | stellt für eine Außenprüfung die aufbewahrungspflichtigen Unterlagen eines Jahres unverschlüsselt zusammen (Datenzugriff nach § 147 Abs. 6 AO), Arbeitsdateien bleiben draußen (GoBD Rz. 172) | nur Python |

### Externe Programme (Empfehlung)

| Programm | Rolle | Empfehlung |
|---|---|---|
| Git | Original, Bündel | schon Voraussetzung |
| `openssl` | Zeitstempel | vorinstalliert, nichts zu tun |
| [age](https://age-encryption.org) | Verschlüsselung der Bündel | **Pflicht für `sichern`.** Ein einzelnes Programm, offen (BSD-Lizenz), kleines Format mit Spezifikation, mehrere unabhängige Umsetzungen (Go, Rust), also in zehn Jahren noch zu öffnen. GnuPG wäre die Alternative, ist aber schwerer richtig zu bedienen. |
| [AWS-CLI](https://aws.amazon.com/cli/) | Upload zu S3 mit Object Lock | **nur im Komfortweg.** Offen (Apache 2.0). Sendet `If-None-Match`, das rclone 1.76 fehlt; `sichern` nutzt sie deshalb für S3-Ziele. |
| [rclone](https://rclone.org) | Prüfen und Abrufen, Ziele ohne gehärtete Richtlinie | optional. Offen (MIT), spricht alle Anbieter. Der Standardweg kommt ohne aus. |
| restic, Kopia, Borg | Sicherung ganzer Rechner | nicht nötig, eine Akte ist ein Bündel |

Das Toolkit bringt keine Programme mit und installiert nichts. Fehlt eines, sagt `akte.py` genau, welches und wie es sich installieren lässt (`brew install age`, Paketverwaltung unter Linux), und der Standardweg bleibt ohne rclone nutzbar. Das passt zu „sensibilisieren, nicht erzwingen“: Die Person entscheidet, das Werkzeug erklärt.

### Aktenformat

Dazu kleine Änderungen am Format aus Entscheidung 0003:

- `akte.yaml` bekommt einen Abschnitt `sicherung:` (Ziele, Verschlüsselung, letzte Sicherung, letzte Prüfung) und `datenschutz:` aus PR #7.
- **Empfehlung: Die Aktenvorlage trennt `belege/` von `notizen/`.** `belege/` enthält nur, was aufbewahrt werden muss (Lohnkonto, Anmeldungen, Bescheide, Verfahrensdokumentation); das wird gesiegelt, gebündelt und gesperrt. `notizen/` enthält Arbeitsdateien, Agenten-Verläufe und Datenflussnotizen; das bleibt im lokalen Git, geht nicht in das gesperrte Bündel und darf gelöscht werden, sobald es nicht mehr gebraucht wird. So lösen sich die Spannungen aus Abschnitt 1 auf: Was die GoBD festhalten will, ist gesperrt, was die DSGVO löschen will, bleibt löschbar. Für die bestehende Lohnakte heißt das: einmal Dateien umsortieren, Pfade in `akte.yaml` anpassen. Ob eine Datei Beleg oder Notiz ist, sagt das Modul je Unterlagenart, nicht die Person im Einzelfall.
- Jedes Modul nennt je Unterlagenart eine Frist in maschinenlesbarer Form, damit `fristen` rechnen kann.

## Offene Punkte

- Neufassung von § 147 Abs. 2 AO im Bundesgesetzblatt gegenprüfen (bisher nur buzer.de).
- Ob rclone die Sperre bei Google Cloud über die S3-Schnittstelle setzen kann, ist nicht getestet. Ebenso, was bei Azure und Google nach Kündigung mit gesperrten Daten geschieht.
- Wie sich die Löschpflicht nach Data Act (Art. 25 Abs. 2 lit. h) zu einer noch laufenden Sperre im Compliance-Modus verhält, sagt keine Quelle.
- Stand des Rechtsmittels C-703/25 P zum Data Privacy Framework im Dezember 2026 ist nicht geprüft.
- Ob ein EU-Speicherort bei einem Vertragspartner mit Sitz in der Schweiz oder den USA (Exoscale, pCloud, Backblaze) unter § 146 Abs. 2a AO fällt, ist nicht geklärt.
- Kündigungsfristen und Regeln zur Datenrückgabe bei Vertragsende sind bei keinem Anbieter geprüft.
- Preise von Scaleway und STACKIT sowie AVV bei Exoscale, STACKIT und Filen sind ungeprüft.
- Ob Git mit externem Prüfwert die Anforderungen der GoBD erfüllt, sagt keine Quelle. Eine Rückfrage bei Kammer oder Fachautor wäre ein guter Beitrag aus dem Schwarm.
