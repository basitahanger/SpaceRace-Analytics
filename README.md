# SpaceRace Analytics

**Exploratory Data Analysis and Visualization of Global Space Missions (1957–2020)**

A complete, Google Colab-compatible data-science notebook that cleans and analyses 4,324 historical space launches: who launched, from where, how often, at what price and with what outcome. It completes the instructor's starter notebook (sections A–Z, in the original order) and adds an extended analysis section.

> There is no live dashboard or deployment. The project is a notebook plus a small set of reusable Python modules.

## Problem statement
Between the first Sputnik launch (October 1957) and August 2020, which countries and organisations led the space race, how did launch activity and reliability change over time, what do launches cost, and how reliable is each answer given the gaps in the data?

## Dataset
* **File:** `data/mission_launches.csv` (original, unchanged) – 4,324 launches, 9 columns, 56 organisations, 1957-10-04 to 2020-08-07.
* **Source:** <https://nextspaceflight.com/launches/past/?page=1>
* **Columns:** `Unnamed: 0.1`, `Unnamed: 0` (index leftovers), `Organisation`, `Location`, `Date`, `Detail`, `Rocket_Status`, `Price` (USD millions, text), `Mission_Status`.
* **Known quirks:** 3,360 launches (77.7 %) have no price; prices contain thousands separators; 126 dates have no time; one near-duplicate row (kept and flagged); 36 Sea Launch missions have no resolvable country.
* `data/cleaned_mission_launches.csv` is produced by the notebook (all 4,324 rows, original columns kept, derived columns added).

## Technologies
Python · pandas · NumPy · Matplotlib · Seaborn · Plotly (Express and Graph Objects) · iso3166 · Jupyter / Google Colab · nbformat + nbclient (for headless testing)

## Project structure
```
SpaceRace-Analytics/
├── data/
│   ├── mission_launches.csv              original dataset (unchanged)
│   └── cleaned_mission_launches.csv      cleaned dataset (generated)
├── notebooks/
│   ├── Space_Missions_Analysis_Completed.ipynb   main deliverable (saved with outputs)
│   └── Space_Missions_Analysis_Starter.ipynb     instructor's starter (unchanged)
├── outputs/
│   ├── charts/                           PNG (Matplotlib) and HTML (Plotly) exports
│   └── summary_statistics.csv
├── src/
│   ├── data_loader.py                    load + validate the CSV, find the data file
│   ├── data_cleaner.py                   dates, prices, countries, historical grouping
│   └── analysis.py                       statistics, annual counts, failure rates, spending
├── README.md · requirements.txt · .gitignore
```
The notebook is deliberately self-contained (it does not import from `src/`); `src/` offers the same logic as reusable functions, and the two were checked to produce identical cleaned data and summary statistics.

## Installation (local)
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cd notebooks && jupyter notebook Space_Missions_Analysis_Completed.ipynb
```
Optional: `python -m src.data_cleaner` regenerates the cleaned CSV from the command line.

## Running in Google Colab
1. Upload `SpaceRace-Analytics.zip` to Colab (Files panel) or to Google Drive.
2. Open `notebooks/Space_Missions_Analysis_Completed.ipynb` in Colab (upload it, or open it from Drive).
3. Choose **Runtime → Run all**. The first cell installs `iso3166`/`plotly` only if needed; the data-location cell then looks in the project folder, `/content` and Drive, extracts a `SpaceRace-Analytics*.zip` if it finds one, and otherwise opens an upload prompt (ZIP or CSV).
4. If you use Drive: `from google.colab import drive; drive.mount('/content/drive')` first.

## Major analytical questions (instructor sections A–Z)
Dataset exploration and cleaning · launches per organisation · active vs retired rockets · mission-status distribution · launch-price distribution · launches and failures by country (choropleths) · country → organisation → outcome sunburst · total and per-launch spending · launches per year and month-on-month (rolling average) · seasonality · price over time · top-10 organisations over time · USA vs USSR (methodology, pie chart, annual comparison) · annual failures and failure percentage · leading country and leading organisation per year.

**Additional Insights and Advanced Analysis:** launch frequency by decade, success rates with confidence intervals (sample-size aware), reliability by country, most expensive launches, growth in participating countries, a Spearman correlation heatmap with launch-vs-failure analysis, the shift from state to commercial launch providers, and a list of 13 computed findings.

## Visualization techniques
Histograms (linear and log) · sorted bar charts · segmented/stacked bars · line and area charts · rolling-average time series · Plotly choropleth maps (`matter` colour scale for launches) · sunburst · pie/donut · box/strip plots · correlation heatmap and regression plot.

## Important findings (calculated from the data)
* 4,324 launches by 56 organisations; 89.7 % successes, 7.8 % failures, 2.4 % partial failures, 0.09 % prelaunch failures.
* `RVSN USSR` launched 1,777 times (41.1 % of all launches). Up to 1991 the USSR (Russia + Kazakhstan sites) had 1,770 launches against 662 for the USA.
* Launches peaked at 119 in 1971, roughly halved in 1979 (97 → 49), bottomed out at 37 in 2005 and reached 117 in 2018.
* Failure rate fell from 20.9 % (1960s) to 7.3 % (1970s) and has stayed between 6.3 % and 8.3 % in every decade since – an early improvement followed by a plateau (descriptive only; no causes in the data).
* Leading organisation: `RVSN USSR` in the 1970s and 1980s; `CASC` in 2018, 2019 and 2020.
* Known prices: median USD 62 m, mean USD 154 m, maximum USD 5,000 m (two Energiya launches); only 22.3 % of launches are priced.
* December is the busiest calendar month (450 launches), January the quietest (268).

## Limitations
* 77.7 % of prices are missing; price results cover known prices only, are not inflation-adjusted, and spending totals are lower bounds.
* 36 Sea Launch (Pacific Ocean) launches have no country and are left out of country analyses rather than guessed. The instructor-mandated *Gran Canaria → USA* mapping is applied as specified although the site is in Spain.
* The USSR is reconstructed from site location and date (Russia and Kazakhstan, up to 1991); organisation names such as `RVSN USSR` continue after 1991.
* "Failure" = failure + partial failure + prelaunch failure; the types are shown separately where it matters.
* 1957 and 2020 are partial years; `Rocket_Status` is the status today.
* The organisation-type classification (state / contractor / commercial) in Additional Insight 7 is an analyst assumption, not data.
* Results are descriptive; correlations do not imply causation.

## Testing performed
The completed notebook was executed top to bottom with `nbclient` (Python 3, pandas 3, in a Linux sandbox) with no errors; every code cell parses, none is empty, all expected output files are generated, the original CSV and starter notebook are byte-identical to the supplied files, and `src/` output matches the notebook's. **It has not been run inside Google Colab itself**; the Colab-specific branches (Drive search, upload prompt, ZIP extraction) were written to the documented Colab behaviour but could only be exercised partially.

## Future improvements
Inflation-adjusted prices; per-launch payload/orbit data; a sourced classification of organisation type; unit tests for `src/`; a Plotly Dash front end.
