# Magistertool — Verzuimoverzicht

Een Streamlit-webapp die verzuim (absenties) uit Magister ophaalt en overzichtelijk
weergeeft. Je logt in via een apart browservenster (MFA/SSO werkt gewoon), waarna de
app de verzuimregistraties per leerling ophaalt via de Magister-API.

## Functionaliteit

- **Mentorgroep** — kies een MTU-groep (of je eigen mentorgroep) en krijg een
  overzicht per week met verzuim per leerling, gegroepeerd op verzuimcode.
- **Teamleider-dashboard** — haalt parallel alle leerlingen op en toont een
  geaggregeerd dashboard per afdeling (Havo/Mavo/Vwo/Atheneum): trendlijn per week,
  meest verzuimde vakken, top 10 verzuimende leerlingen en leerlingen die aandacht
  behoeven.
- **Periodekeuze** — standaard worden de **laatste 2 weken** getoond. Je kunt de
  periode aanpassen met een snelkeuze (*Laatste 2 weken*, *Deze maand*, *Aangepast*)
  of een eigen begin- en einddatum kiezen. De gekozen periode wordt gebruikt bij het
  ophalen én weergegeven in het rapport.
- **Download** — elk rapport (mentor of teamleider) kan als los HTML-bestand worden
  gedownload.

## Installatie

```bash
pip install streamlit playwright
python -m playwright install chromium
```

## Gebruik

```bash
streamlit run magister_app.py
```

1. Klik op **Open Magister loginvenster** — er opent een Chromium-venster.
2. Log in op Magister (MFA/SSO is prima).
3. Kies een periode (standaard de laatste 2 weken).
4. Kies een mentorgroep en klik **Rapport ophalen**, of open het
   **Teamleider Dashboard**.

## Configuratie

De school wordt bovenin `magister_app.py` ingesteld:

```python
SCHOOL = 'corderius'   # subdomein van <school>.magister.net
```

Overige instellingen in hetzelfde bestand:

- `BATCH_SIZE` — aantal parallelle API-calls voor het teamleider-dashboard.
- De standaardperiode (laatste 2 weken) staat gedefinieerd via `begin`/`einde`.

## Verzuimcodes

De app kleurt bekende verzuimcodes (o.a. `ZI` ziek, `A` afwezig, `TA` te laat,
`AO` afwezig ongeoorloofd, `SC` schoolactiviteit). De volledige lijst staat als
legenda onderaan het mentorrapport en is te vinden in de `COLORS`-map in de code.
