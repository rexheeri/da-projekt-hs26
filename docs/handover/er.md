# Handover ER: hypothesis tests (H1–H3) and PostgreSQL

**Author:** ER (with Claude Code) · **Date:** 2026-12-29 · **Branch:** `er-tests-postgres`
**Notebooks:** `notebooks/04_hypothesis_tests_er.ipynb`, `notebooks/08_postgresql_er.ipynb`
**Key figures:** `results/er/*.csv` · **Figures:** `presentation/figures/final_er_*.png`

All numbers: winter half-year (Nov–Mar) 2023/24–2025/26, canton ZH, 10,104,173 arrivals on 450 days
(28.–31.01.2025 missing). Definitions as in `docs/research-design.md`. Main comparison precipitation
(`precip_any` = rain or snow) vs. dry; primary effect measure = absolute risk difference (RD) in percentage
points (pp); risk ratio (RR) = robustness only. α = 0.05. Associations only, no causal claims.

**How to read the results.** The answer to H2 comes from the **pre-specified one-sided z-test on the absolute
risk differences** (research design, 2026-11-03). **Robustness checks:** day-cluster bootstrap, stratification
by rush hour × day type, only stops served by both traffic types, without RE, and the risk ratio. **Exploratory,
not pre-specified** (added on 2026-12-29, not part of the answer): week bootstrap, the 35-stop variant, the
adjusted linear probability model and the selection "left the previous stop < 3 min late".

## 1. Key results

### H1: weather class and delay (Chi² test, 2×3 table per traffic type)

| Traffic type | n | χ² | df | p | Cramér's V | Delay rate dry / rain / snow |
|---|---|---|---|---|---|---|
| Regional | 9,513,938 | 86,244 | 2 | < 0.001 | 0.095 | 4.1 % / 8.5 % / 19.8 % |
| Long-distance | 590,235 | 5,379 | 2 | < 0.001 | 0.095 | 7.1 % / 12.6 % / 28.2 % |

Rough correction for day-level dependence (χ² / DEFF, DEFF = (bootstrap SE / naive SE)² of the RD): regional
χ² 173, long-distance 160, both p < 0.001 (critical value 5.99). V is small mainly because delays are rare.

### H2: precipitation effect per traffic type (core)

| | Regional | Long-distance |
|---|---|---|
| Delay rate dry | 4.09 % (n = 8,147,239) | 7.14 % (n = 505,342) |
| Delay rate with precipitation | 9.15 % (n = 1,366,699) | 13.44 % (n = 84,893) |
| **RD (pp)** | **+5.06** | **+6.30** |
| 95 % CI (z-test, pre-specified) | 5.01 to 5.11 | 6.06 to 6.54 |
| 95 % CI day bootstrap (robustness) | 4.01 to 6.19 | 5.00 to 7.79 |
| RR (robustness) | 2.24 (2.22–2.25) | 1.88 (1.85–1.92) |

**Answer to H2: pre-specified one-sided z-test (H1: RD_reg > RD_ld)**

| | Value |
|---|---|
| D = RD_reg − RD_ld | **−1.24 pp** |
| 95 % CI (two-sided) | −1.49 to −1.00 |
| z | −9.92 |
| one-sided p | ≈ 1.00 → **H0 not rejected, H2 not supported** |

Robustness of the uncertainty (day-cluster bootstrap, 2,000 draws of 450 days, seed 42): D 95 % CI
−1.82 to −0.68, one-sided 95 % upper bound −0.75, z = −4.19, one-sided p ≈ 1.00 (same decision). Bootstrap SE /
z-test SE: 22× (RD regional), 5.8× (RD long-distance), 2.4× (D); the two RDs move together across days
(correlation 0.92), which is why D's SE inflates least. Risk ratio (robustness): RR_reg / RR_ld = 1.19
(bootstrap CI 1.12–1.25).

### H2 robustness checks and exploratory analyses (D in pp)

