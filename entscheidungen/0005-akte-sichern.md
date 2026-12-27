# 0005 Fallakten sichern und siegeln

- **Stand:** Entwurf, 25.12.2026
- **Anlass:** Die Fallakte zur Lohnabrechnung der eigenen UG enthält aufbewahrungspflichtige Unterlagen. Abschnitt 4 der Verfahrensdokumentation („Sicherung“) war offen, die Vorlage empfahl einen Weg, der die GoBD nicht trägt.
- **Begründung und Recherche:** [Konzept: Fallakten DSGVO- und GoBD-konform speichern](../konzepte/akten-speichern-dsgvo-gobd.md), dort auch Quellen, Preise und der Praxistest.
- **Ergänzt:** [Entscheidung 0003](0003-modul-und-fallakte.md) (Aufbau der Akte).

## Ausgangslage

Entscheidung 0003 legt fest, wo die Akte liegt, aber nicht, wie sie gegen Verlust und unbemerkte Änderung geschützt wird. Für Privatpersonen zählt vor allem, dass nichts verloren geht. Für Unternehmen verlangen die GoBD zusätzlich, dass der ursprüngliche Inhalt feststellbar bleibt und Änderungen nicht unbemerkt möglich sind (§ 146 Abs. 4 AO, GoBD Rz. 108 bis 111). Die DSGVO will gleichzeitig, dass Arbeitsdaten gelöscht werden, sobald sie nicht mehr gebraucht werden.

## Entscheidungen

### 1. Immer zwei Wege

Jedes Modul, das aufbewahrungspflichtige Unterlagen erzeugt, beschreibt zwei Wege zur Sicherung:

| Weg | Was | Kosten |
|---|---|---|
| Standardweg | eigene Datenträger nach 3-2-1, eine Kopie außer Haus und nie gleichzeitig angeschlossen, optional einmal beschreibbare Scheibe (M-DISC) | offen und kostenlos, nur Hardware |
| Komfortweg | zusätzlich Objektspeicher mit Object Lock im Compliance-Modus, Standort Deutschland oder EU | Speicher nach Verbrauch, für eine kleine Akte Cent-Beträge |

Kein Modul kennt nur den Komfortweg. Die Werkzeuge sind in beiden Wegen dieselben, ein Wechsel ist jederzeit möglich. Object Lock ist keine Rechtspflicht, sondern der stärkste Nachweis, weil ein Dritter ihn garantiert.

### 2. Aufbewahren und Arbeiten sind getrennt

| Ordner | Inhalt | Behandlung |
|---|---|---|
| `belege/` und `verfahrensdokumentation.md` | was aufbewahrt werden muss: Journale, erzeugte Belege, Bescheide, Übertragungsprotokolle | gesiegelt, gebündelt, bis Fristende gesperrt |
| `angaben/`, `akte.yaml`, `verlauf.md` | Eingaben und Stand des Vorgangs | im Bündel, damit der Stand nachvollziehbar bleibt |
| `notizen/` | Arbeitsnotizen, Gesprächsverläufe mit Agenten, Datenflussnotizen | nicht im Git der Akte (`.gitignore`), nicht im Bündel, löschbar; gesichert nur über die normale Sicherung des Rechners |

Welche Unterlage in welchen Ordner gehört, legt das Modul je Unterlagenart fest, nicht die Person im Einzelfall. So ist gesperrt, was die GoBD festhalten wollen, und löschbar, was die DSGVO löschen will.

### 3. Siegel

Ein Siegel hält fest, welcher Stand zu welchem Zeitpunkt existierte. Es besteht aus:

- SHA-256 über jede Datei unter `belege/` und über `verfahrensdokumentation.md`, dazu der Kopf der Prüfsummenkette der Journale,
- dem Git-Commit der Akte,
- einem Zeitstempel nach RFC 3161 über den Prüfwert des Bündels (Standard: freeTSA; nur der Prüfwert verlässt den Rechner),
- nach jedem Upload: Ziel, `VersionId` und Sperrdatum.

