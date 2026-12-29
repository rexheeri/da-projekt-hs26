# Handover LS: classification (issue #21)

Branch `ls-models` · notebook `notebooks/05_classification_ls.ipynb` · numbers in
`results/ls/*.csv` · figures `presentation/figures/final_ls_*.png` · date 2026-12-29.
All numbers are from the test winter 2025/26 unless stated otherwise. Data: release
`data-v1` (450 of 454 days), SQLite. Revised 2026-12-29 after the team review.

## 1. Key results

Setup: per traffic type a sample of ≤ 600,000 arrivals (regional 599,991 = 6.3 % random
sample, stratified by month; long-distance all 590,235), loaded month by month via
`src/db.query()`. Train = winters 2023/24 + 2024/25, test = 2025/26 (151 days). CV only
in training, `GroupKFold(5)` by `service_date`. Variant A = `hour, weekday, rush_hour,
holiday, month`; B = A + `precip_mm, temp_c, is_snow`. `class_weight="balanced"`.

**Core result: AUC gain from weather (B − A), 95 % CI from a bootstrap over test days
(1,000 draws, same days for both traffic types)**

| Model | Traffic type | AUC A | AUC B | Gain B − A [95 % CI] | CI includes 0? |
|---|---|---|---|---|---|
| Random Forest | regional | 0.704 | 0.718 | **+0.014** [+0.005, +0.023] | no |
| Random Forest | long-distance | 0.611 | 0.626 | **+0.014** [+0.007, +0.022] | no |
| Random Forest | regional − long-distance | | | **−0.001** [−0.007, +0.007] | yes |
| Tree (depth 4) | regional | 0.684 | 0.691 | +0.006 [−0.003, +0.016] | **yes** |
| Tree (depth 4) | long-distance | 0.584 | 0.591 | +0.007 [−0.001, +0.017] | **yes** |
| Tree (depth 4) | regional − long-distance | | | −0.001 [−0.013, +0.010] | yes |

"Weather improves the prediction" therefore holds for the **Random Forest only**; for the
depth-4 tree both CIs include 0.

**Test measures (threshold 0.5)**

| Model | Type | Var. | ROC-AUC | Accuracy | Majority baseline | Precision | Recall | F1 | Precision at recall 50 % |
|---|---|---|---|---|---|---|---|---|---|
| Forest | regional | A | 0.704 | 0.710 | 0.957 | 0.085 | 0.593 | 0.149 | 0.102 |
| Forest | regional | B | 0.718 | 0.747 | 0.957 | 0.095 | 0.576 | 0.163 | 0.107 |
| Forest | long-distance | A | 0.611 | 0.662 | 0.926 | 0.106 | 0.478 | 0.173 | 0.104 |
| Forest | long-distance | B | 0.626 | 0.687 | 0.926 | 0.114 | 0.477 | 0.184 | 0.112 |
| Tree | regional | A | 0.684 | 0.609 | 0.957 | 0.069 | 0.647 | 0.124 | 0.069 |
| Tree | regional | B | 0.691 | 0.725 | 0.957 | 0.088 | 0.580 | 0.153 | 0.099 |
| Tree | long-distance | A | 0.584 | 0.708 | 0.926 | 0.102 | 0.376 | 0.160 | 0.088 |
| Tree | long-distance | B | 0.591 | 0.587 | 0.926 | 0.093 | 0.524 | 0.158 | 0.093 |

Delay rate in the test winter: regional 4.3 %, long-distance 7.4 %.
Train / CV / test AUC (forest B): regional 0.790 / 0.740 / 0.718, long-distance
0.700 / 0.672 / 0.626.

**Permutation importance (forest B, test set, drop in AUC)**: regional `rush_hour` 0.071,
`hour` 0.033, `weekday` 0.028, `holiday` 0.027, `precip_mm` 0.020, `month` 0.016,
`temp_c` 0.009, `is_snow` 0.000. Long-distance `hour` 0.027, `weekday` 0.023, `holiday`
0.022, `precip_mm` 0.019, `month` 0.015, `rush_hour` 0.014, `temp_c` 0.011, `is_snow`
0.000. All three weather columns shuffled together: regional 0.027, long-distance 0.030.

## 2. What it means for the research question

- In the **Random Forest**, weather features improve the prediction of `delayed` in both
  traffic types, by a small and almost identical absolute amount (+0.014 AUC each). The
  depth-4 tree shows no clear gain (both CIs include 0).
- There is **no evidence** that weather adds more predictive information for regional
  trains: the difference is −0.001, and the CI rules out a regional advantage larger than
  about 0.007 AUC. This does not prove the gains are equal.
