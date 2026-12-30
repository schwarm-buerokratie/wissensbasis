# 0013 Echte Fälle beisteuern

- **Stand:** Angenommen am 28.12.2026. Umsetzung (Ablaufwerkzeug, Fehler melden, `herkunft: verfremdet` in `pruefen.py`) folgt
- **Anlass:** Der Szenario-Katalog nach [0012](0012-szenarien.md) prüft Abläufe mit ausgedachten Werten. Er findet Lücken in Modul und Werkzeug, sagt aber nicht, ob unsere Auslegung der Praxis entspricht. Beträge lassen sich gegen die BMF-Testschnittstelle prüfen, Abläufe nicht: Welche Anmeldung eine Korrektur enthält oder wie ein Lohnprogramm eine Heirat im Juni abrechnet, zeigen nur echte Abrechnungen. Bisher ist genau ein echter Fall eingeflossen, der eigene Fall der Modulpatin, ein Jahr ohne Änderung ([abdeckung.md](../module/lohnsteuer-anmeldung/abdeckung.md)).
- **Ergänzt:** [0007](0007-abdeckung-aus-echten-faellen.md) (Abdeckung), [0012](0012-szenarien.md) (Szenarien), [Konzept: Validierung mit Altfällen](../konzepte/validierung-mit-altfaellen.md), [Konzept: Welche Daten sieht der Agent?](../konzepte/datenschutz-agent-und-akte.md).
- **Ersetzt:** den offenen Punkt „Beigesteuerte Rechenfälle mit echten Beträgen“ aus 0007.

## Ausgangslage

Es gibt Menschen, die ein Modul nicht selbst bauen, aber ihre alten Lohnabrechnungen nutzen würden, um es zu prüfen. Für sie fehlte ein beschriebener Weg: was ihr Agent liest, was er weitergibt und was das für sie bedeutet.

Zwei Grundsätze gelten dabei. Die Person entscheidet selbst, wie viel sie teilt, wir klären auf und erzwingen nichts ([Konzept Datenschutz](../konzepte/datenschutz-agent-und-akte.md), „sensibilisieren, nicht erzwingen“). Und es wird nur geteilt, was für den Zweck nötig ist (Art. 5 Abs. 1 Buchst. c DSGVO).

## Entscheidungen

### 1. Vier Stufen, die Person wählt

| Stufe | Die Person … | Was ins öffentliche Repository kommt |
|---|---|---|
| **0. Selbst prüfen, Fehler melden** | lässt die Werkzeuge lokal mit ihren echten Abrechnungen laufen | nichts. Bei einem Fehler ein Issue mit dem kleinsten Ausschnitt, der ihn zeigt, möglichst mit ausgedachten Werten (Abschnitt 3) |
| **1. Ergebnis zurück** | wie Stufe 0, meldet auch Bestätigungen | ein Block `schwarm:abdeckung` mit Merkmalen und Ergebnis, ohne Beträge (0007) |
| **2. Verfremdeter Ablauf** | lässt ihren Agenten aus ihren Abrechnungen ein Szenario bauen | ein `schwarm:szenario` mit dem echten Ablauf und ersetzten Werten, Beträge vom BMF (Abschnitt 4) |
| **3. Echte Werte** | stellt pseudonymisierte Abrechnungen zur Verfügung | nichts öffentlich. Nur in einem nicht öffentlichen Bereich, den es noch nicht gibt (Abschnitt 6) |

Stufe 0 ist der Standard, den der Agent zuerst anbietet. Sie braucht keine Datenweitergabe und deckt trotzdem echte Fälle ab. Höhere Stufen sind ein Angebot, kein Ziel.

### 2. Was im Repository nie steht

Auch in Stufe 2 nicht: Namen, Anschrift, Geburtsdatum, Steuer-ID, Sozialversicherungsnummer, Steuernummer, Name des Arbeitgebers, Steuerbüro oder Krankenkasse, genaue Tagesdaten und echte Beträge. Das entspricht [AGENTS.md](../AGENTS.md) und gilt unverändert.

### 3. Einen Fehler verkleinern und nachbauen (Stufe 0)

Findet die Prüfung eine Abweichung, geht der Agent so vor:

