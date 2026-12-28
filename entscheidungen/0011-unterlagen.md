# 0011 Unterlagen: was der Agent braucht und woher es kommt

- **Stand:** Angenommen am 28.12.2026, umgesetzt am selben Tag (Blocktyp `schwarm:unterlage`, `pruefen.py`, Modul `lohnsteuer-anmeldung`, Skill `modul-bauen`)
- **Anlass:** Mit [Entscheidung 0010](0010-angaben-mit-gueltigkeit.md) laufen Routinemonate mechanisch. Kritisch sind die Monate, in denen sich etwas ändert, und fast jede Änderung kommt mit einer Unterlage: ein Nachtrag zum Vertrag, ein ELStAM-Abruf, ein festgestellter Jahresabschluss. Welche Unterlagen das sind, stand bisher nur im Kopf der Person und verstreut im Verlauf einer Akte. Der Agent konnte deshalb nicht von sich aus danach fragen.
- **Ergänzt:** [0001](0001-modulformat-erster-entwurf.md) (Blocktypen), [0006](0006-herkunft-und-nachpruefbarkeit.md) (Herkunft), [0009](0009-akte-und-betrieb.md) (Betriebsunterlagen).

## Ausgangslage

Ein Modul kennt Fragen (was die Person beantwortet) und Nachweise (was aufzubewahren ist). Es fehlte, was **hereinkommen** muss, damit der Agent rechnen und Änderungen erkennen kann. Nachweise und Unterlagen überschneiden sich, etwa beim Vertrag oder den ELStAM, sind aber nicht dasselbe: Ein Kontoauszug mit dem Zahltag ist eine Unterlage, aber kein eigener Nachweis des Moduls. Das Übertragungsprotokoll ist ein Nachweis, das der Agent nicht zum Rechnen braucht, wohl aber zum Abschluss.

Unterlagen kommen auf verschiedenen Wegen: Manche hat nur die Person, manche lassen sich mit ihrem Zugang abrufen, manche sind frei zugänglich. Der Weg ist dabei oft austauschbar. Was ein Agent über ein Portal abrufen könnte, kann die Person auch herunterladen und übergeben.

## Entscheidungen

### 1. Neuer Blocktyp `schwarm:unterlage` in `unterlagen.md`

```yaml schwarm:unterlage
id: jahresabschluss
was: Festgestellter Jahresabschluss mit Feststellungsbeschluss
gilt_fuer: ggf
wofuer: [sonstiger_bezug, fall.tantieme]
zufuehrung: person
wege: [Kopie von der Person, Steuerbüro]
takt: jaehrlich
wann: sobald der Abschluss festgestellt ist
nachweis: <id aus fristen-nachweise.md, optional>
luecke: <id aus luecken.md, wenn das Modul den Fall nicht rechnet, optional>
herkunft: erfahrung
erfahrung: Für die Tantieme zählt das Datum der Feststellung. Das Unternehmensregister nennt es nicht.
```

| Feld | Pflicht | Werte |
|---|---|---|
| `id`, `was` | ja | |
| `gilt_fuer` | ja | Personenkreis, den das Modul unterscheidet. Im Lohnmodul `alle`, `ggf` (beherrschender Gesellschafter-Geschäftsführer) oder `beschaeftigte` (andere Arbeitnehmer) |
| `wofuer` | nein | Liste der Felder oder Schritte, die aus der Unterlage kommen |
| `zufuehrung` | ja | `person` (liegt nur bei der Person), `abruf_persoenlich` (mit ihrem eigenen Zugang abrufbar), `abruf_offen` (frei zugänglich) |
| `wege` | nein | wie die Unterlage kommen kann, der Reihe nach |
| `takt` | ja | `einmalig`, `monatlich`, `jaehrlich`, `anlass` |
| `wann` | nein | woran man merkt, dass sie fällig ist |
| `faellig_monat` | nein | bei `takt: jaehrlich` der Monat (1 bis 12), in dem die Änderungsanzeige daran erinnert. Nur für Unterlagen, ohne die ein bestimmter Monat nicht abgerechnet werden kann, sonst bringt die Person sie (Abschnitt 5) |
| `nur_wenn` | nein | Bedingung über Felder des Falls, wie bei Fragen. Trifft sie nicht zu, erinnert die Anzeige nicht |
| `nachweis`, `luecke`, `quellen` | nein | Verweise, die `pruefen.py` auflöst |
| `herkunft` | Hinweis, wenn sie fehlt | `erfahrung` (aus einem echten Fall, verallgemeinert) oder `recherche` (allgemein bekannt, an keinem Fall erprobt) |
| `erfahrung` | nein | was sich im Fall gezeigt hat, ohne Daten der Person |

### 2. Erfahrung gehört ins Modul, verallgemeinert