Siegel stehen in `siegel.log` in der Akte und werden nur ergänzt. Geprüft wird immer gegen Prüfwert und `VersionId`, nie gegen einen Dateinamen allein, weil Objektspeicher trotz Sperre eine neue Version unter gleichem Namen annehmen.

### 4. Bündel

Gesichert wird ein Bündel je Lauf: `git bundle` über die Akte, mit [age](https://age-encryption.org) verschlüsselt, bevor es den Rechner verlässt. Ein Bündel ist eine Datei mit vollständiger Historie und lässt sich mit Git und age allein wieder öffnen. Der Schlüssel liegt nie beim Speicheranbieter. Gesperrt wird jedes Bündel bis zum Ende der längsten Frist seines Jahrgangs, bei offener Außenprüfung länger.

Für Objektspeicher gilt zusätzlich: Uploads nur mit `If-None-Match: *` und mit Compliance-Sperre. Eine Bucket-Richtlinie erzwingt beides.

### 5. Anlauftest statt Dauer-Testbetrieb

Wer einen Speicher neu einrichtet, prüft ihn einmal mit ausgedachten Daten und kurzer Sperre: Hochladen, Löschen und Verkürzen müssen scheitern, Rückholen und Entschlüsseln müssen gelingen. Danach wird produktiv gesichert. Ein dauerhafter Test-Speicher ist nicht nötig. Ändert sich das Verfahren grundlegend (neuer Anbieter, neues Werkzeug), wird der Anlauftest wiederholt. Ein etabliertes Modul soll ohne eigene Testphase funktionieren.

### 6. Abschnitt `sicherung:` in `akte.yaml`

```yaml
sicherung:
  weg: standard            # standard oder komfort
  ziele:
    - name: platte-a
      ordner: /Volumes/Archiv-A
      modus: produktiv
    - name: archiv         # nur im Komfortweg
      s3: <bucket>
      modus: produktiv     # oder test: Governance-Sperre für sperre_tage, nur Testakten
      profil: <aws-profil> # Zugangsdaten liegen im AWS-Profil, nicht hier
  verschluesselung: age
  empfaenger: age1…        # öffentlicher Schlüssel, der geheime nie in der Akte
  sperre_jahre: 10         # Sperre bis 31.12. des Jahres der jüngsten Belege plus sperre_jahre
  letzte_sicherung: null
  letzte_pruefung: null
```

Werkzeuge lesen und schreiben diesen Abschnitt. Zugangsdaten stehen nie in der Akte. Eine Akte mit ausgedachten Daten trägt `testakte: true`. In ein Ziel mit `modus: test` geht nur ein Akten-Repository, in dem jede Akte so markiert ist; in ein produktives Ziel nie eine Testakte. Weil das Bündel das ganze Git-Repository der Akte umfasst, prüft das Werkzeug alle Akten darin.

### 7. Werkzeuge

Die Befehle `akte.py siegeln`, `pruefen`, `sichern`, `wiederherstellen`, `umziehen`, `fristen` und `export` setzen diese Entscheidung um. Gebaut sind seit 27.12.2026 die ersten vier ([`werkzeuge/akte_sichern.py`](../werkzeuge/akte_sichern.py)), offen sind `umziehen`, `fristen` und `export`; ihre Aufgaben stehen im Konzept, Abschnitt 5. Externe Programme: Git, `openssl` (vorinstalliert), age; für Objektspeicher die AWS-CLI oder rclone. Das Toolkit installiert nichts selbst, es sagt, was fehlt.

## Offen

- Ob Git mit Siegel und Zeitstempel die Unveränderbarkeit nach GoBD trägt, sagt keine Quelle. Eine Rückfrage bei Kammer oder Fachautor fehlt.
- Wie Werkzeuge und Darstellung zusammenspielen, wenn eine Person nur mit einem Agenten arbeitet (Übersichten, Listen, Formulare ohne eigene Anwendung), wird eigens besprochen.
- Ein gemeinnütziger Speicherdienst als Komfortweg ist eine Idee für eine spätere Ausbaustufe (Konzept, Abschnitt 3).
