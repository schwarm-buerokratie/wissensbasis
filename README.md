# Wissensbasis der Schwarm-Bürokratie

Hier entsteht das Schwarmwissen über Verwaltungsvorgänge: je Vorgang ein Modul, das beschreibt, wer betroffen ist, was zusteht oder zu tun ist, welches Formular wo gilt und auf welcher Rechtsgrundlage. KI-Agenten lesen diese Module und begleiten damit Menschen und Unternehmen sicher durch Anträge und Meldungen. Der Agent erklärt, rechnet, prüft und füllt vor, die Person entscheidet und reicht selbst ein.

> **Stand:** Beta, Testversion 0.2.0. Stabil wird das Projekt mit der Version 1.0, geplant für November 2027. Eine Förderung beim Prototype Fund ist beantragt. Ein erstes Modul, die [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/), gibt es als Entwurf. Es ist vor der eigentlichen Planung entstanden, aus einem echten eigenen Fall: Die Lohnbuchhaltung der eigenen Firma sollte ohne Steuerbüro laufen. An ihm erproben wir Format, Prüfwerkzeuge und den Weg für Beiträge. Du kannst es mit deinem eigenen Agenten ausprobieren: [Installation](INSTALLATION.md). Was schon vor der Förderung entsteht und was erst die Förderung möglich macht, steht in der [Roadmap](ROADMAP.md#vor-der-förderung-und-mit-ihr).

## Womit du anfängst

| Du möchtest | Hier entlang |
|---|---|
| das Modul mit deinem Agenten ausprobieren | [Installation](INSTALLATION.md), dafür musst du nichts klonen |
| wissen, welches Sprachmodell sich eignet | [Welches Sprachmodell?](MODELLE.md) |
| wissen, ob das Modul zu dir passt | [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/), Abschnitt „Für wen“ |
| einen Fehler melden, einen Fall beisteuern oder mitbauen | [Mitmachen](CONTRIBUTING.md) |

Worum es im Ganzen geht, steht auf der [Projektseite](https://github.com/schwarm-buerokratie).

## Was hier entsteht

### Das Modulformat

Jeder Vorgang wird ein Modul aus Markdown-Dateien, versioniert in Git. Das Format ist offen und für Agenten gedacht, bleibt aber für Menschen lesbar:

- **Beschreibung** des Vorgangs in Klartext, mit Quellen und Rechtsgrundlagen.
- **Blöcke mit festem Schema** für Bedingungen, Fristen und Formularfelder. So lassen sich die Angaben maschinell prüfen.
- **Ein Skill**, der dem Agenten den Ablauf erklärt und die Grenzen nennt: was er vorbereiten darf, wo er auf eine Beratungsstelle verweist.
- **Testfälle** mit Musterhaushalten oder Musterbetrieben und dem erwarteten Ergebnis.

Einen ersten Entwurf des Formats gibt es ([Entscheidung 0001](entscheidungen/0001-modulformat-erster-entwurf.md)), dazu den Skill [`modul-bauen`](skills/modul-bauen/SKILL.md) für neue Module. Als stabile Fassung erscheint das Format im Juni 2027, wenn es auch an Anträgen mit Nachweisen und Formularen je Bundesland erprobt ist.

### Die ersten Vorgänge

Als Entwurf gibt es die [Lohnsteuer-Anmeldung](module/lohnsteuer-anmeldung/) für Geschäftsführer der eigenen GmbH oder UG. An ihr erproben wir Format und Werkzeuge. Geplant sind:

| Vorgang | Für wen | geplant |
|---|---|---|
| Elterngeld | Eltern | Juli 2027 |
| Wohngeld | Haushalte mit wenig Einkommen | September 2027 |
| Künstlersozialabgabe | Unternehmen, die Kunstschaffende beauftragen | Oktober 2027 |

Für die Berechnung binden wir [GETTSIM](https://github.com/iza-institute-of-labor-economics/gettsim) ein. Erste Tests: Ein Musterhaushalt beim Wohngeld stimmt auf den Euro mit dem Rechner des Bauministeriums überein, ein Musterfall beim Elterngeld bis auf wenige Cent mit der gesetzlichen Formel.

### Wie das Wissen gepflegt wird

Wissen über Vorgänge veraltet, sobald niemand es pflegt. Stolpersteine, Fehler und echte Fälle bereitet der Skill `schwarm` schon heute als Meldung vor, abschicken musst du sie selbst. Außerdem sind diese Wege geplant:

- Nach einem abgeschlossenen Antrag kann der Agent einen Erfahrungsbericht ohne Personendaten einreichen, nur mit Zustimmung der Person.
- Tests und ein Prüf-Agent prüfen Beiträge vor, Patinnen und Paten eines Vorgangs geben sie frei.
- Wächter melden, wenn sich Gesetze oder Formulare ändern.

## Was wir zusagen und was nicht

Die Schwarm-Bürokratie stellt allgemeine Informationen, Quellen und Berechnungstools bereit. Sie ist weder Rechts- noch Steuerberatung und prüft keinen Einzelfall. Du nutzt sie für deine eigenen Angelegenheiten, prüfst die Ergebnisse selbst und reichst selbst ein. Verantwortlich für eine Einreichung bist du. Bitte beschreib in Issues und Discussions keine persönlichen Fälle, wir beantworten sie nicht.

Wir sagen nicht zu, dass jede Regel richtig und aktuell ist. Welche Fälle ein Berechnungstool nicht richtig verarbeitet, steht in seiner Beschreibung unter „Programmumfang und Grenzen“.

**Gewährleistung und Haftung.** Wir stellen Software und Inhalte unentgeltlich bereit. Für Fehler haften wir nur, wenn wir sie vorsätzlich oder grob fahrlässig verursacht haben. Wegen Sach- und Rechtsmängeln haften wir nur, wenn wir sie arglistig verschwiegen haben. Unberührt bleibt die Haftung für Schäden an Leben, Körper und Gesundheit, nach dem Produkthaftungsgesetz und aus übernommenen Garantien. Diese Regelung geht für Nutzer, für die deutsches Recht gilt, den Ziffern 15 und 16 der AGPL-3.0 und Abschnitt 5 der CC BY 4.0 vor. Sie ist eine zusätzliche Bedingung nach Ziffer 7 a der AGPL-3.0.

<sub>Entwurf vom 25.12.2026, noch nicht anwaltlich geprüft. Hintergrund im [Konzept zu Open-Source-Werkzeugen und Haftung](konzepte/open-source-werkzeuge-und-haftung.md).</sub>

Wir sagen zu, dass jede Regel ihre Quelle in einer bestimmten Fassung nennt, dass Auslegungen und Vermutungen als solche gekennzeichnet sind, dass bekannte Lücken benannt werden und dass sich jede erzeugte Zahl bis zur Quelle zurückverfolgen lässt. Der Reifegrad zeigt, wie erprobt ein Modul ist. Wie das umgesetzt ist, steht in [Entscheidung 0006](entscheidungen/0006-herkunft-und-nachpruefbarkeit.md).

## Zum Weiterlesen

| Dokument | Inhalt |
|---|---|
| [MANIFEST.md](MANIFEST.md) | Warum wir das machen, wofür wir stehen, wie wir zusammenarbeiten |
| [VISION.md](VISION.md) | Wohin das Projekt in zehn Jahren führen soll und wer es dann trägt |
| [KONZEPT.md](KONZEPT.md) | Wie es funktioniert: Module, Reifegrade, Schnittstellen, Abgrenzung |
| [ROADMAP.md](ROADMAP.md) | Was wann entsteht |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Wie du mitmachen kannst, heute und später, und wie wir mit KI arbeiten |
| [MODULWEG.md](MODULWEG.md) | Wie ein Modul entsteht: Modulwünsche, Phasen, Rollen, Patenschaft und Fristen |

## Mitmachen

Noch ist vieles offen, und genau jetzt lassen sich Format und Vorgehen mitgestalten. Wie du beitragen kannst, steht in [CONTRIBUTING.md](CONTRIBUTING.md).

## Lizenzen

- Code in diesem Repository: [AGPL-3.0](LICENSE)
- Wissen und Inhalte (Modulbeschreibungen, Testfälle, Dokumentation): [CC BY 4.0](LICENSE-CONTENT.md)
