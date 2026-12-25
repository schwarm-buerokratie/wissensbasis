# Abdeckung

Welche Fälle mit echten Ergebnissen von früher bestätigt sind, ohne Beträge und ohne Angaben, die eine Person erkennbar machen. Jeder Eintrag stammt aus einer Vorjahresprobe oder einem Praxisabgleich und ist mit Zustimmung der Person hier. Format und erlaubte Merkmale: [Entscheidung 0007](../../entscheidungen/0007-abdeckung-aus-echten-faellen.md) und `abdeckung_merkmale` in [modul.yaml](modul.yaml). Verfahren: [Validierung mit Altfällen](../../konzepte/validierung-mit-altfaellen.md), Werkzeug `werkzeuge/vorjahresprobe.py`.

Noch nicht bestätigt sind unter anderem: gesetzlich oder freiwillig gesetzlich versichert, steuerfreier Zuschuss zur PKV, Kirchensteuer, Kinderfreibeträge, Steuerklassen außer I, Änderungen im Jahr, Quartals- und Jahresanmeldung.

```yaml schwarm:abdeckung
id: probe-2026-01
jahr: 2026
art: vorjahresprobe
quelle_ergebnis: lohnprogramm        # ADDISON Lohn, abgerechnet von einem Steuerbüro
merkmale:
  steuerklasse: 1
  krankenversicherung: privat
  steuerfreier_kv_zuschuss: nein
  kirchensteuer: nein
  kinderfreibetraege: nein
  rentenversicherungspflichtig: nein
  steuerfreier_sachbezug: ja
  aenderungen_im_jahr: nein
  anmeldezeitraum: monatlich
  zeitraeume_einzeln: 3              # Abrechnung und Anmeldung je Monat
  jahressumme: gleich                # übrige Monate über die Jahressumme
ergebnis: {gleich: 3, abweichung_erklaert: 0, offen: 0, nicht_abgedeckt: 0}
zugestimmt: true                     # Modulpate, eigener Fall, selbst eingereicht
eingaben_aus_ergebnis: [pkv_basisbeitrag_monat]
gelesen: Layout-Vorlage addison-lohn, ohne Sprachmodell; Abgleich mit den Originalen verzichtet, alle Plausibilitätsprüfungen ok
erkenntnisse: [basisbeitrag-nicht-auf-abrechnung, steuerfreier-sachbezug-im-bruttolohn]
```