| Type | Check | Arrivals | RD reg | RD ld | D | 95 % CI | one-sided p | RR_reg / RR_ld |
|---|---|---|---|---|---|---|---|---|
| **Answer** | Pooled, z-test (pre-specified) | 10,104,173 | 5.06 | 6.30 | **−1.24** | −1.49 to −1.00 | ≈ 1.00 | 1.19 (1.16–1.21) |
| Robustness | Pooled, day bootstrap | 10,104,173 | 5.06 | 6.30 | −1.24 | −1.82 to −0.68 | ≈ 1.00 | 1.19 (1.12–1.25) |
| Robustness | Stratified: rush hour × day type | 10,104,173 | 4.91 | 6.21 | −1.30 | −1.87 to −0.74 | ≈ 1.00 | 1.19 (crude) |
| Robustness | 11 stops with ≥ 1,000 arrivals of each type | 2,399,179 | 5.14 | 6.29 | −1.15 | −1.70 to −0.59 | ≈ 1.00 | 1.23 (1.15–1.31) |
| Robustness | Without RE | 10,041,553 | 5.06 | 6.34 | −1.28 | −1.90 to −0.68 | ≈ 1.00 | 1.20 (1.14–1.27) |
| Exploratory | Pooled, week bootstrap (68 weeks) | 10,104,173 | 5.06 | 6.30 | −1.24 | −2.02 to −0.56 | ≈ 1.00 | 1.19 (1.11–1.27) |
| Exploratory | 35 stops with ≥ 1 arrival of each type | 4,012,134 | 5.49 | 6.30 | −0.82 | −1.37 to −0.28 | 0.998 | 1.21 (1.15–1.28) |
| Exploratory | Adjusted LPM (hour, weekday, month, winter, holiday) | 10,104,173 | 4.46 | 5.70 | −1.24 | −1.83 to −0.65 | ≈ 1.00 | – |
| Exploratory, not pre-specified, **not part of the answer** | Left previous stop < 3 min late | 9,295,988 | 0.70 | 2.27 | −1.57 | −1.96 to −1.19 | ≈ 1.00 | 1.09 (1.03–1.17) |

CIs: first row z-test; robustness and exploratory rows day bootstrap, except week bootstrap (weeks) and LPM
(cluster-robust, regression); p-values one-sided for H1: D > 0 (bootstrap rows: z with bootstrap SE).
The previous-stop selection depends on the weather itself (in precipitation hours more trains leave the
previous stop late and are dropped), so it filters out part of the weather effect; its RDs are not comparable
with the others and it is not used for any conclusion.
RD inside the strata (pp, regional vs. long-distance): workday rush 9.22 vs. 9.35 · workday off-peak 4.23 vs.
6.35 · weekend 2.24 vs. 3.28. Share of arrivals with precipitation: 14–15 % in every stratum (no confounding,
but effect modification). Common stratum weights for both types: D = −1.33 pp.

Rain and snow separately (descriptive, naive CIs): RD rain 4.40 (regional) vs. 5.43 pp (long-distance), RD snow
15.7 vs. 21.1 pp; RR rain 2.08 vs. 1.76, RR snow 4.83 vs. 3.95. Same pattern as the main comparison.

### H3: dose-response per day (n = 450 days per type)

| Traffic type | Pearson r | 95 % CI | one-sided p | p with n_eff ≈ 350 | r² | Spearman ρ | Slope (pp per mm) |
|---|---|---|---|---|---|---|---|
| Regional | 0.39 | 0.31–0.47 | < 0.001 | < 0.001 | 0.15 | 0.35 | 0.30 ± 0.03 |
| Long-distance | 0.40 | 0.32–0.47 | < 0.001 | < 0.001 | 0.16 | 0.37 | 0.39 ± 0.04 |

Second definition (precipitation as the arrivals experienced it, mean `precip_mm` per local day, pure SQL):
r = 0.38 in both groups, slopes 6.2 vs. 7.9 pp per mm of hourly precipitation.

### PostgreSQL

**Pending** (import of `data-v1` into PostgreSQL running; notebook 08 follows).

## 2. What it means for the research question

> *Does precipitation increase the probability of a delay ≥ 3 min more strongly in regional than in
> long-distance traffic?*

**No.** The pre-specified one-sided z-test on the absolute risk differences does not support H2: precipitation
goes together with more delays in both traffic types (H1, H3), but the increase is about 1.2 pp **smaller** in
regional traffic (+5.1 vs. +6.3 pp; D = −1.24 pp, 95 % CI −1.49 to −1.00, p ≈ 1.00). The robustness checks (day
bootstrap, stratification by time of week, stops served by both types, without RE) give the same answer. Only
**relative** to its lower baseline does regional traffic react more (risk ratio 2.24 vs. 1.88, robustness
measure). Because the absolute measure was fixed on 2026-11-03, before the data was seen, it stays the answer;
the relative result is reported next to it. The reversed direction (long-distance larger) was not hypothesised,
so we present it as an estimate with a CI, not as a confirmed finding.