- So the classification part **does not support the expectation of a larger effect in
  regional traffic**. For context, the descriptive delay-rate differences (precipitation
  vs. dry, full period, no controls) are +5.1 pp regional and +6.3 pp long-distance. The
  H2 test (ER) is not available yet; this handover makes no claim about its result.
- The models are weak forecasters (AUC 0.58–0.72, precision about 10 %). That is fine for
  a comparison, but must not be sold as "we can predict delays".
- Associations, not causes.

## 3. Slide drafts (2 main slides, 2:50 speaking time together)

Use the slide versions of the figures (`final_ls_slide_*.png`: no title, 15 pt text in
the figure). Insert them at least 23 cm wide so the text stays at about 12 pt or more.

**Main slide 1 (about 1:30): "Weather improves the prediction a little, but not more for
regional trains"**
- Figure: `final_ls_slide_auc_gain.png`.
- Bullets on the slide (max. 3):
  - Same model, with vs. without weather; trained on 2 winters, tested on the third
  - Random Forest: +0.014 AUC regional and +0.014 long-distance; difference −0.001
    [−0.007, +0.007]
  - Tree (depth 4): CIs include 0, no clear gain
- Speaker text (about 200 words): "To check the research question with a second method,
  we trained the same model twice for each traffic type: once with the calendar only
  (hour, weekday, rush hour, holiday, month) and once with the weather added. We trained on
  the first two winters and tested on the winter 2025/26, which the model had never seen.
  The question is: how much better does the model get when it knows the weather? We
  measure that with the ROC-AUC. In the Random Forest, the weather adds 0.014 for regional
  trains and 0.014 for long-distance trains. The intervals come from a bootstrap over whole
  test days, because all trains on one day share the same weather. Both intervals are
  above zero, so the forest really uses the weather. The simple tree with depth 4 shows no
  clear gain. The key number is the difference: minus 0.001, with an interval from minus
  0.007 to plus 0.007. So we find no evidence that weather adds more information for
  regional trains. This does not support our expectation of a larger effect in regional
  traffic. It fits the descriptive delay rates, where the difference was 5.1 percentage
  points regional and 6.3 long-distance."

**Main slide 2 (about 1:20): "What the model relies on: calendar first, then
precipitation"**
- Figures: `final_ls_slide_permutation_importance.png` (main),
  `final_ls_slide_confusion_B.png` (small, or as a build step).
- Bullets on the slide (max. 3):
  - Rush hour, hour, weekday, holidays matter most; `precip_mm` is the strongest weather
    feature
  - Accuracy trap: "always on time" = 95.7 % / 92.6 % accuracy, finds no delay at all
  - Our forest: recall 58 % / 48 %, precision 10 % / 11 %: a weak forecast, fine for a
    comparison
- Speaker text (about 180 words): "Which information does the forest use? We shuffle one
  feature at a time in the test set and see how much the AUC drops. For regional trains,
  rush hour is by far the most important. For long-distance trains, hour, weekday and
  holidays. Among the weather features, the precipitation amount matters most. Snow adds
  nothing on top, because it is defined from precipitation and temperature. This shows what
  the model uses, not what causes delays. Now the measures. Only about 4 % of regional and
  7 % of long-distance arrivals are delayed. A model that always says 'on time' is right
  95.7 or 92.6 % of the time, and finds not a single delay. That is why accuracy is
  misleading here. We weight the rare delays more. Our forest finds 58 % of the regional
  and 48 % of the long-distance delays, but only about one in ten alarms is a real delay.
  As a forecast that is weak, and we say so. For our comparison it is enough, because both
  variants are treated the same way."

**Appendix (no speaking time)**
- `final_ls_slide_roc_curves.png` (ROC curves, A dashed vs. B solid)
- `final_ls_slide_tree_depth2.png` (first 2 levels of the regional tree) and the full
  depth-4 tree `final_ls_tree_regional.png`
- `final_ls_confusion_matrices.png` (A and B), the full test-measure table of section 1
- Exploratory relative AUC gain (section 4)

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

**Exploratory, added after the review (appendix only, not a core result): relative AUC
gain** = (AUC_B − AUC_A) / (AUC_A − 0.5), the gain relative to how far the controls-only
model is above guessing. It was not planned before the first run.

