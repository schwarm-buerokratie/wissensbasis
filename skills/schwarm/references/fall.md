# Echten Fall beisteuern

Echte Fälle zeigen, ob ein Modul so rechnet wie die Praxis. Biete es nur bei Anlass an, zuerst die niedrigere Stufe. Meist reicht es, dass die Person lokal prüft und nur Fehler meldet ([melden.md](melden.md)). Lehnt sie ab, frag in diesem Vorgang nicht wieder.

| Anlass | Befehl | Was öffentlich wird |
|---|---|---|
| Eine Vorjahresprobe ist fertig | `melden ergebnis <akte>/vorjahresprobe/JJJJ/abdeckung-vorschlag.yaml` | Merkmale und ob die Beträge stimmten, keine Beträge |
| Der Ablauf ist ungewöhnlich, etwa eine Rückrechnung | `melden ablauf` | was wann geschah, mit ersetzten Beträgen |

1. Der Befehl legt eine Datei an und gibt einen Hinweis aus. Sag ihn der Person wörtlich.
2. Füll die Datei aus. Bei einem Ablauf:
   - Echt bleiben Ereignisse, Reihenfolge, Monate, Steuerklasse und Versicherungsart.
   - Ersetz alle Beträge durch andere runde in derselben Größenordnung. Nur zu runden reicht oft nicht.
   - Nimm ein anderes Bundesland mit gleichem Kirchensteuersatz. Konfession nur, wenn Kirche zählt.
   - Lass Lohnsteuer und andere Ergebnisse weg. Die Beträge zu den neuen Werten rechnet das Projekt.
   - Beschreib unter `notiz`, was echt und was ersetzt ist, ohne Namen von Steuerbüro, Kasse oder Arbeitgeber.
3. Zeig der Person den vollständigen Text. Erst nach ihrem Ja: `zugestimmt: true` setzen, dann `melden <datei>`. Schon beim Öffnen des Formulars geht der Text an GitHub.
4. `FORMAT` heißt: So nimmt das Projekt den Fall nicht an. `FUND` heißt: Etwas passt zu einer Kennnummer oder liegt an einem Wert der Akte. Ändere beides. `--trotzdem` übergeht nur einen `FUND`, und nur, wenn die Person bestätigt, dass er harmlos ist.

Abschicken klickt die Person selbst. Will sie nicht mit ihrem GitHub-Namen danebenstehen, kann die Modulpatin die Datei einreichen, sonst nichts aus der Akte.

Unveränderte echte Abrechnungen nimmt das Projekt nicht an, auch nicht ohne Namen.
