# Handover LS: classification (issue #21)

Branch `ls-models` · notebook `notebooks/05_classification_ls.ipynb` · numbers in
`results/ls/*.csv` · figures `presentation/figures/final_ls_*.png` · date 2026-12-29.
All numbers are from the test winter 2025/26 unless stated otherwise. Data: release
`data-v1` (450 of 454 days), SQLite.

## 1. Key results

Setup: per traffic type a sample of ≤ 600,000 arrivals (regional 599,991 = 6.3 % random
sample, stratified by month; long-distance all 590,235), loaded month by month via
`src/db.query()`. Train = winters 2023/24 + 2024/25, test = 2025/26 (151 days). CV only
in training, `GroupKFold(5)` by `service_date`. Variant A = `hour, weekday, rush_hour,
holiday, month`; B = A + `precip_mm, temp_c, is_snow`. `class_weight="balanced"`.

**Core result: AUC gain from weather (B − A), 95 % CI from a bootstrap over test days
(1,000 draws, same days for both traffic types)**

| Model | Traffic type | AUC A | AUC B | Gain B − A [95 % CI] | Relative gain* [95 % CI] |
|---|---|---|---|---|---|
| Random Forest | regional | 0.705 | 0.718 | **+0.014** [+0.005, +0.023] | 6.7 % [2.4, 11.6] |
| Random Forest | long-distance | 0.612 | 0.626 | **+0.014** [+0.007, +0.022] | 12.9 % [6.3, 20.7] |
| Random Forest | regional − long-distance | | | **−0.001** [−0.007, +0.007] | −6.2 pp [−12.4, −0.4] |
| Tree (depth 4) | regional | 0.685 | 0.691 | +0.006 [−0.003, +0.016] | 3.4 % [−1.6, 9.3] |
| Tree (depth 4) | long-distance | 0.584 | 0.591 | +0.007 [−0.001, +0.017] | 8.7 % [−1.6, 21.6] |
| Tree (depth 4) | regional − long-distance | | | −0.001 [−0.013, +0.010] | −5.3 pp [−17.4, +4.6] |

\* relative gain = (AUC_B − AUC_A) / (AUC_A − 0.5): the gain relative to how far the
controls-only model is above guessing.

**Test measures (threshold 0.5)**

| Model | Type | Var. | ROC-AUC | Accuracy | Majority baseline | Precision | Recall | F1 | Precision at recall 50 % |
|---|---|---|---|---|---|---|---|---|---|
| Forest | regional | A | 0.705 | 0.710 | 0.957 | 0.085 | 0.593 | 0.149 | 0.102 |
| Forest | regional | B | 0.718 | 0.747 | 0.957 | 0.095 | 0.576 | 0.163 | 0.107 |
| Forest | long-distance | A | 0.612 | 0.663 | 0.926 | 0.106 | 0.478 | 0.173 | 0.104 |
| Forest | long-distance | B | 0.626 | 0.687 | 0.926 | 0.114 | 0.477 | 0.184 | 0.113 |
| Tree | regional | A | 0.685 | 0.609 | 0.957 | 0.069 | 0.647 | 0.124 | 0.069 |
| Tree | regional | B | 0.691 | 0.725 | 0.957 | 0.088 | 0.580 | 0.153 | 0.099 |
| Tree | long-distance | A | 0.584 | 0.709 | 0.926 | 0.102 | 0.376 | 0.161 | 0.088 |
| Tree | long-distance | B | 0.591 | 0.587 | 0.926 | 0.093 | 0.524 | 0.158 | 0.093 |

Delay rate in the test winter: regional 4.3 %, long-distance 7.4 %.
Train / CV / test AUC (forest B): regional 0.791 / 0.740 / 0.718, long-distance
0.700 / 0.672 / 0.626.

**Permutation importance (forest B, test set, drop in AUC)**: regional `rush_hour` 0.071,
`hour` 0.033, `weekday` 0.028, `holiday` 0.027, `precip_mm` 0.020, `month` 0.016,
`temp_c` 0.009, `is_snow` 0.000. Long-distance `hour` 0.027, `weekday` 0.023, `holiday`
0.022, `precip_mm` 0.019, `month` 0.015, `rush_hour` 0.014, `temp_c` 0.012, `is_snow`
0.000. All three weather columns shuffled together: regional 0.027, long-distance 0.030.