What the robustness checks rule out (descriptive, not causal):
- **Time of week:** same precipitation share in all strata, so no confounding; but an effect modifier: in the
  workday rush hour both types react equally (9.2 vs. 9.4 pp), the gap comes from off-peak hours and weekends.
- **Stop mix and RE:** same sign at stops served by both types and without RE.

## 3. Slide drafts (max. 3)

**Slide A: "Delays are more frequent with precipitation in both traffic types; the gap in pp is larger in long-distance"**
- Message: +5.1 pp regional (4.1 % → 9.2 %), +6.3 pp long-distance (7.1 % → 13.4 %).
- Figure: `presentation/figures/final_er_h2_effect.png`
- Speaker note: RD = rate with precipitation minus rate when dry; thin line = 95 % CI of the pre-specified
  z-test, wide bar = day bootstrap (robustness).

**Slide B: "H2 not supported; the robustness checks agree; the relative effect points the other way"**
- Message: pre-specified z-test D = −1.24 pp (CI −1.49 to −1.00, p ≈ 1.00); the robustness checks (bootstrap,
  stratified, stops with both types, without RE) are all negative; RR ratio 1.19 > 1. Exploratory rows are marked
  as such; the previous-stop selection is not in the figure.
- Figure: `presentation/figures/final_er_h2_robustness.png`
- Speaker note: absolute = pre-specified answer; bootstrap, strata, stops, RE and RR = robustness; why absolute and
  relative differ: baseline.

**Slide C: "Why we count days, not arrivals" (methods) + H3**
- Message: day bootstrap makes the interval 2.4× wider; conclusion unchanged. Wetter days → more delays
  (r ≈ 0.4 in both groups).
- Figures: `final_er_h2_naive_vs_bootstrap.png` (left), `final_er_h3_scatter.png` (right, or backup slide)

## 4. Assumptions and limitations

Assumptions made today (please confirm or object):
1. **Daily precipitation (H3)** = mean over the 24 precipitation stations used by stops of the local-day sum of
   hourly values (hour assigned to the local day in which it starts). Station-days with fewer hours than the
   calendar day has (24, or 23 at the switch to summer time) are dropped (61 of 21,159). The definition was open.
   A second, assumption-free definition (precipitation per arrival, 5.3) gives the same result.
2. **H3 day** = operating day (`service_date`) for delays, matched with the same local calendar date for
   precipitation (differs only for arrivals after midnight).
3. **"Stops served by both traffic types"** = at least 1,000 arrivals of each type (≈ 2 per day) → 11 stops. The
   threshold was put into a natural gap of the data after looking at it (many stops have 1–476 long-distance
   arrivals, mostly diversions; the next is 1,973). The concept announced 35 stops (≥ 1 arrival each); that
   variant is reported too (D = −0.82 pp).
4. **Cluster = day (`service_date`).** Arrivals of the same day share weather and disruptions. Hour-level
   clusters would be narrower; multi-day weather spells make them wider (week bootstrap: −2.02 to −0.56).
5. **H3 one-sided** as written in the research design (H1: ρ > 0); two-sided p is reported too.
6. Rain/snow split: descriptive sub-analysis only, naive CIs.

Limitations:
- Controls only additive in the LPM (same shift for both traffic types); no causal identification.
- The previous-stop selection (exploratory, not pre-specified) depends on the weather itself and filters out part
  of the weather effect; it is not used for any conclusion.
- Pre-specified: α, the tests (H1 Chi², H2 one-sided z-test on pooled absolute RDs, H3 Pearson), absolute measure
  primary. The stratified check (11.11.) and everything added today came after the first rates were seen.
- Cancellations-as-delayed check (decided 2026-11-03) is missing: cancelled rows are dropped before the join.
- With 10 M rows every p-value is tiny and the z-test SE assumes independent arrivals; the day bootstrap shows
  that the decision does not depend on that assumption.
- Consecutive days are not independent (weather spells), so H3 p-values are somewhat optimistic.
- Snow is rare (≈ 93 hours per station), 4 days missing (28.–31.01.2025).

## 5. AI log entries (for `docs/ai-log.md`, ER adds them)

