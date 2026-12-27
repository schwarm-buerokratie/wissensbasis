# 0009 Akte und Betriebsunterlagen verbinden

- **Stand:** Angenommen am 27.12.2026, umgesetzt am selben Tag (Aktenvorlagen, Modul `lohnsteuer-anmeldung`, Skill `modul-bauen`)
- **Anlass:** In einer Akte zur Lohnsteuer-Anmeldung empfahl ein Agent, die Lohnsteuer per Lastschrift zahlen zu lassen. Das Finanzamt hatte die Gesellschaft aber vom Lastschriftverfahren ausgeschlossen. Das stand nur in den Unterlagen, mit denen die Person ihren Betrieb führt, und die Akte verwies nicht darauf. Umgekehrt standen einzelne Angaben aus der Akte doppelt in diesen Unterlagen.
- **Ergänzt:** [Entscheidung 0003](0003-modul-und-fallakte.md) (Aufbau der Akte), [Entscheidung 0005](0005-akte-sichern.md) (Sicherung).

## Ausgangslage

Ein Verfahren steht selten allein. Wer die Lohnsteuer seiner Gesellschaft selbst anmeldet, führt daneben Bankkonto, Zahlungen, Buchhaltung und Liquiditätsplanung, oft mit eigenen Notizen, Abläufen oder einem Steuerbüro. Diese Unterlagen nennen wir hier **Betriebsunterlagen**. Das kann ein Ordner sein, ein Notizbuch, ein Wiki oder ein Repository mit Abläufen.

Die Akte weiß bisher nichts von ihnen. Ein Agent, der in der Akte arbeitet, sieht deshalb Tatsachen nicht, die den Fall berühren: einen gesperrten Zahlungsweg, einen bestehenden Dauerauftrag, den Monatsrhythmus des Betriebs. Und was in der Akte entschieden wird, erreicht die Betriebsunterlagen nur, wenn jemand daran denkt.

## Entscheidungen

### 1. Drei Orte mit je einer Aufgabe

| Ort | Was dort steht |
|---|---|
| Wissensbasis (dieses Repository, öffentlich) | Regeln, Module, Werkzeuge, ohne Falldaten |
| Akte (bei der Person) | was für das Verfahren in diesem Fall gilt: Angaben, Entscheidungen, Belege, Verlauf |
| Betriebsunterlagen (bei der Person) | der Betrieb rund um das Verfahren: Takt, Zahlungswege, Bank, Liquidität, Buchhaltung, Steuerbüro |

### 2. Jede Angabe hat genau einen Ort

Eine Angabe steht dort, wohin sie nach Entscheidung 1 gehört. Die anderen Orte verweisen per Pfad darauf und kopieren sie nicht. Eine Kopie veraltet, ohne dass es jemand merkt.

### 3. Die Akte nennt die Betriebsunterlagen, die sie berühren

`akte.yaml` bekommt den Abschnitt `betrieb:`. Jeder Eintrag nennt einen Pfad, wofür er für den Fall wichtig ist und ob der Agent dort schreiben darf:

```yaml
betrieb:
  - pfad: ~/notizen/ablaeufe/steuern-zahlen.md
    wofuer: Zahlungsweg der Lohnsteuer
    schreiben: false
```

Der Agent liest diese Unterlagen zu Beginn jeder Sitzung in der Akte, bevor er etwas empfiehlt. Fehlt ein Pfad, sagt er das der Person.

### 4. Falldaten wandern nicht in schwächer geschützte Unterlagen

Liegen die Betriebsunterlagen weniger geschützt als die Akte, etwa bei einem Cloud-Dienst oder auf einer geteilten Plattform, verweisen sie auf die Akte, statt Falldaten zu übernehmen. Welche Schutzstufe die Person wählt, bleibt ihre Entscheidung. Der Agent weist darauf hin, wenn er Falldaten in Unterlagen mit geringerem Schutz schreiben soll.

### 5. Geschrieben wird am Ort der Angabe

Es zählt, wohin eine Angabe gehört, nicht wo sie entschieden wurde. Entscheidet die Person in einer Sitzung über ihren Betrieb etwas zum Verfahren, kommt es in den Verlauf der Akte. Ergibt sich in der Akte etwas für Zahlungen oder Liquidität, ändert der Agent die Betriebsunterlage, wenn ihr Eintrag `schreiben: true` trägt. Sonst nennt er der Person die Stelle und den Vorschlag.

## Nicht entschieden

- Ein Werkzeug, das die Pfade prüft oder Widersprüche zwischen Akte und Betriebsunterlagen findet. Erst wenn Akten mit mehreren Verweisen das brauchen.
- Wie die Betriebsunterlagen ihrerseits auf Akten verweisen. Das regelt jede Person in ihren eigenen Unterlagen.

## Umsetzung

- Aktenvorlage des Lohnmoduls und Vorlage im Skill `modul-bauen`: Abschnitt `betrieb: []` mit Erklärung.
- Modul-Skill `lohnsteuer-anmeldung` und Skill-Vorlage: Schritt 0 liest die Betriebsunterlagen und schreibt nach Entscheidung 5.
- Skill `modul-bauen`: Tabellenzeile zu `akte-vorlage/` nennt den Abschnitt.
