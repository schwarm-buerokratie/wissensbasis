# Lohnsteuer-Anmeldung für den eigenen Geschäftsführer

*Reifegrad 1, Entwurf. Regeln mit Testfällen und ein Berechnungstool nach dem amtlichen Programmablaufplan sind da, an einem echten Jahresverlauf 2026 einer Kanzlei-Abrechnung auf den Cent nachgeprüft. Reifegrad 2 ist erreicht, sobald die erste echte Anmeldung damit vorbereitet ist (geplant für den Anmeldezeitraum Januar 2027). Ohne Fachbegleitung. Keine Steuerberatung.*

Modulpate: [@jakobwowy](https://github.com/jakobwowy) · Diskussion und Fortschritt: [Discussion #2](https://github.com/schwarm-buerokratie/wissensbasis/discussions/2)

## Worum es geht

Eine GmbH oder UG zahlt ihrem Geschäftsführer ein Gehalt. Davon muss sie Lohnsteuer einbehalten und regelmäßig beim Finanzamt anmelden. Viele Gesellschaften lassen das ein Steuerbüro machen, obwohl die Abrechnung jeden Monat gleich aussieht.

Ist der Geschäftsführer zugleich beherrschender Gesellschafter und die einzige Person mit Lohn, bleibt nur die Lohnsteuer übrig. Die Sozialversicherung fällt weg, und alles geht kostenlos über Mein ELSTER. Diesen Fall deckt das Modul ab, ohne Steuerbüro und ohne kostenpflichtiges Lohnprogramm.

## Für wen

- Du hältst mindestens 50 % der Anteile oder hast eine echte Sperrminorität.
- Außer dir bekommt niemand Lohn von der Gesellschaft.
- Du bekommst ein festes Gehalt, ohne Dienstwagen oder Pensionszusage. Eine Tantieme laut Vertrag rechnet das Modul mit.

Passt etwas davon nicht, sagt dir das Modul das gleich am Anfang.

## Was das Modul tut

1. Es prüft, ob dein Fall passt ([fragen.md](fragen.md), [regeln.md](regeln.md)).
2. Es klärt, was du vorab in ELSTER brauchst: Organisationszertifikat und ELStAM-Abruf.
3. Es rechnet Lohnsteuer, Soli und Kirchensteuer mit dem amtlichen Programmablaufplan aus ([rechner.md](rechner.md)).
4. Es sagt dir, welche Beträge in welche Felder der Lohnsteuer-Anmeldung gehören.
5. Du überträgst die Werte selbst in Mein ELSTER und schickst ab.

Dazu gehören die [Fristen und Nachweise](fristen-nachweise.md), die [Stolpersteine](stolpersteine.md) beim Wechsel vom Steuerbüro und die [Lücken](luecken.md), also was das Modul nicht oder noch nicht geprüft abdeckt.

## Empfohlener Einstieg

Wie du das Modul mit deinem Agenten benutzt, steht in der [Installation](https://github.com/schwarm-buerokratie/wissensbasis/blob/main/INSTALLATION.md). Einen ausgedachten Fall zum Ausprobieren findest du dort auch.

Vor dem Wechsel das Vorjahr nachrechnen (Vorjahresprobe): Die Werte des Berechnungstools neben die Abrechnungen und Anmeldungen des Steuerbüros legen. So siehst du, ob das Modul deinen Fall richtig rechnet und ob es Besonderheiten gibt, die es noch nicht kennt. Stimmt alles oder ist jede Abweichung erklärt, die nächste Anmeldung selbst abgeben und das Lohnmandat danach kündigen.
