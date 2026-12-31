# Wie ein Modul entsteht

*Vom Wunsch bis zum erprobten Modul: wer was tut, wer entscheidet und was passiert, wenn es stockt. Stand: Entwurf, Dezember 2026. Die Regeln zu Fristen und paralleler Arbeit sind vorläufig und werden nach den ersten Fällen überprüft.*

> **Erste Patenschaften bis Juni 2027.** Modulformat und Regeln für das gemeinsame Bauen sind noch Entwurf, veröffentlicht werden sie im Juni 2027 (zur Beta bis Version 1.0 siehe [Roadmap](ROADMAP.md)). Bis dahin nehmen wir nur wenige Patenschaften an, in enger Absprache mit Jakob Wowy. Wer jetzt ein Modul übernimmt, baut mit, während sich das Format noch ändert, zieht Änderungen im eigenen Modul nach und meldet zurück, wo Format und Skill nicht passen. Interesse an einer Patenschaft oder an Mitarbeit kannst du jederzeit unter einem Modulwunsch eintragen.

Forken und für dich entwickeln darfst du jederzeit, dafür brauchst du niemanden zu fragen. Dieses Dokument beschreibt den gemeinsamen Weg im Hauptrepository: Wir stimmen ab, welche Module entstehen, wer sie verantwortet und wie andere mitmachen.

## Die Modul-Landkarte

Welche Vorgänge ein Modul bekommen sollen, sammeln wir in den [Discussions](../../discussions) unter **Modulwünsche**. Einen Wunsch eintragen kann jede Person, auch wer selbst nichts bauen will.

- **Hochvoten** heißt: Ich würde das Modul nutzen.
- **Kommentieren** mit „würde testen“ oder „würde mitbauen“ heißt: Meldet euch bei mir, wenn es so weit ist. Wer kommentiert, bekommt Benachrichtigungen aus dem Thread. Ein Vote allein reicht dafür nicht.

Stimmen sind ein Signal, keine Entscheidung. Das Kernteam priorisiert danach, ist aber nicht daran gebunden. Bedarf aus Beratungsstellen, die selten auf GitHub sind, trägt das Kernteam selbst ein. Später erzeugt ein Skript aus den Discussions eine Übersicht im Repository mit Schritt, Patin, Reifegrad und Stimmen.

## Vier Schritte

