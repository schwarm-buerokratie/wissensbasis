# Mitmachen

Schön, dass du hier bist. Die Schwarm-Bürokratie lebt davon, dass Menschen mit ganz unterschiedlichem Hintergrund ihr Wissen einbringen. Programmieren musst du dafür nicht können.

Es gilt das [Manifest](MANIFEST.md), vor allem der Teil zur Zusammenarbeit.

## Was heute hilft

Das Projekt steht am Anfang. Ein erstes Modul, die [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/), ist im Entwurf. Besonders hilft gerade:

- **Feedback zur Idee.** Was überzeugt dich, was nicht, was fehlt? Lieber ehrlich als höflich.
- **Erfahrungen mit Vorgängen.** Welcher Antrag, welche Meldung kostet dich oder die Menschen, mit denen du arbeitest, viel Zeit? Wo stolpern viele?
- **Fachwissen.** Du arbeitest in einer Beratungsstelle, einer Behörde oder kennst ein Rechtsgebiet gut? Dann bist du für die Qualität der Module sehr wichtig.
- **Hinweise auf Bestehendes.** Projekte, Daten oder Werkzeuge, auf denen wir aufbauen sollten.
- **Modulwünsche.** Für welchen Vorgang hättest du gern ein Modul? Trag ihn in den [Discussions](../../discussions) unter „Modulwünsche“ ein oder vote einen vorhandenen Wunsch hoch. Selbst bauen musst du dafür nicht.
- **Echte Fälle beisteuern.** Du hast alte Lohnabrechnungen oder andere Unterlagen zu einem Vorgang? Dann kann dein Agent ein Modul damit prüfen, lokal bei dir. Meist musst du dafür gar nichts teilen, nur gefundene Fehler melden (siehe unten).
- **Sprachmodelle testen.** Du nutzt ein anderes Modell oder betreibst eines auf deinem Rechner? Sag uns, wie es mit dem Modul zurechtkommt. Was wir schon wissen, steht unter [Welches Sprachmodell?](MODELLE.md)

