# Handover LK: final EDA, map, k-means

Branch `lk-eda-map-kmeans`, run of 2026-12-29 on release `data-v1` (10,104,173 arrivals, 450 of 454 days, SQLite).
Notebooks: `notebooks/06_eda_final_lk.ipynb`, `notebooks/07_map_kmeans_lk.ipynb`.
Figures: `presentation/figures/final_lk_*.png`. Numbers: `results/lk/*.csv`. Interactive map: `results/lk/map_stops_interactive.html` (0.5 MB).
Everything is descriptive: no controls, no tests, no models. Precipitation = rain + snow (`precip_any`).

## 1. Key results

| # | Result | Number | Source file |
|---|---|---|---|
| 1 | Delay rate overall, regional / long-distance | 4.8 % / 8.0 % | `eda_delay_descriptives.csv` |
| 2 | Delay rate dry, regional / long-distance | 4.09 % / 7.14 % | `eda_effect_descriptive.csv` |
| 3 | Delay rate with precipitation (rain + snow) | 9.15 % / 13.44 % | same |
| 4 | Difference in pp (primary) | **+5.06 pp / +6.30 pp** | same |
| 5 | Risk ratio (robustness) | **2.24 / 1.88** | same |
| 6 | Median / SD of arrival delay | 0.65 / 1.47 min regional, 0.50 / 5.03 min long-distance | `eda_delay_descriptives.csv` |
| 7 | Delay rate by precipitation class (0 / 0.1-0.2 / ... / > 2.0 mm per h) | regional 4.1 → 7.7 → 8.2 → 9.2 → 10.6 → 12.9 %; long-distance 7.1 → 11.6 → 12.5 → 13.3 → 15.7 → 17.8 % | `eda_rate_by_intensity.csv` |
| 8 | Weekday vs. weekend delay rate | regional 5.8 / 2.3 %, long-distance 9.1 / 5.3 % | notebook 06, section 4 |
| 9 | Stops with a higher delay rate under precipitation | 155 of 157 regional stops, 9 of 9 long-distance hubs | `map_stop_effect_summary.csv` |
| 10 | Stop-level difference, mean (IQR) | regional +4.8 pp (2.8 to 6.2), hubs +5.3 pp | same |
| 11 | Same stop, both types (9 hubs): long-distance difference larger | 6 of 9 hubs | `hub_effect_comparison.csv` |
| 12 | k-means: best silhouette k = 2 / chosen k = 3 | 0.415 / 0.390 | `kmeans_selection.csv` |
| 13 | Hubs in clusters 1 / 2 / 3 | 1 / 8 / 0 | `kmeans_cluster_profile.csv` |

Sample facts: regional 9.51 M arrivals at 157 stops, long-distance 0.59 M at 35 stops (only **9** with at least 500 arrivals dry and with precipitation).
Snow: 79,835 regional and 4,729 long-distance arrivals (under 1 % of each group).

## 2. What it means for the research question

- The descriptive picture supports H1 for both traffic types: the delay rate is clearly higher with precipitation and rises with the amount of precipitation.
- For H2 the two effect measures disagree, as already decided on 03.11.: **absolute (primary) larger for long-distance (+6.3 vs. +5.1 pp), relative larger for regional (2.24 vs. 1.88).**
  The stop map adds context: the pp difference is roughly proportional to the baseline (ratio about 2.2 at a typical stop, uncorrelated with the baseline), so pp mostly reflects that long-distance starts from a higher baseline (7.1 vs. 4.1 %).
- At the 9 hubs, where both types run, the long-distance difference is larger at 6 of 9 (no inference; train mix and hours differ).
- Confounding is large: hour, weekday (figure 3), month and winter (figure 5) move the delay rate as much as the weather. Controls are needed before the effect comparison (H2).
- Nothing here is causal. These numbers are the starting point for ER's tests and LS's models, not a replacement.

## 3. Slide drafts (max. 4)

**Slide A: Data and sources**
- Message: 10.1 million train arrivals in canton ZH, joined to the nearest weather station by stop and hour.
- Content: table of the two sources (opentransportdata.swiss Ist-Daten, MeteoSwiss hourly), key columns, 157 stops, 26 stations, Nov-Mar 2023/24 to 2025/26, 450 of 454 days. ER diagram `presentation/figures/er_diagram.png`.
- Sources line: "Source: opentransportdata.swiss, MeteoSwiss".

**Slide B: What moves delays (EDA)**
- Message: "Delays follow the clock and the calendar, and are higher with precipitation."
- Figures: `final_lk_03_heatmap_hour_weekday.png` and `final_lk_02_delay_rate_by_weather.png` (or `final_lk_04_...intensity.png` as backup).
- Say: rush hours dominate, so hour and weekday are controls; precipitation 4.1 → 9.2 % regional, 7.1 → 13.4 % long-distance, uncontrolled.

