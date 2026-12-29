# Angaben des Arbeitgebers

`arbeitgeber.yaml` hält die Stände der Gesellschaft: Name, Anschrift, Steuernummer, Finanzamt, Anmeldezeitraum und die Antworten zur Gesellschaft (Rechtsform, Lohnsteuer des Vorjahres, ELSTER). Format und Regeln wie bei den Stammdaten einer Person ([Entscheidung 0010](https://github.com/schwarm-buerokratie/wissensbasis/blob/main/entscheidungen/0010-angaben-mit-gueltigkeit.md)): eine Liste von Ständen mit `ab` und `beleg`.

Die Angaben je Person liegen unter `personen/<personalnummer>/angaben/` ([Entscheidung 0014](https://github.com/schwarm-buerokratie/wissensbasis/blob/main/entscheidungen/0014-lohnakte-je-arbeitgeber.md)). Eine neue Person legt `uv run werkzeuge/akte.py person <akte>` an.