## 2. What it means for the research question

- Weather features improve the prediction of `delayed` in **both** traffic types, by a
  small and almost identical absolute amount (+0.014 AUC each).
- There is **no evidence** that weather adds more predictive information for regional
  trains: the difference is −0.001, and the CI rules out a regional advantage larger than
  about 0.007 AUC. This does not prove the gains are equal.
- Relative to the weaker baseline, long-distance traffic gains **more** (12.9 % vs. 6.7 %,
  CI of the difference just excludes 0). Together with the descriptive risk differences
  (+5.1 pp regional vs. +6.3 pp long-distance) both methods point the same way: the
  expectation "stronger in regional traffic" is **not supported**.
- The models are weak forecasters (AUC 0.61–0.72, precision about 10 %). That is fine for
  a comparison, but must not be sold as "we can predict delays".
- Associations, not causes.

## 3. Slide drafts (max. 3)

**Slide A: "Weather improves the delay prediction a little, in both traffic types"**
- Message: same model, once without and once with weather. The weather adds +0.014 AUC
  for regional and for long-distance trains.
- Figure: `final_ls_roc_curves.png` (dashed A vs. solid B per traffic type).
- Speaker line: "Balanced Random Forest, trained on two winters, tested on the third. The
  solid curve is always slightly above the dashed one, in both groups."

**Slide B: "No larger weather gain for regional trains" (core result)**
- Message: the gain is +0.014 [0.005, 0.023] regional vs. +0.014 [0.007, 0.022]
  long-distance; difference −0.001 [−0.007, +0.007]. Relative to the baseline,
  long-distance gains more. Consistent with H2.
- Figure: `final_ls_auc_gain.png`.
- Speaker line: "We resampled whole test days, because trains on the same day share the
  weather. The two intervals overlap almost completely."

**Slide C: "What the model relies on: calendar first, then precipitation"**
- Message: rush hour, hour, weekday and holidays carry most of the information;
  `precip_mm` is the strongest weather feature. Accuracy is misleading (baseline 93–96 %),
  so we report AUC, recall and precision.
- Figure: `final_ls_permutation_importance.png`, optionally `final_ls_tree_regional.png`
  (readable depth-4 tree) or `final_ls_confusion_matrices.png` for the appendix.

## 4. Assumptions and limitations

Assumptions I made (small points the brief left open):
- **Sampling:** the same share for every month (stratified by winter × month) so the
  month mix stays as in the full data; `ORDER BY service_date, trip_id, bpuic,
  sched_arr_utc` before sampling for reproducibility.
- **Missing values:** the 26 rows without `temp_c` were not drawn in the regional sample
  (0 rows dropped); the code would drop and report them.
- **`month` and `hour` as numbers**, not one-hot: trees can split numbers in any order
  and the trees stay readable. A few arrivals have `month = 4` (trains after midnight
  on 31 March), left as they are.
- **Tuning:** tree `max_depth=4` fixed (brief), `min_samples_leaf` ∈ {100, 2000} by CV;
  forest 200 trees, `max_depth` ∈ {8, 12, 16} × `min_samples_leaf` ∈ {100, 500} by CV.
  A and B tuned separately, so the gain includes re-tuning. Grid fixed before the first
  run, not widened afterwards (regional forest A chose the edge value 16).
- **Threshold 0.5** for the confusion matrices; added "precision at recall 50 %" to
  compare A and B at the same operating point.
- **`prev_dep_delay_min`:** left out completely (also no extra variant): it already
  contains part of the weather effect and would add a model the team has to explain.
- **Relative AUC gain** added as robustness check after the stats review (not in the brief).

Limitations:
- AUC gain is not an effect size; it depends on baseline AUC, delay rate and rain
  frequency.
- One test winter, and it differs: precipitation effect +3.3 / +4.3 pp in the test winter
  vs. +5.8 / +7.0 pp in training; CV AUC > test AUC partly because of this shift.
- The CI covers test-day variation only (not model refitting, not other winters).
- No control for delays brought in from outside canton ZH (only possible for
  long-distance traffic).