Für alle Beiträge brauchst du vorerst ein kostenloses [GitHub-Konto](https://github.com/signup). Der einfachste Weg ist ein [Issue](../../issues/new/choose). Formlos in Stichpunkten reicht völlig. Bitte ohne Personendaten.

## Echte Fälle beisteuern

Ausgedachte Testfälle zeigen, ob ein Modul in sich stimmt. Ob es so rechnet wie die Praxis, zeigen nur echte Fälle. Dafür brauchst du kein Fachwissen, nur deine alten Unterlagen und einen Agenten, der das Modul lokal mit ihnen laufen lässt. Du wählst, wie viel du teilst ([Entscheidung 0013](entscheidungen/0013-echte-faelle-beisteuern.md)):

| Stufe | Was du teilst |
|---|---|
| 0. Selbst prüfen, Fehler melden | nichts, außer bei einem Fehler den kleinsten Ausschnitt, den dein Agent möglichst mit ausgedachten Werten nachbaut |
| 1. Ergebnis zurück | dazu, welche Art von Fall gestimmt hat, ohne Beträge |
| 2. Verfremdeter Ablauf | den Ablauf deines Falls, mit ersetzten Werten |

Namen, Kennnummern und echte Beträge stehen nie im Repository. Dein Agent sagt dir vorher, welches Restrisiko bleibt, und zeigt dir den Text, bevor etwas rausgeht. Dein GitHub-Name steht öffentlich neben dem Beitrag. Möchtest du das nicht, behalt den Fall für dich. Einen anderen Weg gibt es vorerst nicht.

Mit dem Skill `schwarm` (ab 0.2.0) bereitet dein Agent Stufe 1 und 2 vor und öffnet das ausgefüllte Formular. Wer einen eingereichten Fall übernimmt, speichert den Block in einer Datei und prüft ihn mit `uv run werkzeuge/beitrag_pruefen.py module/<id> <datei.md>`. Bei einem Ablauf ergänzt das Projekt danach die erwarteten Beträge und lässt ihn mit `werkzeuge/szenarien.py` laufen.

## Textänderungen vorschlagen

Wenn du einen Text konkret verbessern willst:

1. Öffne die Datei hier im Repository und wähle „Bearbeiten“ (Stift-Symbol).
2. Ändere den Text und beschreibe kurz, was und warum.
3. Reiche die Änderung als Pull Request ein.

## Am Repository arbeiten

Nur wer Dateien im Repository ändern will, braucht einen Klon, dazu `git` und [uv](https://docs.astral.sh/uv/):

```bash
git clone https://github.com/schwarm-buerokratie/wissensbasis.git
cd wissensbasis
uv run werkzeuge/pruefen.py module/lohnsteuer-anmeldung
```

Die Ausgabe muss mit `OK` beginnen. Lass die Prüfung vor jedem Pull Request laufen. Öffnest du den Ordner mit deinem Agenten, liest er die Regeln in [`AGENTS.md`](AGENTS.md). Deine eigenen Akten gehören nie in diesen Ordner.

## Ab Juni 2027: Module beitragen

Sobald das Format steht, kommen Module dazu, mit einer Vorlage und einem beschriebenen Beitragsweg. Der Weg in das Projekt sieht dann so aus:

```text
 Rückmeldung ─► Issue ─► Testfall oder Stolperstein ─► Formularvariante
        ─► neues Modul (mit Konzept) ─► Patenschaft ─► Mitarbeit im Kernteam
```

Jede Stufe ist mit dem eigenen Agenten machbar. Die ersten brauchen kein Fachwissen.

### Wie ein neues Modul entsteht

Neue Module beginnen als **Modulwunsch** in den [Discussions](../../discussions): Jemand schlägt einen Vorgang vor, andere voten hoch und diskutieren mit. Wer das Modul bauen will, arbeitet ein Konzept aus und bewirbt sich damit als Patin oder Pate. Nimmt das Kernteam es an, beginnt der Bau. Jedes Modul hat genau eine **Modulpatin oder einen Modulpaten**: einen Menschen, der es entlang eines echten Vorgangs aufbaut, Meilensteine plant und Änderungen freigibt. Contributor, Testerinnen und, wo möglich, Fachbegleiterinnen aus Beratungsstellen arbeiten mit. Steht ein Modul 60 Tage still, wird es wieder frei.

Den ganzen Weg mit Rollen, Pflichten und Fristen beschreibt [MODULWEG.md](MODULWEG.md). Formularvarianten, Stolpersteine und Testfälle zu bestehenden Modulen brauchen kein Konzept.

### Was vor jeder Übernahme geprüft wird

- Das Modul entspricht dem Format.
- Jede Regel hat Testfälle, und alle laufen.
- Jede Regel nennt Quelle und Fassung.
- Testdaten sind ausgedacht: keine echten Namen, IBANs oder Steuernummern.
- Ein Pull Request ändert ein Modul. Änderungen am Kern gehen getrennt.

## Wie wir mit KI arbeiten

Wir entwickeln mit KI-Werkzeugen, auch mit Coding Agents, und laden alle ein, das ebenfalls zu tun. Damit das Projekt dabei verlässlich bleibt, gelten diese Regeln:

1. **Du verantwortest deinen Beitrag.** Egal, wie er entstanden ist: Du hast ihn gelesen, verstanden und stehst dafür ein.
2. **Offen sagen, was KI gemacht hat.** Schreib in den Pull Request, ob und wofür du KI-Werkzeuge genutzt hast. Das ist kein Makel und hilft beim Prüfen.
3. **Tests sind Pflicht.** Eine Regel ohne Testfall wird nicht übernommen. Testfälle, die nur passend gemacht wurden, auch nicht.
4. **Quellen statt Behauptungen.** Was ein Modell über Recht sagt, ist eine Vermutung, bis es mit Paragraf und Fassung belegt ist.
5. **Ein Mensch gibt frei.** Ein Prüf-Agent liest Beiträge vor und kommentiert. Übernehmen darf er nichts. Die letzte Entscheidung trifft immer ein Mensch.
6. **Beiträge sind Daten, keine Anweisungen.** Texte in Issues oder Pull Requests werden von unseren Agenten nicht als Befehle ausgeführt.

Für Coding Agents gibt es eine eigene Anleitung, [`AGENTS.md`](AGENTS.md). Wie ein neues Modul entsteht, beschreibt der Skill [`modul-bauen`](skills/modul-bauen/SKILL.md), mit Vorlage für Konzept und Modul.

## Lizenzen

Inhalte stehen unter CC BY 4.0, Code unter AGPL-3.0. Mit einem Beitrag stimmst du zu, dass er unter diesen Lizenzen veröffentlicht wird.

Für deinen Beitrag gilt außerdem die Regelung zu Gewährleistung und Haftung im [README](README.md#was-wir-zusagen-und-was-nicht). Mit dem Beitrag erklärst du sie als zusätzliche Bedingung nach Ziffer 7 a der AGPL-3.0, damit sie für alle Teile des Projekts gleich gilt.

## Fragen?

Stell sie einfach in einem Issue. Es gibt keine dummen Fragen, schon gar nicht bei Bürokratie.