| Date | Person | Tool | Task | Result | What was wrong / corrected |
|---|---|---|---|---|---|
| 2026-12-29 | ER | Claude Code (Opus 5.5) | Notebook 04: H1 Chi², H2 RD + z-test, day-cluster bootstrap, robustness checks, H3 Pearson, 4 figures | Runs top to bottom on SQLite in ~10 min; key figures in `results/er/` | First strata table crashed (pandas `apply` without the group column); figure titles were drafted before the run and had to be fixed to the real result; a legend covered data; the station-day completeness check first compared against observed instead of calendar hours (13 → 61 dropped station-days) |
| 2026-12-29 | ER | Claude Code (`stats-reviewer` agent) | Review of notebook 04 | 3 must-fix, 7 should-fix points; most applied | Claude's first draft used causal wording ("precipitation raises") under a "no causal claims" note; Cramér's V was explained wrongly ("weak because most hours are dry"); the header claimed all rules were pre-registered although the stratified check, bootstrap, stop threshold and H3 definition came later; the 35-stop variant announced in the concept was missing. Added after the review: adjusted LPM, previous-stop check, week bootstrap, H3 slopes and n_eff. ER then had the previous-stop selection marked "exploratory, not pre-specified" and taken out of the core statements (it depends on the weather itself), and had the bootstrap presented as a robustness check instead of "the reported interval" |
| 2026-12-29 | ER | Claude Code | Interpretation of H2 | H2 not supported, RR reported as robustness | Kept the absolute measure primary although the RR would "support" H2; the reverse direction is reported as an estimate, not as a finding (pre-registered one-sided test) |
| 2026-12-29 | ER | Claude Code | PostgreSQL (Docker) + notebook 08 | pending | `ROUND(double precision, n)` does not exist in PostgreSQL; `SUM(bigint)` returns `Decimal` → casts in both notebooks; the PostGIS image adds ~35 TIGER geocoder tables to `public`, so `list_tables()` had to be filtered |

## 6. Proposed changes to shared files (not changed by ER today)

- **`docs/research-design.md`**
  - H3: add the daily-precipitation definition (assumption 1) and the per-arrival variant.
  - H2: list the exploratory checks of notebook 04 (week bootstrap, stop sets ≥ 1,000 and ≥ 1, without RE,
    previous stop on time, adjusted LPM), each marked as robustness check or as exploratory, not pre-specified;
    the answer stays the pre-specified z-test.
  - Section 4: add an "observed" column (H1 ✓, H2 ✗ (absolute) / ✓ (relative), H3 ✓ but not stronger for regional).
- **`docs/project-state.md`**: Findings row 2026-12-29 with the results of section 1; decisions "answer = pre-specified
  z-test, bootstrap etc. = robustness checks", "assumptions 1–4"; PostgreSQL status; change-log entry.
- **`docs/project-state.md`, Findings 2026-11-04:** check that the row shows precipitation (rain + snow) rates:
  regional 4.1 % → **9.2 %**, long-distance 7.1 % → **13.4 %** (8.5 % / 12.6 % are rain only; PR #49 corrected
  this, the stats reviewer still found the old values in the row).
- **`src/arrivals.py` / pipeline** (agent `data-pipeline`): keep cancelled rows with a flag `cancelled` (and the
  weather join) so the planned robustness check "cancellations counted as delayed" can be run.
- **`src/db.py`** (optional): convert PostgreSQL `NUMERIC` (`Decimal`) results to float in `query()`; then the
  `astype` casts in the notebooks are not needed.
- **`docs/ai-log.md`**: the entries of section 5.
- **`docs/integration-log.md`**: entry for loading `data-v1` into PostgreSQL (rows before/after = manifest).
- **`docs/concept-presentation-qa.md`**: "35 stops served by both traffic types" → both variants (11 and 35).

## 7. Open points for the team

- **LS (models):** the adjusted LPM gives D = −1.24 pp; if the AUC gain from weather features points the other
  way (larger for regional), we need to explain the difference (relative vs. absolute, controls).
- **LK (EDA/map):** the map could show the stop-level RD; the 11 and 35 "both types" stops are in notebook 04, 4.2.
- **Effect modification:** in the rush hour both types react equally; off-peak and on weekends long-distance
  reacts more. Worth one sentence in the discussion; no explanation tested.
