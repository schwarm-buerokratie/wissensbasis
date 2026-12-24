# Fristen und Nachweise

## Fristen

```yaml schwarm:frist
id: mastr_eintrag
was: Eintrag im Marktstammdatenregister
dauer: 1 Monat
ab: inbetriebnahme_datum
quellen: [mastrv-5]
folge: Wer nicht oder zu spät einträgt, verstößt gegen die Registrierungspflicht. Bei Steckersolargeräten ohne Vergütung hat das bisher kaum praktische Folgen, nachholen sollte man es trotzdem.
```

```yaml schwarm:frist
id: leipzig_antrag
was: Antrag auf Leipziger Förderung für das Folgejahr
stichtag: 30.09.
quellen: [leipzig-richtlinie]
folge: Spätere Anträge nur, wenn Mittel übrig sind.
variante: leipzig
```

```yaml schwarm:frist
id: leipzig_verwendungsnachweis
was: Verwendungsnachweis an die Stadt Leipzig
dauer: 6 Monate
ab: Bescheid
quellen: [leipzig-richtlinie]
folge: Ohne Nachweis fordert die Stadt die Förderung zurück.
variante: leipzig
```

## Nachweise

```yaml schwarm:nachweis
id: datenblatt
was: Datenblatt oder Typenschild von Modulen und Wechselrichter
wofuer: Leistungswerte für die Ausschlussfragen und den Eintrag im Marktstammdatenregister
```

```yaml schwarm:nachweis
id: zaehlernummer
was: Nummer des Stromzählers
wofuer: Eintrag im Marktstammdatenregister
wo_zu_finden: auf dem Zähler selbst und auf der Stromrechnung
```

```yaml schwarm:nachweis
id: erlaubnis
was: schriftliche Erlaubnis des Vermieters oder Beschluss der Eigentümergemeinschaft
wofuer: Montage, in Leipzig auch Förderantrag
nur_wenn: erlaubnis_noetig == ja
```

```yaml schwarm:nachweis
id: leipzig_pass_kopie
was: Kopie des gültigen Leipzig-Passes
wofuer: Förderantrag Leipzig
variante: leipzig
```

```yaml schwarm:nachweis
id: leipzig_belege
was: Foto der montierten Anlage, Rechnung im Original, Zahlungsnachweis, Finanzierungsplan
wofuer: Verwendungsnachweis Leipzig
variante: leipzig
```
