# 0003 Modul und Fallakte sind getrennt

- **Stand:** Entwurf, 24.12.2026
- **Anlass:** Beim Modul `lohnsteuer-anmeldung` lagen die echten Angaben des Modulpaten anfangs in einem anderen privaten Repository. Dass nichts davon ins öffentliche Repository kam, lag an Sorgfalt, nicht an der Struktur.

## Ausgangslage

Das Manifest sagt „Die Daten bleiben beim Menschen“, das Konzept kennt das Profil als Schema und einen Rückkanal ohne Personendaten. Offen war, wo der konkrete Vorgang einer Person liegt, wer ihn führt und wie eine Erkenntnis daraus ins Modul kommt.

## Entscheidungen

### 1. Zwei Orte

| | Modul | Fallakte |
|---|---|---|
| Inhalt | allgemeingültig: Fragen, Regeln, Rechner, Stolpersteine, ausgedachte Beispiele | ein konkreter Fall: Angaben, Bescheide, erzeugte Belege, Protokolle, Verlauf |
| Ort | öffentliches Repository `wissensbasis` | bei der Person, nie im öffentlichen Repository |
| Wer schreibt | Patin und Contributors per Pull Request | die Person und ihr Agent |

### 2. Die Fallakte wird zu Beginn angelegt

Bevor ein Agent die erste Frage eines Moduls stellt, klärt er mit der Person, wo die Fallakte liegt, und legt sie an:

```bash
uv run werkzeuge/akte.py ort                          # wo liegen die Akten?
uv run werkzeuge/akte.py liste                        # welche gibt es schon?
uv run werkzeuge/akte.py neu <modul-id> <kurzname>    # neue Akte am Aktenort
```

Der Aktenort ist frei wählbar. Das Werkzeug nimmt den ersten Treffer:

1. die Umgebungsvariable `SCHWARM_AKTEN`,
2. die Datei `~/.config/schwarm-buerokratie/akten` mit einer Zeile Pfad, geschrieben von `akte.py ort <ordner>`,
3. sonst den Ordner `akten/` neben dem Repository.

Empfohlen ist der Standard neben dem Repository: selber Arbeitsbereich, aber außerhalb jedes öffentlichen Repositorys. Wer will, macht daraus ein eigenes Git-Repository, lokal oder privat gehostet, oder legt die Akten ganz woanders ab, etwa in einem bestehenden privaten Repository. Einen Ort innerhalb dieses Repositorys lehnt das Werkzeug ab. Grund: `.gitignore` sperrt `akten/` zwar, aber ein `git clean -xdf` löscht gesperrte Ordner mit, und `git add -f` umgeht die Sperre. Die Sperre bleibt trotzdem stehen, als zweite Sicherung.

### 3. Das Modul legt fest, wie die Akte aussieht

Jedes Modul bringt unter `akte-vorlage/` eine Vorlage mit. Mindestens:

| Datei | Inhalt |
|---|---|
| `akte.yaml` | Modul, Stand des Moduls (Commit), angelegt am, Status, nächste Frist |
| `verlauf.md` | was wann getan, eingereicht und beantwortet wurde |
| `angaben/` | Eingabedateien für Regeln und Rechner |
| `belege/` | erzeugte Belege, Bescheide, Übertragungsprotokolle |

Werkzeuge lesen aus der Akte und schreiben in die Akte, nie ins Repository.

### 4. Rückfluss nur verallgemeinert

Eine Erkenntnis aus einer Akte kommt als Stolperstein, Regel, Quelle oder ausgedachter Testfall ins Modul. Vorher werden Namen, Orte, Daten, Kennnummern und Beträge entfernt, gerundet oder erfunden, so dass niemand erkennbar ist. Fallbeispiele zum Verstehen sind erlaubt, wenn sie diese Bedingung erfüllen. Testfälle und Rechenfälle tragen `ausgedacht: true`.

### 5. Technische Sicherung

`werkzeuge/pruefen.py` sucht in jedem Modul nach Mustern, die nach echten Personendaten aussehen: Steuer-Identifikationsnummer, IBAN, Steuernummer, Versicherungsnummer. Platzhalter aus Nullen sind erlaubt. Testfälle ohne `ausgedacht: true` gelten als Fehler.

## Offen

- Eine gemeinsame Vorlage für das Profil (Person, Unternehmen), das mehrere Akten nutzen, entsteht mit dem zweiten Modul.
- Ob der Musterscan auch in einer GitHub Action vor jedem Merge läuft, klären wir, sobald es Pull Requests von außen gibt.