- **Slides:** speaker split for slides A–C; the result slide must say "H2 not supported" clearly.
- **Team decision:** confirm assumptions 1–4 in section 4.
- **PostgreSQL:** pending (import running, notebook 08 follows).

## 8. Erklärungen für das Video (Deutsch)

Ziel: Du kannst jede Methode in zwei, drei Sätzen frei erklären. Fachbegriffe bleiben englisch.

### 8.1 Die Methoden einfach erklärt

**Chi²-Test (H1).** Wir legen eine Tabelle an: Zeilen «verspätet / pünktlich», Spalten «trocken / Regen /
Schnee». Der Test fragt: Wenn das Wetter *keine* Rolle spielte, wie viele verspätete Züge müssten wir in jeder
Spalte erwarten? Er vergleicht diese *expected frequencies* mit den beobachteten. Je grösser die Abweichung, desto
grösser χ² und desto kleiner der p-value. Bei uns ist p < 0.001: Wetter und Verspätung hängen zusammen.
*Cramér's V* misst die Stärke von 0 bis 1. Bei uns sind es 0.095. Das wirkt klein, liegt aber vor allem daran,
dass Verspätungen selten sind (4–9 %). Dann kann V gar nicht gross werden, selbst wenn sich das Risiko
verdoppelt. Für die Grösse des Effekts schauen wir deshalb auf RD und RR.

**Risk difference (RD) und risk ratio (RR) (H2).** RD = Verspätungsquote bei Niederschlag minus Quote bei
Trockenheit, in Prozentpunkten. Regional: 9.2 % − 4.1 % = +5.1 pp. Fernverkehr: 13.4 % − 7.1 % = +6.3 pp.
RR = dieselben zwei Quoten geteilt statt subtrahiert: regional 2.24, Fernverkehr 1.88. RD sagt «wie viele
zusätzliche verspätete Züge pro 100», RR sagt «wie viel Mal häufiger».

**z-Test für die Differenz zweier RDs (H2).** D = RD_regional − RD_Fernverkehr = −1.24 pp. Der z-Wert ist D
geteilt durch seinen Standardfehler. Unsere Hypothese war D > 0 (regional stärker), deshalb ist der Test
einseitig. D ist negativ, also p ≈ 1: Die Hypothese wird **nicht gestützt**. Wichtig: p ≈ 1 «beweist» nicht
das Gegenteil, die Schätzung liegt einfach auf der falschen Seite.

**Cluster-Bootstrap über Tage.** Die naive Rechnung tut so, als wären 10 Mio. Ankünfte unabhängige Münzwürfe.
Sind sie nicht: An einem Sturmtag sind viele Züge gleichzeitig verspätet. Darum ziehen wir 2'000-mal zufällig
450 *ganze Tage* mit Zurücklegen (manche doppelt, manche gar nicht) und rechnen jedes Mal dasselbe neu. Die
Streuung dieser 2'000 Ergebnisse zeigt die Unsicherheit inklusive der Abhängigkeit innerhalb eines Tages. Das ist
ein **Robustheitscheck** für den vorab festgelegten z-Test, kein Ersatz: Das Intervall von D wird 2.4× breiter
(−1.82 bis −0.68), liegt aber immer noch ganz unter 0. Der Testentscheid bleibt gleich. Warum nur 2.4× und nicht 22× wie bei der regionalen RD?
Schlechte Tage treffen beide Verkehrsarten gleichzeitig (Korrelation 0.92). Diese gemeinsamen Schwankungen
heben sich in der Differenz auf.

**Robustheitschecks.** Die Antwort auf H2 kommt aus dem vorab festgelegten einseitigen z-Test. Danach rechnen wir
D auf anderen Ausschnitten nochmals: Tages-Bootstrap, stratifiziert nach Tageszeit und Wochentyp, nur
Haltestellen mit beiden Verkehrsarten, ohne RE, dazu die Risk Ratio. Zusätzlich, **explorativ und nicht vorab
festgelegt**: Wochen-Bootstrap, 35-Haltestellen-Variante und ein für Monat, Winter, Ferien, Stunde und Wochentag
kontrolliertes Regressionsmodell. Die Frage dahinter ist nicht «Finden wir irgendwo H2?», sondern «Ändert eine naheliegende
Alternativerklärung die Antwort?».