- Permutation importance describes the model, not causes; related features share
  importance (`is_snow` ← `precip_mm`, `temp_c`; `rush_hour` ← `hour`, `weekday`).
- The tree has only 16 distinct scores, so its "recall 50 %" threshold is approximate.

## 5. AI log entries (proposal for `docs/ai-log.md`, not added by me)

| Date | Who | Tool | Task | Result | What went wrong / what we had to fix |
|---|---|---|---|---|---|
| 2026-12-29 | LS | Claude Code | Classification notebook `05_classification_ls.ipynb`: SQL sampling per month, time split, GroupKFold CV, tree + Random Forest per traffic type with/without weather, test metrics, day-level bootstrap of the AUC gain, permutation importance, 5 figures, result CSVs, handover | used; all numbers from one fresh top-to-bottom run (deterministic, seed 42) | The first version explained `class_weight="balanced"` wrongly, called a bootstrap share a "p-value", wrote 150 instead of 151 test days, and framed the AUC gain as if it measured the delay effect itself. All found by the `stats-reviewer` agent and fixed. The reviewer also asked for train AUC, a relative AUC gain (which changed the reading: long-distance gains relatively more) and a group permutation of the weather features. A first figure title claimed "weather adds information" although the tree's CIs include 0. A typo in the Findings (accuracy range) was caught by re-checking against the CSV. |
| 2026-12-29 | LS | Claude Code (`stats-reviewer` agent) | Review of the classification notebook for leakage, CV/bootstrap design, imbalance, interpretation | used, 10 of 12 points fixed | No leakage found. Not done: Brier score / log loss (nice-to-have, open point). Suggested fixed-recall comparison was added in a simple form. |

## 6. Proposed changes to shared files (not made by me)

- `docs/project-state.md`: tick issue #21 progress; add to "Findings": "Classification
  (test winter 2025/26, Random Forest): AUC gain from weather +0.014 regional
  [+0.005, +0.023] vs. +0.014 long-distance [+0.007, +0.022], difference −0.001
  [−0.007, +0.007]; relative gain larger for long-distance (12.9 % vs. 6.7 %)." Change
  log line for 2026-12-29 LS.
- `docs/research-design.md`, section 3 "Model part": the prediction "the gain is larger
  for regional traffic" should get the result next to it; replace "e.g. last weeks as
  test set" by "last winter (2025/26) as test set"; add the relative AUC gain as
  robustness check. Section 4 table, row "Model": add "observed: no difference".