**Slide C: Geodata (bonus)**
- Message: "The delay rate is higher with precipitation at almost every stop, but the size of the difference varies from 0 to 14 pp."
- Figure: `final_lk_map_effect.png` (regional and long-distance separate). Mention the interactive HTML in the appendix.
- Say: 155 of 157 regional stops and all 9 long-distance hubs positive; the largest regional differences are single stops spread over the canton (Oberrieden Dorf +14.0 pp, Illnau +12.4, Niederhasli +10.6, Kempten +10.0), not one compact area; the smallest are in the north where the dry rate is already very low. Only 9 long-distance hubs have enough data; descriptive.

**Slide D: k-means (bonus)**
- Message: "Stops form a continuum of delay levels; k-means cuts it into three groups, and hubs do not separate cleanly."
- Figures: `final_lk_kmeans_clusters.png`, optionally `final_lk_kmeans_selection.png`.
- Say: k = 3 is a judgement call, silhouette 0.39 (weak), 8 of 9 hubs in the middle cluster together with 44 other stops.

## 4. Assumptions and limitations

- **Minimum n for stop-level rates:** 500 arrivals in each cell (dry, precipitation). Choice of mine, not in `research-design.md`. 9 long-distance stops pass at 500 and 1000, 11 at 100-300. It counts arrivals, not independent train-hour combinations.
- **k = 3** chosen for interpretability (silhouette prefers k = 2, no elbow). Features: delay rate dry, delay rate with precipitation, log10(arrivals), standardised, seed 42. The two rate features correlate 0.95. With the ratio instead of the precipitation rate the clusters change (adjusted Rand index 0.47). The clusters are not stable.
- **Long-distance hub** in the k-means check = stop with data in both cells at least 500. Hubs are the busiest stops, so the cluster check is partly circular (size).
- **Confidence intervals and standard errors are naive** (independent arrivals assumed) and too narrow: trains in the same hour share one weather hour, neighbouring stops share one station.
- Spatial pattern vs. station distance: Spearman -0.19 (regional) and 0.03 (hubs), maximum 10.3 km. A small artefact is possible.
- Histogram bins and all SQL use portable constructs (range comparisons, `CASE`, `NULLIF`). **Run only on SQLite.** The PostgreSQL run is untested. If `delayed` becomes boolean in PostgreSQL, `SUM(delayed)` will fail.
- Base map: swisstopo pixelkarte grau (free WMTS tiles), downloaded at run time. Without internet the static maps are drawn without background.
- The few April rows (about 500 per winter) are arrivals after midnight of the last March service day; left in the data, left out of the month chart.
- Dependencies used without being listed in `requirements.txt` explicitly: `pyproj` and `pillow` (installed as dependencies of geopandas and matplotlib).

## 5. AI log entries (proposal for `docs/ai-log.md`)

| Date | Person | Tool | Task | Result | What was wrong or had to be corrected |
|---|---|---|---|---|---|
| 2026-12-29 | LK | Claude Code (Sonnet 5.5) | Final EDA notebook 06 (tables, 5 figures, key CSVs) | Notebook runs top to bottom, figures saved | I wrote the interpretation sentences before looking at the output. Three were wrong: the median delay is 0.5-0.65 min, not "about 0"; the heatmap peaks in the morning and evening rush, not only in the evening; a title claimed "independent of weather" without evidence. Corrected after reading the real output and the figures. Vertical grid lines cut through the bars. |
| 2026-12-29 | LK | Claude Code | Histogram of the delay with the 3-minute line | Final version uses one-minute bins | First version used rounded minutes, so the dashed line sat at 2.5 min, not at 3:00. The second version used `CAST(... AS INTEGER)` for the floor, which rounds in PostgreSQL; found by the review agent. Now range comparisons. |
| 2026-12-29 | LK | Claude Code | Map notebook 07 with static and interactive map | PNG for slides, 0.5 MB HTML | The first base map (CARTO tiles) returned "API KEY REQUIRED" placeholder images. My test only checked the HTTP status (200) and not the image, so the mistake showed up only in the figure. Replaced by free swisstopo tiles. |
| 2026-12-29 | LK | Claude Code | Planning numbers in the task brief | Correction of the brief | "35 stops with both traffic types" is true, but 26 of them have a median of 5.5 long-distance arrivals. Only 9 can be used for a stop-level rate. This changes the long-distance panel of the map to 9 coloured stops. |
| 2026-12-29 | LK | stats-reviewer agent | Review of both notebooks | 19 findings, none wrong in the main numbers | Fixed: non-portable SQL (item 1), wrong median of the excluded stops (22 for all 35, 5.5 for the 26), claims without printed output, causal verbs in titles, naive CIs not labelled, no check against station distance, k-means features nearly duplicate. |
| 2026-12-29 | LK | Claude Code | Generating notebooks by script | Worked, but costly | Quoting and escaping in the generator script broke several patches (triple quotes, `\n`). Each took a rerun. Lesson: edit the notebook directly or test small. |
| 2026-12-29 | LK | Claude Code | Cluster figure of notebook 07 | Corrected after a team check | Circle size was scaled with the maximum of each cluster, but the footer said "Circle size = arrivals", so sizes were not comparable between clusters; hubs were drawn as empty rings. Now one scale over all stops, big circles first, hubs last filled in the cluster colour. The effect map had the same problem between its two panels (one scale per panel); fixed too. |
| 2026-12-29 | LK | Claude Code | Spatial statement in notebook 07 and slide draft | Corrected after a team check | "Largest in the Zurich agglomeration" came from looking at the map and is not backed by `stop_metrics.csv` (largest differences: Oberrieden Dorf, Illnau, Niederhasli, Kempten, spread over the canton). Replaced by a statement that the numbers support. Also the CSV `eda_rate_by_intensity.csv` was saved with a two-row header; now flat. |