**Linear probability model (LPM).** Eine normale lineare Regression mit 0/1 als Zielvariable. Der Koeffizient
des Interaktionsterms Niederschlag × regional ist direkt das kontrollierte D in Prozentpunkten. Wir rechnen
auf rund 45'000 Zellen aus SQL mit Gewicht = Anzahl Ankünfte. Das gibt exakt dieselben Koeffizienten wie auf
10 Mio. Zeilen.

**Pearson-Korrelation (H3).** Pro Tag eine Zahl für den Niederschlag und eine für die Verspätungsquote.
r misst, wie gut die Punkte auf einer steigenden Geraden liegen (−1 bis +1). Bei uns ist r ≈ 0.4 in beiden
Gruppen: Nassere Tage gehen mit mehr Verspätungen einher. r² ≈ 0.15 heisst, dass etwa 15 % der Schwankung von
Tag zu Tag linear mit dem Niederschlag zusammenhängen. Spearman (Rangkorrelation) prüft dasselbe, ohne dass
einzelne Extremtage dominieren.

### 8.2 Fünf wahrscheinliche Dozentenfragen

1. **«Ihre Hypothese war, dass der Regionalverkehr stärker reagiert. Das Resultat zeigt das Gegenteil. Was
   heisst das?»**
   Die Hypothese wird nicht gestützt. In Prozentpunkten steigt die Verspätungsquote im Fernverkehr um etwa
   1.2 pp mehr. Relativ zur tieferen Ausgangsquote reagiert der Regionalverkehr stärker (RR 2.24 vs. 1.88).
   Die absolute Differenz haben wir am 3.11. als Hauptmass festgelegt, bevor wir die Daten sahen. Deshalb
   bleibt sie primär. Das RR berichten wir als Robustheitscheck daneben.

2. **«Ist der grössere Effekt im Fernverkehr nicht einfach Verspätung, die von ausserhalb Zürichs
   mitgebracht wird?»**
   Das war nicht vorab geplant. Wir haben es nur **explorativ** angeschaut, es gehört nicht zur Antwort: Wir haben
   nur Züge genommen, die die vorherige Haltestelle mit weniger als 3 Minuten Verspätung verlassen haben.
   Dann werden beide Effekte viel kleiner (regional +0.7 pp, Fernverkehr +2.3 pp), der Abstand bleibt negativ
   (D = −1.57 pp). Diese Auswahl hängt aber selbst vom Wetter ab: Bei Niederschlag fahren mehr Züge schon
   verspätet ab und fallen heraus. Die Auswahl filtert also einen Teil des Wettereffekts weg. Darum ist das nur
   ein Hinweis, kein Beleg, und wir ziehen daraus keine Schlussfolgerung. Ehrliche Antwort: Ganz
   ausschliessen können wir mitgebrachte Verspätung nicht. Das ist eine Limitation.

3. **«Mit 10 Millionen Zeilen ist doch alles signifikant. Wie viel sind Ihre p-Werte wert?»**
   Richtig, darum stützen wir uns auf Effektgrössen und Konfidenzintervalle. Die Ankünfte eines Tages sind
   nicht unabhängig. Deshalb haben wir den z-Test mit einem Bootstrap über ganze Tage geprüft (explorativ
   auch über Wochen).
   Die Intervalle werden 2.4× (D) bis 22× (RD regional) breiter, die Schlussfolgerung bleibt gleich.

4. **«Cramér's V ist 0.095, also ist der Zusammenhang doch schwach?»**
   V ist bei seltenen Ereignissen prinzipiell klein, weil es durch die Randverteilungen begrenzt ist. V misst,
   wie gut das Wetter die Züge in «verspätet / pünktlich» *sortiert*. Für Fahrgäste zählt die Veränderung des
   Risikos: Bei Niederschlag verdoppelt sich die Verspätungsquote ungefähr.

5. **«Wie haben Sie für Confounder wie Rush Hour oder Monat kontrolliert?»**
   Auf drei Wegen: (a) stratifiziert nach Rush Hour × Wochentyp. Der Niederschlagsanteil ist in allen Strata
   gleich (14–15 %), die Tageszeit ist also kein Confounder, aber ein Effektmodifikator: In der Rush Hour sind
   beide Effekte gleich gross. (b) Ein lineares Regressionsmodell mit Stunde, Wochentag, Monat, Winter und
   Ferien. (c) Die Klassifikationsmodelle von Lorenzo. Kausal ist es trotzdem nicht: Es bleibt ein
   beobachteter Zusammenhang.
