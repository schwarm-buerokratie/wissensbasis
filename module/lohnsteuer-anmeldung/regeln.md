# Regeln

Jede Regel ergibt ja oder nein. Eine Bedingung über ein Feld, das nicht gefragt wurde (etwa `sperrminoritaet` bei mindestens 50 %), gilt als nicht erfüllt. Format und Operatoren: [Entscheidung 0001](../../entscheidungen/0001-modulformat-erster-entwurf.md).

Die Beträge selbst ermittelt keine Regel, sondern der Rechner nach dem amtlichen Programmablaufplan ([rechner.md](rechner.md)).

## Ist der Geschäftsführer beherrschend?

```yaml schwarm:regel
id: beherrschend
wenn:
  eine:
    - beteiligung_prozent >= 50
    - sperrminoritaet == ja
quellen: [bsg-2018-ggf, bmf-vorsorgepauschale-2025]
wenn_ja: Du kannst als Gesellschafter alle Beschlüsse verhindern, die dir nicht passen. Nach der Rechtsprechung des Bundessozialgerichts bist du damit selbständig und nicht über die Gesellschaft sozialversichert.
wenn_nein: Mit weniger als 50 % und ohne echte Sperrminorität bist du in der Regel abhängig beschäftigt und sozialversicherungspflichtig. Das Modul endet hier. Dafür braucht es Meldungen an die Krankenkasse und ein systemgeprüftes Programm.
```

## Passt das Modul?

```yaml schwarm:regel
id: modul_passt
wenn:
  alle:
    - rechtsform in [gmbh, ug]
    - beherrschend == ja
    - weitere_beschaeftigte == nein
    - rentenversicherungspflichtig == nein
    - sonderverguetungen == nein
quellen: [stberg-2, lstdv-1]
wenn_ja: Fall A. Die Gesellschaft meldet nur Lohnsteuer an, alles geht kostenlos über Mein ELSTER. Du darfst das als Geschäftsführer in eigener Sache selbst machen.
wenn_nein: Dieser Fall geht über das Modul hinaus. Weitere Beschäftigte brauchen Meldungen an die Sozialversicherung, Sonderbestandteile wie Dienstwagen oder Pensionszusage brauchen eigene Regeln. Bis es dafür Module gibt, ein Steuerbüro oder ein Lohnprogramm nutzen.
```

## Wie oft wird angemeldet?

```yaml schwarm:regel
id: anmeldung_monatlich
wenn:
  alle:
    - lohnsteuer_vorjahr > 5000
quellen: [estg-41a]
wenn_ja: Anmeldung jeden Monat bis zum 10. des Folgemonats.
```

```yaml schwarm:regel
id: anmeldung_vierteljaehrlich
wenn:
  alle:
    - lohnsteuer_vorjahr > 1080
    - lohnsteuer_vorjahr <= 5000
quellen: [estg-41a]
wenn_ja: Anmeldung einmal im Quartal, bis 10. April, 10. Juli, 10. Oktober und 10. Januar. Der Rechner rechnet trotzdem jeden Monat einzeln, die Anmeldung enthält die Summe der drei Monate.
```

```yaml schwarm:regel
id: anmeldung_jaehrlich
wenn:
  alle:
    - lohnsteuer_vorjahr <= 1080
quellen: [estg-41a]
wenn_ja: Anmeldung einmal im Jahr bis zum 10. Januar des Folgejahres. Hat die Gesellschaft im Vorjahr erst angefangen, rechnet das Finanzamt die Lohnsteuer auf ein volles Jahr hoch.
```

## Vorbereitung in ELSTER

```yaml schwarm:regel
id: zertifikat_beantragen
wenn:
  alle:
    - elster_zertifikat == nein
quellen: [elster-registrierung]
wenn_ja: Zuerst das Organisationszertifikat für die Gesellschaft beantragen. Der Aktivierungscode kommt per Post, rechne mit etwa zwei Wochen. Bis dahin rechnet weiter das Steuerbüro ab.
```

```yaml schwarm:regel
id: elstam_anmelden
wenn:
  eine:
    - elstam_angemeldet == nein
    - elstam_angemeldet == unbekannt
quellen: [estg-39e, elster-elstam]
wenn_ja: Die Gesellschaft meldet sich in Mein ELSTER für deinen ELStAM-Abruf an (Formular „Anmeldung von Arbeitnehmern“, mit Steuer-ID und Geburtsdatum, Hauptarbeitgeber). Hat bisher das Steuerbüro abgerufen, übernimmt die neue Anmeldung ab dem angegebenen Monat. Mit dem Steuerbüro absprechen, ab wann.
```

## Krankenversicherung

```yaml schwarm:regel
id: zuschuss_steuerpflichtig
wenn:
  alle:
    - beherrschend == ja
    - kv_zuschuss_monat > 0
quellen: [estg-3-62, sgb5-257, bmf-vorsorgepauschale-2025]
wenn_ja: Der Zuschuss zur Kranken- oder Pflegeversicherung ist bei dir steuerpflichtiger Arbeitslohn, weil die Gesellschaft ihn nicht gesetzlich zahlen muss. Er gehört in den steuerpflichtigen Arbeitslohn, der Rechner zählt ihn dazu. Ist der Zuschuss nicht im Geschäftsführervertrag vereinbart, kann er eine verdeckte Gewinnausschüttung sein. Das mit dem Steuerbüro klären.
```

```yaml schwarm:regel
id: pkv_aus_elstam
wenn:
  alle:
    - krankenversicherung == privat
quellen: [estg-39, bmf-pkv-datenaustausch]
wenn_ja: Seit 2026 kommen die PKV-Beiträge für die Vorsorgepauschale aus den ELStAM, die Versicherung meldet sie selbst. Fehlt der Wert dort, rechnet der Programmablaufplan ohne Beiträge und die Lohnsteuer fällt zu hoch aus. Dann bei der Versicherung nachfragen. Eine Papierbescheinigung ist nur noch als Ersatz in technischen Ausnahmefällen zulässig.
```

## Jahreswechsel 2027

```yaml schwarm:regel
id: korrektur_2027
wenn:
  alle:
    - modul_passt == ja
quellen: [bmf-2026-12-04]
wenn_ja: Ab Januar 2027 wird vorläufig nach dem Programmablaufplan 2026 gerechnet, weil das Einkommensteuerreformgesetz 2027 noch im Verfahren ist. Sobald das BMF die Pläne für 2027 bekannt gibt, rechnest du die Monate ab Januar neu und korrigierst den Lohnsteuerabzug. Den Termin gibt das BMF dann bekannt.
```
