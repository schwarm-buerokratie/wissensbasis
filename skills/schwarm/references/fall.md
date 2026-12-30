# Echten Fall beisteuern

Echte Fälle zeigen, ob ein Modul so rechnet wie die Praxis. Biete es nur bei Anlass an, zuerst die niedrigere Stufe. Meist reicht es, dass die Person lokal prüft und nur Fehler meldet ([melden.md](melden.md)). Sag gleich dazu, dass sie zum Abschicken ein GitHub-Konto braucht. Lehnt sie ab, frag in diesem Vorgang nicht wieder.

| Anlass | Befehl | Was öffentlich wird |
|---|---|---|
| Eine Vorjahresprobe ist fertig | `melden ergebnis <akte>/vorjahresprobe/JJJJ/abdeckung-vorschlag.yaml` | Merkmale und ob die Beträge stimmten, keine Beträge, auch keine ersetzten |
| Der Ablauf ist ungewöhnlich, etwa eine Rückrechnung | `melden ablauf` | was wann geschah, mit ersetzten Beträgen |

1. Hol das Modul, falls noch nicht geschehen (`laden <modul>`). Der Befehl aus der Tabelle legt eine Datei an und gibt einen Hinweis aus. Sag ihn der Person wörtlich.
2. Füll die Datei aus, auch den Titel ohne Namen von Person, Firma, Steuerbüro oder Kasse. Bei einem Ablauf:
   - Echt bleiben Ereignisse, Reihenfolge, Monate, Steuerklasse und Versicherungsart.
   - Ersetz alle Beträge durch andere runde in derselben Größenordnung. Nur zu runden reicht oft nicht.
   - Nimm ein anderes Bundesland mit gleichem Kirchensteuersatz. Konfession nur, wenn Kirche zählt.
   - Lass Lohnsteuer und andere Ergebnisse weg. Die Beträge zu den neuen Werten rechnet das Projekt.
   - Nenn nur Monate, keine Tage.
   - Beschreib unter `notiz`, was echt und was ersetzt ist.
3. `melden <datei>` prüft den Entwurf und öffnet noch nichts. `FORMAT` heißt: So nimmt das Projekt den Fall nicht an. `FUND` heißt: Etwas passt zu einer Kennnummer oder liegt an einem Wert der Akte. Ändere beides. Prüf, bis `OK` kommt. Nur einen sicher harmlosen `FUND` lässt du stehen und nennst ihn der Person.
4. Zeig der Person den vollständigen Text, nach jeder Änderung neu. Erst nach ihrem Ja zu genau diesem Text: `zugestimmt: true` setzen und `melden <datei>` noch einmal aufrufen. Schon beim Öffnen des Formulars geht der Text an GitHub. `--trotzdem` übergeht dabei nur einen `FUND`, und nur, wenn die Person bestätigt, dass er harmlos ist.

Abschicken klickt die Person selbst. Ihr GitHub-Name steht dann öffentlich daneben. Will sie das nicht, bleibt der Fall bei ihr.

Unveränderte echte Abrechnungen nimmt das Projekt nicht an, auch nicht ohne Namen.