1. **Verkleinern.** Er streicht Monate, Ereignisse und Felder, solange die Abweichung bestehen bleibt. Übrig bleibt der kleinste Ausschnitt, oft ein Monat mit wenigen Feldern.
2. **Nachbauen.** Er ersetzt die verbliebenen echten Werte durch runde, ausgedachte und prüft lokal, ob die Abweichung bleibt. Wenn ja, geht nur der Nachbau ins Issue.
3. **Nur wenn der Fehler am echten Wert hängt**, etwa an einer Rundung bei genau diesem Betrag, fragt er die Person, ob sie genau diesen Ausschnitt teilt. Er zeigt ihr den Text vorher vollständig.

Als Fehler zählt auch eine Abweichung, die sich später als Fehler des Lohnprogramms oder der alten Eingaben herausstellt. Die Ursachen ordnet das [Konzept](../konzepte/validierung-mit-altfaellen.md), Abschnitt „Ursachen einer Abweichung“, ein.

### 4. Einen Ablauf verfremden (Stufe 2)

Aus den Abrechnungen baut der Agent zuerst lokal ein Szenario mit echten Werten in der Akte (`<akte>/szenarien/`). Es läuft dort gegen die Werkzeuge wie jedes andere. Für das Repository behält er die **Struktur** und ersetzt die **Werte**:

| bleibt echt | wird ersetzt |
|---|---|
| welche Ereignisse in welcher Reihenfolge | Gehalt, Beiträge, Tantieme: auf runde Werte in derselben Größenordnung |
| wann sie bekannt wurden, gemessen an Buchung, Anmeldung und Bescheinigung | Tagesdaten: nur Monat, Jahr verschoben, wenn das Jahr für den Ablauf keine Rolle spielt |
| in welcher Anmeldung das Lohnprogramm eine Differenz gemeldet hat, ob es berichtigt oder bei der nächsten Zahlung korrigiert hat | Bundesland: eines mit gleichem Kirchensteuersatz |
| Merkmale, soweit sie das Verhalten bestimmen (Steuerklasse, Kirche ja oder nein, Kinderfreibetrag ja oder nein, Versicherungsart) | Konfession: `ev` oder `rk` nach Wahl, wenn nur „Kirche ja“ zählt |

Die Beträge zu den ersetzten Werten fragt der Agent bei der BMF-Testschnittstelle ab, je neuer Eingabekombination einmal. So stimmen sie amtlich, obwohl kein echter Betrag im Szenario steht. Der Block trägt `ausgedacht: false` und `herkunft: verfremdet`, dazu `bestaetigt_durch` mit der id eines Abdeckungsblocks, falls die Person auch Stufe 1 wählt.

### 5. Aufklärung vor jeder Weitergabe

Bevor etwas das Gerät der Person verlässt, sagt der Agent ihr in eigenen Worten:

> Was du teilst, enthält keine Namen, Kennnummern oder echten Beträge. Dass dich jemand daraus wiedererkennt, ist sehr unwahrscheinlich. Das Restrisiko liegt bei Menschen, die schon etwas über dich wissen, und bei deinem GitHub-Namen, der neben einem Pull Request steht. Wenn du das vermeiden willst, reicht die Patin den Beitrag für dich ein. Ein Kirchensteuermerkmal sagt etwas über deine Religion. Es ist nur dabei, wenn es für den Fall zählt, und dann nur als „Kirche ja oder nein“. Was einmal im öffentlichen Repository steht, lässt sich nicht vollständig zurückholen.

Danach zeigt er den vollständigen Text, der eingereicht würde, und reicht erst nach ausdrücklicher Zustimmung ein. Die Zustimmung steht in der Akte und als `zugestimmt: true` im Block, wie in 0007 Abschnitt 3. Den Weg über die Patin beschreibt 0007 Abschnitt 4. Er gilt für alle Stufen.

### 6. Stufe 3 erst mit einem Träger