| Schritt | Was passiert | Wer verantwortet | Wo |
|---|---|---|---|
| 1 Wunsch | Jemand schlägt einen Vorgang vor. Andere voten hoch und diskutieren: Worum geht es, was ist wichtig, wo liegen die Schwierigkeiten? | niemand, jede Person kann wünschen und mitreden | Discussion „Modulwünsche“ |
| 2 Konzept | Wer Patin werden will, arbeitet ein Konzept aus und bewirbt sich damit: Zuschnitt (welche Fälle, welche Grenzen), Quellen, Zeitplan. Die Diskussion aus dem Wunsch fließt ein. Das Kernteam nimmt an und weist die Patenschaft zu, stellt zurück oder lehnt ab, mit Begründung | die künftige Patin, Annahme durch das Kernteam | Datei in [`konzepte/`](konzepte/), Diskussion im Thread des Wunsches |
| 3 Bau | Umsetzung in Pull Requests nach dem Skill [`modul-bauen`](skills/modul-bauen/SKILL.md), automatische Prüfungen, Freigabe | die Patin | Repository |
| 4 Veröffentlicht | Ab hier zeigt der [Reifegrad](KONZEPT.md#reifegrade), wie belastbar das Modul ist | die Patin | Repository |

Solange sich niemand bewirbt, bleibt der Vorgang ein Wunsch, und viele Stimmen zeigen, dass eine Patin gesucht wird. Wird ein Konzept zurückgestellt oder abgelehnt, bleibt der Wunsch offen. Bewerben sich zwei Personen für dasselbe Modul, sprechen sie sich ab, die andere arbeitet als Contributor mit. Einigen sie sich nicht, entscheidet das Kernteam.

Solange das Kernteam klein ist, koordiniert der Initiator Jakob Wowy: Er nimmt Konzepte an, weist Patenschaften zu und entscheidet in Streitfällen.

Formularvarianten, Stolpersteine und Testfälle zu bestehenden Modulen brauchen kein Konzept.

## Rollen

| Rolle | Wie viele | Aufgabe |
|---|---|---|
| **Modulpatin oder Modulpate** | genau eine Person je Modul, immer ein Mensch | baut das Modul entlang eines echten Vorgangs auf, am besten des eigenen, plant die Meilensteine, gibt Änderungen frei, steht in den `CODEOWNERS`, reagiert auf Gesetzes- und Formularänderungen |
| **Bereichspatin oder Bereichspate** | optional, eine Person je Bereich | betreut in einem Modul den Ordner für ein weiteres Rechtsgebiet, etwa die Sozialabgaben im Lohnmodul, mit denselben Pflichten wie die Patin, beschränkt auf diesen Ordner |
| **Contributor** | beliebig viele | arbeiten in Absprache mit der Patin mit, etwa an einer Formularvariante, einem Bundesland oder einer Fallkonstellation |
| **Testerinnen und Tester** | beliebig viele | gehen ihren eigenen Vorgang mit dem Modul durch und melden, wo es hakt |
| **Fachbegleiterin oder Fachbegleiter** | optional, auch mehrere | Personen aus Beratungsstellen, Verbänden oder Verwaltung. Die Patin kann sich mit Fachfragen an sie wenden, sie bewerten das Modul gemeinsam mit ihr. Sie arbeiten nicht im Repository. Eine Organisation wird bei der Person genannt, ist aber selbst keine Rolle |
| **Interessierte** | beliebig viele | würden das Modul nutzen, werden benachrichtigt, wenn es etwas zu testen gibt. Oft stecken sie gerade selbst im Vorgang und sind damit die nächsten Testerinnen |
| **Kernteam** | | priorisiert, nimmt Konzepte an, weist Patenschaften zu und entscheidet, wenn sich Beteiligte nicht einigen |

Fachbegleitung ist erwünscht, aber gerade am Anfang mit wenigen Kontakten in Beratung und Verwaltung keine Voraussetzung. Ein Modul mit Fachbegleitung trägt das Kennzeichen **„fachlich begleitet“**, und Agenten sagen den Menschen, ob es das trägt.

## Was die Patenschaft verlangt

Eine Patenschaft ist eine Zusage. Viele warten auf das Modul, deshalb gehören Pflichten dazu:

1. **Zeitplan.** Schon im Konzept legt die Patin grobe Meilensteine fest, gern mit ihrem Agenten. Sie folgen den Schritten des Vorgangs, die [KONZEPT.md](KONZEPT.md#was-ein-modul-dem-agenten-gibt) beschreibt (passt der Fall, Angaben sammeln, Belege, Prüfen, Vorausfüllen, Übergeben), und dem eigenen Antrag: „Antrag bis März fällig, bis dahin muss das Vorausfüllen stehen.“ Der Zeitplan steht im Konzept und wird dort fortgeschrieben.
2. **Lebenszeichen.** Ein kurzes Update im Thread bei jedem Meilenstein, spätestens alle 30 Tage. Ein Satz reicht.
3. **Antworten.** Auf Pull Requests von Contributoren innerhalb von etwa zwei Wochen reagieren.
4. **Abgeben.** Wer nicht mehr kann, sagt es, damit jemand anderes übernimmt.

Einen Meilenstein zu verschieben ist in Ordnung, es braucht nur einen Satz dazu.

## Wenn nichts passiert

- Ist ein Meilenstein überschritten oder gab es 30 Tage kein Update, fragt ein Bot im Thread nach.
- Gibt es 60 Tage kein Lebenszeichen, wird das Modul wieder frei. Die Interessierten werden benachrichtigt. Was gebaut ist, bleibt erhalten und kann übernommen werden.
- Warten auf einen Bescheid ist kein Stillstand. Steht im Zeitplan „Bescheid etwa im Mai erwartet“, greift die Frist erst, wenn auch dieser Termin ohne Lebenszeichen verstreicht.

Für veröffentlichte Module gilt zusätzlich die Regel für [verwaiste Module](KONZEPT.md#pflege-die-eigentliche-aufgabe): Reagiert niemand auf eine Gesetzes- oder Formularänderung, bekommt das Modul den Hinweis „ohne Pflege“.

## Parallel arbeiten

**Mehrere Menschen im selben Modul.** Lange Vorgänge profitieren davon, dass mehrere ihren eigenen Antrag mit dem Modul stellen, etwa in verschiedenen Bundesländern oder mit verschiedenen Fallkonstellationen. Sie stimmen sich im Thread ab und lernen voneinander, besonders von denen, die schon weiter sind. Die Patin führt das zusammen und entscheidet, was ins Modul kommt.

**Eigene Umsetzungen im Fork.** Wer ein Modul anders oder schneller bauen will, kann das jederzeit im eigenen Fork tun. Bitte schreib es in den Thread, damit Interessierte deine Arbeit finden. Im Hauptrepository gibt es je Modul eine Umsetzung:

- **Die Patin ist weg** (60 Tage ohne Lebenszeichen): Eine parallele Umsetzung kann übernehmen, ihre Autorin wird neue Patin. Das bestätigt das Kernteam.
- **Die Patin ist aktiv, aber langsamer:** Wer weiter ist, bietet seine Arbeit an. Die Patin führt sie zusammen, übernimmt sie oder holt die Person als Contributor dazu. Einigen sich beide nicht, entscheidet das Kernteam. Maßstab ist, was den Menschen hilft, die das Modul nutzen, nicht wer zuerst da war.

Später kann das Verzeichnis auch auf Module in fremden Repositories zeigen, gekennzeichnet als ungeprüft.

## Wann ein Modul fertig ist

Veröffentlicht werden kann ein Modul, bevor ein Vorgang ganz durchlaufen ist. Der Reifegrad zeigt den Stand. **Erprobt** ist es erst, wenn mindestens ein Vorgang vollständig damit durchlaufen ist, bis zum Bescheid oder bei Meldungen bis zur Bestätigung, und die Erfahrungen eingearbeitet sind.

## Testen mit dem eigenen Vorgang

Testerinnen und Tester arbeiten mit ihren echten Angaben, genau das macht sie wertvoll. Ins Repository und in Discussions gehören trotzdem keine Personendaten: Rückmeldungen beschreiben, wo es hakte, nicht wer betroffen ist. Testfälle sind ausgedacht oder so abgewandelt, dass niemand erkennbar ist.

Die echten Angaben gehören in die eigene Fallakte, die der Agent zu Beginn des Vorgangs anlegt (`werkzeuge/akte.py`, [Entscheidung 0003](entscheidungen/0003-modul-und-fallakte.md)). Was sich daraus für alle lohnt, kommt verallgemeinert ins Modul: als Stolperstein, Regel, Quelle oder ausgedachter Testfall mit `ausgedacht: true`. Das Prüfskript schlägt an, wenn etwas nach einer echten Steuer-ID, IBAN, Steuer- oder Versicherungsnummer aussieht.

## Module erweitern und Patenschaft abgeben

Ein Modul deckt ein Rechtsgebiet ab, etwa die Lohnsteuer. Wie jemand beschäftigt ist oder in welcher Lage er steckt, ist eine Fallkonstellation darin. Jede Regel steht in dem Modul, zu dessen Rechtsgebiet ihre Rechtsgrundlage gehört, andere Module verweisen darauf ([Entscheidung 0004](entscheidungen/0004-rechtsgebiet-und-patenschaft.md)).

| Erweiterung | Weg |
|---|---|
| neuer Fall im selben Rechtsgebiet | Contributor, die Patin gibt frei |
| neues Rechtsgebiet im selben Vorgang | Bereichspatenschaft für einen eigenen Ordner im Modul |
| der Bereich lebt eigenständig | eigenes Modul, die Bereichspatin wird Patin |

Eine Änderung, die mehrere Module oder ein gemeinsames Werkzeug berührt, braucht die Freigabe aller betroffenen Patinnen. Aufgeteilt wird erst, wenn eine zweite Person mit einem echten Vorgang dazukommt, nicht vorab.

Wer die Patenschaft abgeben will, schlägt eine Nachfolge vor. Das Kernteam stimmt zu, eine kurze Übergabenotiz im Konzept hält offene Punkte, Fristen und den Stand der Testfälle fest, und `patin` in `modul.yaml` sowie `CODEOWNERS` werden im selben Pull Request umgestellt. Wer abgibt, kann als Contributor bleiben.

## Wie diese Regeln weiterentwickelt werden

Fristen und parallele Arbeit probieren wir mit den ersten Modulen aus. Was sich ändert, halten wir wie andere Entscheidungen schriftlich mit Begründung fest.