- `docs/ai-log.md`: the two rows in section 5.
- `.gitignore`: nothing needed (`results/ls/*.csv` are small and meant to be committed).
- Presentation (`.pptx`, via issue #13): the 3 slides above; the appendix needs a
  screenshot of the model part for the "modeling / model evaluation" points.

## 7. Open points for the team

1. **Wording in the slides and the report:** H2 and the model now both say "not stronger
   for regional". The concept slides said we *expect* "regional stronger". The final
   story must say clearly that the expectation was not confirmed (that is a valid result).
2. **H2 test (role C/ER):** align the final H2 numbers with this notebook (same test
   period? H2 uses all three winters).
3. **Robustness idea:** classification with `delay_gain_min > 0` as target (delay gained
   inside ZH) would remove delays brought in from outside. Decision needed, not done.
4. **Brier score / log loss** as a second threshold-free measure (reviewer nice-to-have).
5. **PostgreSQL:** the notebook only uses standard SQL via `src/db.query()`; it should run
   unchanged on PostgreSQL, but this was **not tested** (SQLite only).
6. Run time: about 12 minutes on a 12-core Mac (most of it the grid search and the
   bootstrap).

## 8. Einfache Erklärung der Methoden (Deutsch, für das Video)

**Was die Modelle tun.** Jedes Modell bekommt pro Ankunft ein paar Angaben
(Stunde, Wochentag, Hauptverkehrszeit, Feiertag, Monat, in Variante B dazu Niederschlag,
Temperatur und Schnee) und schätzt daraus die Wahrscheinlichkeit, dass der Zug ≥ 3 Min.
zu spät ankommt. Wir vergleichen nicht, wie gut die Modelle absolut sind, sondern **wie
viel besser** sie werden, wenn das Wetter dazukommt, und ob dieser Zuwachs im
Regionalverkehr grösser ist.

**Classification Tree.** Ein Baum aus Ja/Nein-Fragen, z. B. «Ist Hauptverkehrszeit?»,
dann «Hat es in der letzten Stunde geregnet?». Am Ende jedes Pfads steht ein Blatt mit
einem Anteil verspäteter Züge. Der Algorithmus wählt bei jeder Verzweigung die Frage,
welche die Gruppen am saubersten in «pünktlich» und «verspätet» trennt. Wir begrenzen die
Tiefe auf 4 Fragen, damit man den Baum auf einer Folie zeigen und erklären kann.

**Random Forest.** 200 Bäume, jeder auf einer zufälligen Stichprobe der Zeilen, und bei
jeder Verzweigung darf er nur einen zufälligen Teil der Variablen anschauen. Am Schluss
wird der Durchschnitt der 200 Bäume genommen. Das ist meist genauer und stabiler als ein
einzelner Baum, dafür kann man ihn nicht mehr als ein Bild lesen.

**class_weight = "balanced".** Nur etwa 4–8 % der Ankünfte sind verspätet. Ohne
Gewichtung lernt ein Modell am bequemsten «immer pünktlich» und hat trotzdem 93–96 %
Accuracy. Mit der Gewichtung zählen die wenigen verspäteten Fälle zusammen gleich viel
wie alle pünktlichen. Darum zeigt die Wurzel des Baums 50/50.

**Zeitlicher Train/Test-Split.** Gelernt wird auf den Wintern 2023/24 und 2024/25,
geprüft auf dem Winter 2025/26, den das Modell nie gesehen hat. So prüfen wir, ob das
Gelernte auf einen neuen Winter übertragbar ist, und das Modell kann sich nicht das
Wetter eines bestimmten Testtags merken.

**Cross-Validation mit GroupKFold nach Tag.** Für die Wahl der wenigen Einstellungen
(Baumtiefe beim Forest, Mindestgrösse der Blätter) teilen wir nur das Training in 5 Teile,
trainieren auf 4 und prüfen auf dem 5., fünfmal. «Group» heisst: ein ganzer Tag liegt
immer im gleichen Teil, weil alle Züge eines Tags dasselbe Wetter haben. Sonst wäre die
Prüfung zu optimistisch.

**Confusion Matrix.** Eine 2×2-Tabelle: wahr pünktlich / wahr verspätet gegen
vorhergesagt pünktlich / vorhergesagt verspätet. Daraus kommen:
- **Recall:** Von allen wirklich verspäteten Ankünften, wie viele hat das Modell erkannt?
- **Precision:** Von allen Ankünften, die das Modell als «verspätet» markiert, wie viele
  waren es wirklich?
- **F1:** ein gemeinsamer Wert aus Precision und Recall.
- **Accuracy:** Anteil aller richtigen Vorhersagen. Täuscht hier, weil «immer pünktlich»
  schon 93–96 % erreicht (Mehrheitsklassen-Baseline).

**ROC-Kurve und ROC-AUC.** Die Kurve zeigt für alle möglichen Schwellenwerte, wie viele
Verspätungen man erkennt (Recall) und wie viele pünktliche Züge man dafür fälschlich
markiert. Die AUC ist die Fläche darunter. Anschaulich: die Wahrscheinlichkeit, dass das
Modell einer zufällig gewählten verspäteten Ankunft ein höheres Risiko gibt als einer
zufällig gewählten pünktlichen. 0.5 = Raten, 1.0 = perfekt. Sie hängt nicht vom
Schwellenwert ab, deshalb ist sie unser Hauptmass.

**AUC-Gewinn B − A.** AUC mit Wetter minus AUC ohne Wetter. Weil sich A und B nur im
Wetter unterscheiden, misst das, wie viel zusätzliche Information das Wetter liefert.

**Bootstrap über Testtage.** Um zu sehen, wie sicher der Gewinn ist, ziehen wir 1'000-mal
151 Testtage mit Zurücklegen, berechnen den Gewinn neu und nehmen die mittleren 95 % der
Werte als Konfidenzintervall. Wir ziehen ganze Tage statt einzelner Zeilen, weil die Züge
eines Tags nicht unabhängig sind (gleiches Wetter, gleiche Störungen). Für beide
Verkehrsarten werden dieselben Tage gezogen, darum bekommen wir auch ein Intervall für die
**Differenz** der Gewinne.

**Permutation Importance.** Wir mischen eine Variable im Testset zufällig durch und
schauen, wie stark die AUC sinkt. Sinkt sie stark, hat sich das Modell auf diese Variable
gestützt. Das zeigt, was das Modell nutzt, **nicht** was Verspätungen verursacht.

### 5 wahrscheinliche Dozentenfragen mit Antwort

**1. «Warum ist die Accuracy Ihres Modells tiefer als die eines Modells, das immer
‹pünktlich› sagt?»**
Weil nur 4.3 % (regional) bzw. 7.4 % (Fernverkehr) der Testankünfte verspätet sind.
«Immer pünktlich» erreicht damit 95.7 % bzw. 92.6 % Accuracy, findet aber keine einzige
Verspätung. Unser Modell gewichtet die seltenen Verspätungen stärker und markiert darum
viele Züge als «verspätet»: Recall rund 58 % bzw. 48 %, dafür sinkt die Accuracy. Deshalb
vergleichen wir mit ROC-AUC, Recall und Precision, nicht mit Accuracy.

**2. «Ihr AUC ist nur 0.72 bzw. 0.63. Ist das Modell nicht schlecht?»**
Als Vorhersagewerkzeug ja, das sagen wir offen (Precision um 10 %). Das Ziel ist aber
nicht die beste Vorhersage, sondern der **Vergleich**: Wie viel besser wird dasselbe
Modell, wenn man das Wetter dazugibt, und ist dieser Zuwachs regional grösser? Dafür
reicht ein mässig gutes Modell, solange A und B gleich behandelt werden. Die meisten
Verspätungsursachen (Störungen, Bauarbeiten, Folgeverspätungen) sind in unseren Variablen
gar nicht enthalten.

**3. «Warum haben Sie zeitlich gesplittet und nicht zufällig?»**
Bei einem zufälligen Split lägen Züge desselben Tags im Training und im Test. Sie haben
dasselbe Wetter und dieselben Störungen, das Modell könnte sich den Tag merken und würde
zu gut aussehen. Mit dem letzten Winter als Test prüfen wir ehrlich, ob das Gelernte auf
einen neuen Winter übertragbar ist. Aus demselben Grund nutzen wir in der
Cross-Validation GroupKFold nach Tag und im Bootstrap ganze Tage.

**4. «Warum haben Sie die Verspätung an der vorherigen Haltestelle nicht verwendet? Die
sagt doch viel voraus.»**
Weil sie das Wetter schon enthält: Hat es geregnet und war der Zug deshalb schon vorher
verspätet, steckt der Wettereffekt in dieser Variable. Dann würde das Modell den
Wettereffekt der Vorverspätung zuschreiben, und wir würden genau das unterschätzen, was
wir messen wollen. `entry_delay_min` fehlt bei 60 % der S-Bahn-Ankünfte und würde nur
einer Gruppe helfen. `arr_delay_min` und `delay_gain_min` enthalten die Antwort selbst
(Leakage).

**5. «Was heisst es, dass der Gewinn in beiden Gruppen gleich gross ist? Widerspricht das
Ihrer Hypothese?»**
Wir finden keinen Hinweis, dass das Wetter im Regionalverkehr **mehr Vorhersage-
information** liefert: Die Differenz der AUC-Gewinne ist praktisch null, und das
95 %-Intervall schliesst Unterschiede grösser als etwa 0.007 aus. «Gleich» beweisen wir
damit nicht. Das passt zur Hauptanalyse (H2): Dort ist der absolute Effekt im
Fernverkehr sogar grösser. Unsere Erwartung «regional stärker» wird also von beiden
Methoden nicht gestützt. Und: Das ist Korrelation, keine Kausalität. Das Modell zeigt,
dass Wetter mit Verspätungen zusammenhängt, nicht dass es sie verursacht.