Echte, nur pseudonymisierte Werte bleiben personenbezogene Daten (Art. 4 Nr. 5 DSGVO). Das Kirchensteuermerkmal gehört zu den besonderen Kategorien nach Art. 9 DSGVO. Wer solche Daten sammelt, ist Verantwortlicher und braucht eine Einwilligung, die Art. 9 ausdrücklich nennt, eine Regel für Widerruf und Löschung und einen Speicherort mit Zugriffsschutz. Das kann das Projekt erst, wenn es eine Trägerschaft gibt. Bis dahin bietet der Agent Stufe 3 nicht an.

### 7. Neue Rolle: Testfall-Spenderin und Testfall-Spender

Wer echte Fälle beisteuert, ist eine eigene Rolle im Beitragsweg, neben Contributor, Testerin und Fachbegleitung. Sie braucht kein Fachwissen und keinen Code, nur alte Abrechnungen und einen Agenten. Beschrieben ist sie in [CONTRIBUTING.md](../CONTRIBUTING.md). Die erste Spenderin ist die Modulpatin selbst, mit dem Jahreswechsel 2025/2026 ihres Falls in Stufe 2.

## Folgen

- Das Ablaufwerkzeug aus 0012 muss auch Szenarien in der Akte laufen lassen und eine Abweichung verkleinern können.
- `werkzeuge/vorjahresprobe.py` und das Ablaufwerkzeug bekommen einen Schritt „Fehler melden“, der Abschnitt 3 und 5 umsetzt.
- `pruefen.py` erlaubt `ausgedacht: false` nur mit `herkunft: verfremdet` und prüft dann, dass keine Tagesdaten und keine Werte mit Cent-Beträgen im Block stehen.
- `abdeckung_merkmale` in `modul.yaml` bekommt Merkmale für die Art der Änderung und den Zeitpunkt der Kenntnis, damit eine Szenario-Klasse als „an einem echten Fall bestätigt“ gelten kann.

## Nachtrag: erster echter Fall (28.12.2026)

Aus den alten Verdienstabrechnungen der Modulpatin von 2021 bis 2026 hat der Agent zuerst eine Zeitleiste ohne Beträge gezogen: Gehaltsänderungen, Pausen, sonstige Bezüge und vier Rückrechnungen. Steuerklasse, Kinder und Konfession blieben über die ganzen Jahre gleich. Drei der Rückrechnungen senken die Lohnsteuer bei unverändertem Bruttolohn, das spricht für einen geänderten Programmablaufplan oder geänderte Vorsorgedaten. Die Sachbezugszeilen, die sich dabei mit änderten, waren Nettoabzüge und hatten keine Steuerwirkung.

Die jüngste Rückrechnung ist jetzt ein privates Szenario in der Akte (`<akte>/szenarien/`): Die Kanzlei hatte sechs Monate ohne PKV-Basisbeitrag gerechnet und sie in der siebten Abrechnung zurückgerechnet, nachdem der Beitrag in den ELStAM stand. Die Erstattung lief über die laufende Anmeldung, nicht über berichtigte Anmeldungen der Vormonate. Das entspricht der Regel `korrektur_naechste_lohnzahlung`. Die Werkzeuge treffen alle sieben Monate auf den Cent, die Lohnsteuer der ersten Buchung und die nach der Korrektur. Damit sind die Klassen `elstam_pkv`, `rueckwirkend_im_jahr`, `erstattung` und `pkv_fehlt_in_elstam` an einem echten Fall bestätigt.

Das Szenario trägt echte Werte und bleibt deshalb in der Akte. Der Agent hat sie per Skript aus den Abrechnungen in die Datei geschrieben, ohne sie zu lesen. Dafür kennt das Ablaufwerkzeug die Erwartung `lohnsteuer_je_monat`, deren Meldung nur Monate und relative Abweichungen nennt. Eine verfremdete Fassung fürs Repository folgt, wenn `pruefen.py` `herkunft: verfremdet` prüfen kann.