Advantages: fast iteration on figures and checks; the review agent found a real portability problem. Disadvantage: confident wrong sentences written ahead of the data; needs a check of every claim against the output.

## 6. Proposed changes to shared files (not made)

- **`docs/project-state.md`, "Findings (preliminary)" (2026-11-04):** the delay rates there are rain only, but the pp and ratio are rain + snow. Suggested text: "regional 4.1 % → **9.2 %** (+5.1 pp, ratio 2.24); long-distance 7.1 % → **13.4 %** (+6.3 pp, ratio 1.88)". (8.5 % and 12.6 % are the rain-only values.)
- **`docs/research-design.md`:** add the stop-level rule "rates per stop only with at least 500 arrivals in each cell (dry, precipitation)" and mark the optional map and k-means as done with a pointer to notebook 07. Note that only 9 long-distance stops qualify.
- **`docs/ai-log.md`:** the table in section 5.
- **`docs/integration-log.md`:** no new join in the database. The stop-level join (`analysis_base` JOIN `stops`) is read-only in the notebooks. Optional one line: 26 of 35 long-distance stops excluded from stop-level rates (fewer than 500 arrivals per cell).
- **`requirements.txt`:** optionally list `pyproj` and `pillow` explicitly.

## 7. Open points for the team

- ER (tests): H2 needs the controls (hour, weekday, rush hour, holiday, month, winter). Standard errors should account for dependence (e.g. block bootstrap by service date and weather hour or daily aggregation as in H3). Figures 3 and 5 show why.
- LS (models): the k-means result says nothing about features for the classifier. The AUC gain from weather is the cleaner comparison.
- Discussion point for the report: the long-distance baseline is higher (7.1 vs. 4.1 % dry). The effect measure itself is decided (absolute pp primary, risk ratio as robustness check, 03.11.). Notebook 07 shows that the pp difference is roughly proportional to the baseline, which belongs in the discussion of H2.
- Team: check the SQL on PostgreSQL once ER has the database running (types of `delayed`, division in the `NULLIF` expressions).
- Team: which of the figures go into the report. The map and k-means figures have a lot of detail; slide C and D may need a crop.
- 28.-31.01.2025 still missing (`data-v2`); rerun of both notebooks is enough afterwards (about 3 minutes each).

---

## 8. Erklärungen auf Deutsch (für das Video)

### Einfache Erklärung der Methoden

**Deskriptive EDA (Notebook 06).** Wir beschreiben die Daten, bevor wir etwas testen. Eine *Kennzahl* wie die Verspätungsquote ist der Anteil Ankünfte mit ≥ 3 Min. Verspätung. Median und Quartile zeigen eine typische Ankunft, der Mittelwert wird von wenigen grossen Verspätungen nach oben gezogen. Die Kontingenztabelle (verspätet × Wetter) zählt, wie viele Ankünfte in jede Kombination fallen, die Prozente daneben sind die Quoten.

**SQL JOIN und GROUP BY.** `JOIN` hängt zu jeder Ankunft die Haltestellen-Koordinaten an (Schlüssel: die Haltestellennummer `bpuic`). `GROUP BY` fasst Zeilen zu Gruppen zusammen und rechnet pro Gruppe, z. B. `COUNT(*)` oder `SUM(CASE WHEN ... THEN 1 ELSE 0 END)`. So entstehen Quoten pro Haltestelle und Verkehrsart direkt in der Datenbank, nicht erst in pandas. Mit `NULLIF` vermeiden wir die Division durch null.

