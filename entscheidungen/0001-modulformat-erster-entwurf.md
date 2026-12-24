# 0001 Modulformat, erster Entwurf

- **Status:** Entwurf, wird am ersten Modul (Steckersolargerät) erprobt
- **Datum:** 2026-12-24

## Ausgangslage

KONZEPT.md beschreibt, was ein Modul enthalten soll, aber noch nicht, wie die Dateien aussehen. Das erste Modul soll das Format so weit festlegen, dass weitere Module ihm folgen können und ein Werkzeug die Angaben prüfen kann. Gewählt wurde das Steckersolargerät, weil es klein ist und trotzdem fast alle Bausteine braucht: Ausschlussfragen, Regeln mit Grenzwerten, eine Frist, Nachweise, Varianten je Ort und Inhalte, die sich bald ändern.

## Entscheidungen

### 1. Ein Modul ist ein Ordner unter `module/<id>/`

| Datei | Inhalt |
|---|---|
| `modul.yaml` | Steckbrief: Titel, Art, Zielgruppe, Geltungsbereich, Reifegrad, Stand, Modulpatin (`patin`, GitHub-Name), Fachbegleitung (`fachbegleitung`, Liste), Link zur Discussion, Varianten, was Wächter beobachten sollen |
| `README.md` | Überblick in einfacher Sprache, für Menschen |
| `fragen.md` | Ausschlussfragen und Fragen an die Person, je Frage ein Feld |
| `regeln.md` | Regeln, die aus den Antworten Ergebnisse ableiten |
| `fristen-nachweise.md` | Fristen und Nachweise |
| `quellen.md` | Rechtsgrundlagen und Belege mit Fassung und Abrufdatum |
| `stolpersteine.md` | Erfahrungen und typische Fehler |
| `varianten/<ort>.md` | was je Land oder Kommune anders ist, etwa ein Förderprogramm |
| `SKILL.md` | Anleitung für den Agenten: Ablauf und Grenzen |
| `testfaelle/*.yaml` | Musterfälle mit erwartetem Ergebnis |
| `akte-vorlage/` | Aufbau der Fallakte, die bei der Person liegt ([Entscheidung 0003](0003-modul-und-fallakte.md)) |

Fließtext und Schema stehen in denselben Markdown-Dateien. Menschen lesen das Ganze, das Werkzeug liest nur die Schema-Blöcke.

### 2. Schema-Blöcke sind YAML-Codeblöcke mit Kennung

````markdown
```yaml schwarm:frage
id: modulleistung_wp
...
```
````

Die Kennung nach `yaml` heißt `schwarm:<typ>`. GitHub zeigt den Block weiter als YAML an. Typen im ersten Entwurf: `frage`, `regel`, `frist`, `nachweis`, `quelle`, `variante`.

### 3. Regeln sind deklarativ, ohne ausführbaren Code

Eine Regel hat eine `id`, eine Bedingung unter `wenn` und eine `quelle`. Bedingungen sind Vergleiche in der Form `feld operator wert` (`<=`, `>=`, `<`, `>`, `==`, `!=`, `in`), verknüpft mit `alle` (und) und `eine` (oder). Ein Feld kann eine Frage oder eine andere Regel sein. Ergebnis ist immer ja oder nein. Hinweise für den Agenten hängen am Ergebnis (`wenn_ja`, `wenn_nein`).

Damit lässt sich jede Regel prüfen, ohne dass ein Modul Code mitbringt. Rechnungen, die über Vergleiche hinausgehen (Elterngeld, Wohngeld), gehören in den Kern und werden dort an GETTSIM angebunden. Das regelt eine spätere Entscheidung.

### 4. Testfälle sind YAML-Dateien

Ein Testfall nennt Angaben und erwartete Regelergebnisse. `werkzeuge/pruefen.py` wertet alle Regeln eines Moduls für jeden Testfall aus und vergleicht. Ein Modul gilt nur als gültig, wenn alle Testfälle laufen und jede Regel eine vorhandene Quelle nennt.

### 5. Zeitabhängiges steht mit Datum im Modul

Förderprogramme öffnen, schließen und werden ausgesetzt. Jede Variante trägt deshalb `status` und `stand`, und `modul.yaml` listet unter `beobachten`, welche Seiten ein Wächter prüfen soll. Ein Agent nennt den Stand, wenn er eine Auskunft daraus gibt.

## Offen

- Gemeinsame Bausteine (Profil, Begriffe): Das erste Modul definiert seine Felder selbst. Beim zweiten Modul zeigt sich, welche Felder in ein gemeinsames Profil wandern (Wohnverhältnis, Gemeinde).
- Formularzuordnung: Das Steckersolargerät hat kein amtliches PDF, sondern Online-Masken (Marktstammdatenregister, Amt24 Leipzig). Wie Felder einem Formular zugeordnet werden, klärt ein Modul mit PDF-Formular.
- Gültigkeitszeiträume einzelner Regeln (Gesetzesänderung zum Stichtag) sind noch nicht abgebildet.