Das zweite echte Szenario ist die Rückrechnung vom August 2022 für Januar bis Juli. Die Vermutung aus der Zeitleiste hat sich bestätigt: Die Kanzlei hatte diese Monate nach dem ursprünglichen PAP 2022 gerechnet und mit der Augustabrechnung nach dem geänderten PAP des Steuerentlastungsgesetzes 2022 korrigiert. Lohnsteuer und Soli stimmen in allen sieben Monaten auf den Cent, alt wie neu. Weil das BMF alte Pläne nicht mehr anbietet, stammen beide Fassungen aus Kopien in öffentlichen Repositorien, je zwei unabhängige wurden verglichen ([werkzeuge/pap/](../werkzeuge/pap/README.md)). Das Ablaufwerkzeug spielt dafür den Schritt `neuer_pap` nach, für jedes Jahr mit mehr als einer hinterlegten Fassung. Ein ausgedachter Zwilling steht im Katalog (`pap-2022-rueckwirkend-im-jahr`). Ob die Differenz damals in der Augustanmeldung stand, zeigen die Unterlagen nicht, die Anmeldungen 2022 fehlen.

Das dritte ist die Rückrechnung vom April 2023 für Januar bis März. Die Kanzlei hatte nach dem ursprünglichen PAP 2023 gerechnet, der noch den alten Arbeitnehmer-Pauschbetrag von 1.200 € enthielt, und nach dem korrigierten PAP mit 1.230 € aus dem Jahressteuergesetz 2022 nachgerechnet. Auch hier stimmen Lohnsteuer und Soli auf den Cent. Damit sind alle drei Rückrechnungen mit geänderter Lohnsteuer aus den Jahren 2022 bis 2026 erklärt und laufen als Szenarien. Gemeinsam ist ihnen: Die Kanzlei korrigiert mit der nächsten Lohnzahlung, die schon nach den neuen Werten läuft. Ob die Differenz dabei in die laufende Anmeldung ging, ist nur für 2026 belegt.

Der Fall von 2026 steht verfremdet im Katalog (`pkv-nachgemeldet-rueckrechnung-2026`), mit Zustimmung der Patin nach Abschnitt 5. Gehalt und Beitrag sind nicht nur gerundet, sondern durch andere runde Werte ersetzt, weil die gerundeten noch nah an den echten lagen. Die erwarteten Beträge kommen von der BMF-Schnittstelle. `pruefen.py` lässt `ausgedacht: false` jetzt nur mit `herkunft: verfremdet` und `zugestimmt: true` zu und weist Tagesdaten, Cent-Beträge in den Schritten und ungerundete Geldwerte zurück. Erfahrung daraus: Runden allein reicht nicht immer, der Agent soll zeigen, wie nah die Werte am echten Fall liegen, und andere anbieten.

## Nachtrag: Beisteuern mit dem Skill (29.12.2026)

Der Skill `schwarm` bereitet ab 0.2.0 Stufe 1 (`melden ergebnis`) und Stufe 2 (`melden ablauf`) vor, prüft mit `werkzeuge/beitrag_pruefen.py` und öffnet ein ausgefülltes Formular. Absenden muss die Person. Zwei Punkte weichen von oben ab:

- **Beträge ergänzt das Projekt.** Nach Abschnitt 4 fragt der Agent der Person sie beim BMF ab. Im Skill lässt er sie weg, und Beträge mit Cent werden abgelehnt. So kann kein echtes Ergebnis hineingeraten, und die Person braucht das Ablaufwerkzeug nicht.
- **Ein Issue statt eines Pull Requests.** Dafür muss niemand klonen. Der GitHub-Name steht auch dort daneben.

Aus der Erfahrung mit dem ersten Fall prüft das Skript außerdem, ob ein ersetzter Betrag weniger als 5 % vom Wert desselben Felds in der Akte entfernt ist.

## Nachtrag: vorerst nur mit GitHub-Konto (30.12.2026)

Wer etwas beisteuert, braucht vorerst ein GitHub-Konto und reicht selbst ein. Der Weg über die Patin (Abschnitt 5 und [0007](0007-abdeckung-aus-echten-faellen.md) Abschnitt 4) ruht, weil es keine Kontaktadresse dafür gibt. Eine eigene E-Mail-Adresse folgt, wenn das Projekt gefördert wird oder deutlich wächst. Wer nicht mit dem GitHub-Namen neben dem Fall stehen will, teilt ihn bis dahin nicht.

## Nicht entschieden

- Ob ein verfremdetes Szenario ein ausgedachtes mit gleichen Klassen ersetzt oder daneben steht.
- Wer die Trägerschaft für Stufe 3 übernimmt.