Die Unterlagenliste ist der Ort für das, was wir in echten Fällen gelernt haben: welche Unterlage man leicht vergisst, wo ein Wert wirklich steht, welche Quelle für einen Zweck nicht taugt. Es gilt dieselbe Regel wie für Stolpersteine ([0003](0003-modul-und-fallakte.md) Abschnitt 4): keine Namen, Beträge oder Daten der Person, nur die verallgemeinerte Erkenntnis. `herkunft` zeigt, ob ein Eintrag erprobt ist. Der Agent sagt das, wenn er sich auf einen Eintrag mit `recherche` stützt.

### 3. Allgemein formuliert, auch über das Modul hinaus

Unterlagen werden für den Vorgang allgemein beschrieben, nicht nur für den Fall, den das Modul heute rechnet. Im Lohnmodul stehen deshalb auch Unterlagen für andere Beschäftigte (`gilt_fuer: beschaeftigte`) und für Fälle, die das Modul ausschließt. Sie tragen `luecke` mit der passenden Lücke. So fragt der Agent auch danach, und die Grenze des Moduls fällt früh auf statt erst beim Rechnen. Kommt ein Modul für Beschäftigte, übernimmt es diese Einträge. Ob sie dann an einen gemeinsamen Ort wandern, entscheiden wir mit diesem Modul (siehe 0001 und 0003, gemeinsame Bausteine).

### 4. Die Unterlage zählt, nicht der Weg

Ob eine Unterlage per Download, Portal, Brief oder über einen Zugang des Agenten kommt, entscheidet die Person. Ein Abruf durch den Agenten ist eine Bequemlichkeit, keine Voraussetzung. Er braucht die Zustimmung der Person und ihren Zugang, und ein Modul darf nie davon abhängen. In der Akte landet die Unterlage unter `belege/unterlagen/`. Der Stand oder der Verlauf, der sich auf sie stützt, nennt sie im `beleg`.

Was eine Behörde frei veröffentlicht (Programmablaufplan, Gesetze, Grenzwerte), ist eine Quelle des Moduls und steht in `quellen.md` und unter `beobachten` in `modul.yaml`. Als `schwarm:unterlage` erscheint es nur, wenn es den einzelnen Fall betrifft, etwa die Gesellschafterliste im Handelsregister.

### 5. Die Person bringt, das Werkzeug sichert nur ab, wo Vergessen teuer wird

Zu Beginn fragt der Agent nach allen Unterlagen mit `einmalig` und `anlass`, die für die Person gelten, und sagt zu jeder, wofür er sie braucht. Er vereinbart einmal, dass die Person Unterlagen mit `anlass` und `jaehrlich` bringt, sobald sie da sind. Vor jedem Monat fragt er nur nach denen mit `monatlich`, weil der Monat ohne sie nicht gebucht werden kann. Fehlt etwas, notiert er es im Verlauf. Das steht im `SKILL.md` des Moduls.

Monatliche Erinnerungen an seltene Unterlagen gibt es nicht. Wer jeden Monat dieselbe Erinnerung sieht, überliest die eine, auf die es ankommt (Nachtrag vom 28.12.2026, nach einer ersten Fassung, die jeden Monat nach dem Jahresabschluss fragte). Abgesichert wird nur, wo Vergessen teuer wird, und dann an einem Zeitpunkt, der sich aus dem Recht ergibt: Im Lohnmodul hält die Änderungsanzeige im Dezember an, wenn der Vertrag eine Tantieme vorsieht und keine Feststellung des Vorjahres eingetragen ist, weil eine kleine Gesellschaft bis Ende November feststellen muss (§ 42a Abs. 2 GmbHG). Ist die Feststellung eingetragen, prüft das Werkzeug den Fälligkeitsmonat gegen die Buchungen.

## Nicht entschieden

- Ein Werkzeug, das prüft, ob eine fällige Unterlage in der Akte schon liegt. Heute nennt die Änderungsanzeige (`lohnangaben.py --aenderungen`) die fälligen, ob sie da sind, klärt der Agent mit der Person.
- Abrufe über persönliche Zugänge (Bank, Mein ELSTER, Portale) als Werkzeuge. Erst wenn ein Modul es wirklich braucht, und nur mit Zustimmung der Person.

## Umsetzung

- `pruefen.py` kennt `schwarm:unterlage`, prüft die Werte von `gilt_fuer`, `zufuehrung`, `takt` und `herkunft` sowie die Verweise. Außerdem meldet es jetzt jede Datei, in der mehr Blöcke beginnen als gelesen werden. Dabei fiel ein fehlender Codezaun in `fristen-nachweise.md` auf, durch den der Nachweis `geschaeftsfuehrervertrag` nie gelesen wurde.
- Modul `lohnsteuer-anmeldung`: `unterlagen.md` mit 20 Unterlagen, davon 11 aus dem Fall des Modulpaten verallgemeinert, `SKILL.md` Schritte 3 und 4, Hinweis in `akte-vorlage/belege/README.md`.
- Skill `modul-bauen`: Tabellenzeile und Vorlage `unterlagen.md`. Die Vorlage für Fragen trägt `ebene` aus 0010.