**Konfidenzintervall in den Grafiken.** Die Fehlerbalken sind `1.96 · √(p(1−p)/n)`. Sie nehmen an, dass alle Ankünfte unabhängig sind. Das stimmt nicht (gleiche Stunde = gleiches Wetter), die Balken sind darum zu schmal. Das sagen wir offen.

**Koordinaten und Karte.** Die Haltestellen liegen im Schweizer System LV95 (Meter). Für die interaktive Karte rechnet `pyproj` sie in Längen- und Breitengrade (WGS84) um, für die statische Karte in Web Mercator, damit sie zu den swisstopo-Kacheln passen. Farbe = Differenz der Quoten (Niederschlag minus trocken), Grösse = Anzahl Ankünfte. Regional und Fernverkehr sind getrennt, sonst vermischt die Farbe den Wettereffekt mit dem Zugsmix.

**k-means.** Der Algorithmus teilt die Haltestellen in k Gruppen, sodass die Punkte in einer Gruppe möglichst nahe am Gruppenmittelpunkt liegen. Wir *standardisieren* die Merkmale (Mittelwert 0, Streuung 1), weil k-means Abstände nutzt und die Merkmale verschiedene Einheiten haben. Den Logarithmus der Ankunftszahl nehmen wir, weil wenige Knoten extrem gross sind. *Elbow* (WCSS = Summe der quadrierten Abstände zum Gruppenzentrum) und *Silhouette* (−1 bis 1, wie gut getrennt) helfen bei der Wahl von k. Ein fester Seed macht das Ergebnis wiederholbar.

### 5 wahrscheinliche Dozentenfragen

1. **Warum k = 3, wenn die Silhouette k = 2 bevorzugt?**
   Die Silhouette ist bei allen k unter 0.5, die Struktur ist schwach, und es gibt keinen klaren Knick im Elbow. k = 2 trennt nur «tiefe» und «hohe» Verspätungsquote. k = 3 haben wir aus Gründen der Interpretierbarkeit gewählt, der Verlust an Silhouette ist klein (0.415 auf 0.390). Wir zeigen k = 2 als Kontrolle. Es ist eine Ermessensentscheidung, kein Ergebnis des Kriteriums.

2. **Warum wird in der Karte nicht alles in einer Karte gezeigt?**
   Eine Haltestelle hat meist nur einen Verkehrstyp mit vielen Zügen. Die Farbe würde sonst den Zugsmix statt den Wettereffekt zeigen. Im Fernverkehr haben nur 9 der 35 Haltestellen genug Daten (mindestens 500 Ankünfte trocken und bei Niederschlag). Der Rest hat im Median 5.5 Ankünfte, dort wäre eine Quote Zufall.

3. **Beweist die Karte, dass Niederschlag Verspätungen verursacht?**
   Nein. Sie zeigt einen Unterschied zwischen zwei Gruppen von Stunden, ohne Kontrolle für Tageszeit, Wochentag, Monat oder Zugsmix. Nachbarhaltestellen teilen sich eine Wetterstation und sind nicht unabhängig. Korrelation ist nicht Kausalität. Die kontrollierten Tests machen ER und LS.

4. **Warum ist der Effekt im Fernverkehr in Prozentpunkten grösser, im Regionalverkehr aber relativ?**
   Die Ausgangsquote ist im Fernverkehr höher (7.1 % gegen 4.1 % trocken). Bei Niederschlag etwa verdoppelt sich die Quote in beiden Gruppen (Verhältnis 2.24 und 1.88). Dann ist die Differenz in Prozentpunkten automatisch grösser, wo die Basis höher ist. Welches Mass «stärker» heisst, haben wir am 03.11. vor den Daten festgelegt: absolut ist primär, das Verhältnis ist die Kontrolle.

5. **Wie robust ist das k-means-Ergebnis, und passen die Cluster zu den Fernverkehrsknoten?**
   Nur teilweise. 8 von 9 Knoten liegen im mittleren Cluster, aber dort sind auch 44 andere Haltestellen. Knoten sind per Definition die grössten Haltestellen, der Cluster bildet also vor allem Grösse und Verspätungsniveau ab. Ersetzen wir die Quote bei Niederschlag durch das Verhältnis Niederschlag/trocken, ändern sich die Cluster deutlich (Adjusted Rand Index 0.47). Die Cluster sind eine Beschreibung, keine feste Einteilung.