| Model | Traffic type | Relative gain [95 % CI] |
|---|---|---|
| Random Forest | regional | 6.7 % [2.4, 11.6] |
| Random Forest | long-distance | 12.9 % [6.3, 20.7] |
| Random Forest | regional − long-distance | −6.2 pp [−12.4, −0.4] |
| Tree (depth 4) | regional | 3.4 % [−1.6, 9.3] |
| Tree (depth 4) | long-distance | 8.7 % [−1.6, 21.6] |
| Tree (depth 4) | regional − long-distance | −5.3 pp [−17.4, +4.6] |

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
| 2026-12-29 | LS | Claude Code | Classification notebook `05_classification_ls.ipynb`: SQL sampling per month, time split, GroupKFold CV, tree + Random Forest per traffic type with/without weather, test metrics, day-level bootstrap of the AUC gain, permutation importance, figures, result CSVs, handover | used; all numbers from one fresh top-to-bottom run (deterministic, seed 42) | The first version explained `class_weight="balanced"` wrongly, called a bootstrap share a "p-value", wrote 150 instead of 151 test days, and framed the AUC gain as if it measured the delay effect itself (all found by the `stats-reviewer` agent and fixed). A first figure title claimed "weather adds information" although the tree's CIs include 0. Team review then found more: the handover called the result "consistent with H2" (wrong: H2 expects a larger regional effect) and referred to an H2 test result that does not exist yet; "weather improves the prediction" was not limited to the Random Forest; the relative AUC gain, added after the review, was presented as a core result; two AUCs were rounded from already rounded output (0.705/0.612 instead of 0.704/0.611). All corrected; numbers in the handover are now checked by script against `results/ls/*.csv`. |
| 2026-12-29 | LS | Claude Code (`stats-reviewer` agent) | Review of the classification notebook for leakage, CV/bootstrap design, imbalance, interpretation | used, 10 of 12 points fixed | No leakage found. Not done: Brier score / log loss (decided: not done). Suggested fixed-recall comparison was added in a simple form. Its suggestion of a relative AUC gain is kept only as an exploratory appendix result. |

## 6. Proposed changes to shared files (not made by me)

- `docs/project-state.md`: tick issue #21 progress; add to "Findings": "Classification
  (test winter 2025/26, Random Forest): AUC gain from weather +0.014 regional
  [+0.005, +0.023] vs. +0.014 long-distance [+0.007, +0.022], difference −0.001
  [−0.007, +0.007]; depth-4 tree: no clear gain (CIs include 0)." Change log line for
  2026-12-29 LS.
- `docs/research-design.md`, section 3 "Model part": the prediction "the gain is larger
  for regional traffic" should get the result next to it; replace "e.g. last weeks as
  test set" by "last winter (2025/26) as test set". Section 4 table, row "Model": add
  "observed: no difference".
- `docs/ai-log.md`: the two rows in section 5.
- `.gitignore`: nothing needed (`results/ls/*.csv` are small and meant to be committed).
- Presentation (`.pptx`, Levin only, via issue #13): the 2 main slides above and the
  appendix figures; the appendix needs a screenshot of the model part for the
  "modeling / model evaluation" points.

## 7. Open points for the team

1. **Wording in the slides and the report:** the concept slides said we *expect* "regional
   stronger". The classification does not support that. The final story must say so
   clearly (a valid result). Do not quote an H2 test result until ER's test is done.
2. **H2 test (ER):** once available, check that the slides use the same wording for both
   methods (H2 uses all three winters, the classification tests on 2025/26 only).
3. **Classification with `delay_gain_min > 0` as target:** decided: not done.
4. **Brier score / log loss:** decided: not done.
5. **PostgreSQL:** the notebook only uses standard SQL via `src/db.query()`; it should run
   unchanged on PostgreSQL, but this was **not tested** (SQLite only).
6. Run time: about 13 minutes on a 12-core Mac (most of it the grid search and the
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
Wichtig: Nur beim Random Forest ist der Gewinn klar über null. Beim Baum mit Tiefe 4
enthält das 95 %-Intervall in beiden Verkehrsarten die 0.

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

**5. «Was heisst es, dass der Gewinn in beiden Gruppen fast gleich gross ist?
Widerspricht das Ihrer Erwartung?»**
Wir finden keinen Hinweis, dass das Wetter im Regionalverkehr **mehr Vorhersage-
information** liefert: Beim Random Forest ist die Differenz der AUC-Gewinne −0.001, und
das 95 %-Intervall [−0.007, +0.007] schliesst Unterschiede grösser als etwa 0.007 aus.
«Gleich» beweisen wir damit nicht. Unsere Erwartung «regional stärker» wird von der
Klassifikation also nicht gestützt. Das passt zu den deskriptiven Verspätungsquoten:
Bei Niederschlag steigt die Quote regional um 5.1 Prozentpunkte, im Fernverkehr um 6.3
(ohne Kontrollen, ohne Test). Den Hypothesentest zu H2 macht ER separat, dazu sagen wir
hier nichts. Und: Das ist Korrelation, keine Kausalität. Das Modell zeigt, dass Wetter
mit Verspätungen zusammenhängt, nicht dass es sie verursacht.
