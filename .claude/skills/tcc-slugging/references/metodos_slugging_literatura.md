# Literature methods — what works and what doesn't (Severe Slugging)

Synthesis of 9 recent studies on identification/detection/prediction and mitigation of offshore Severe Slugging. A **methods brain**: what the literature shows **works**, what **doesn't**, and the best to leverage for our problem (prognosis + persona). Full citations in [bibliografia](bibliografia.md).

## 1. Data-driven methods that WORK (detection/identification)

| Study | Method | Data | Result | Lesson for us |
|-------|--------|------|--------|---------------|
| **Bayazitova et al. (2024)** | RNN **LSTM + GRU** + **Genetic Algorithm** for hyperparameter tuning | **3W** (21 wells) | **2 stacked GRU, F1 = 0.97** (beats Turan&Jaschke 2021, Santos 2021, Gatta 2022) | Validates LSTM; **test GRU too** (competitive and cheaper). GA is a strong alternative to Optuna. |
| **De Maman et al. (2024)** (UFRGS+Petrobras) | Unsupervised: **SOM vs GTM** (maps) for **early detection** in closed loop | FOWM (simulated) + real | **GTM > SOM** (better orientation/prediction, easier to tune) | Unsupervised helps when labels are scarce (our case). PDG and choke are central to control. |
| **Xu et al. (2023)** | **Signal selection** + feature extraction + classifier; **use only the liquid-accumulation stage** for early detection; **PCA** | Experimental (S-riser) | **90%** accuracy with **top-of-riser** signals at **37.2 s** sampling | Signal/location selection matters a lot; early detection via the accumulation stage = precursor (our prognosis). |
| **Casolo (2022)** (Cognite/NorwAI) | **Topological Data Analysis (TDA)**: Takens embedding + persistent homology on pressure signals → topological features → supervised ML | Real + simulated | Accurately identifies slugging and classifies regimes | **Advanced feature engineering** alternative to statistics (mean/std/…). A possible differentiator. |

**Common pattern:** the **pressure signals** (bottomhole/PDG, top of riser, upstream of the choke) and **differential pressure** are the most informative. Feature engineering ranges from simple statistics → wavelets (time-frequency) → TDA (topological).

## 2. What does NOT work well / pitfalls (from the literature itself)

- **Physics (model-based) approaches need facility/operating data that is almost never available offshore** (Pedersen et al., 2017). → **justifies the data-driven approach** (ours).
- **Anti-slug control still has robustness problems** and often **reduces production** while stabilizing (Pedersen 2017). → this is why we leave **mitigation as future work**; it is genuinely hard.
- **PDG is pointed to as the BEST signal for anti-slug control** (Diehl 2019, via De Maman 2024) — BUT in the **3W the real PDGs are mostly dead/frozen at zero** (our finding). ⚠️ Important tension: physically the best sensor, but in our data it's unusable in the real normal wells → cannot rely on it. See [armadilhas_comuns](armadilhas_comuns.md).
- **High aggregate F1 (0.97; 0.95) is DETECTION across all classes** → **not directly comparable** to our specific slugging prognosis (same caveat as [tcc-bibliografia](../../tcc-bibliografia/SKILL.md)).

## 3. Physics to ground the PERSONA (generalizable characteristics)

- **Bøe criterion (1981)** (via Nair/Sarica 2018): slugging occurs when the **rate of pressure increase at the riser base** (liquid/hydrostatic column) **exceeds the rate of pressure increase in the pipeline** (gas compression). Criterion < 1 → slugging expected. → this **physically grounds our GRADIENTS** (`P-PDG − P-TPT`, `P-TPT − P-MON-CKP`) as persona features.
- **Prone regime:** slugging appears at **low/medium flow rates** and in **late-life reservoirs** (little energy to push the liquid out of the riser) — Chen 2025, Banjara/Sarica. → the **persona = low-flow / declining-pressure regime**.
- **Geometry** (downward pipeline + vertical riser, J/S shape) is a root cause — but the 3W has **no geometry**; we use **pressure signatures as a proxy**.
- **Subtypes** SS1/SS2/SS3 (slug length vs riser length) and the **4 cycle stages**: formation → production → blowout → fallback. Useful to describe the signature.

## 4. Mitigation — for FUTURE WORK (not to implement now)

Mitigation reviews (Chen 2025; Alameedy; Pedersen 2017):
- **Controlled choking** — field-proven, the main lever → connects directly with our `ABER-CKP` persona.
- **Gas lift** — suppresses slugging **and** boosts production in low-flow wells.
- **Flow conditioners / riser geometry** (design phase).
- **Foam lift** (gas wells).
- **Future:** intelligent control + sensor integration + IoT/5G for real-time monitoring → this is **exactly where our prognosis fits** (giving lead time to trigger the known mitigation).

## 5. How this hardens OUR thesis

1. **Models:** LSTM validated by the literature; **include GRU** in the comparison (competitive/cheaper). Optimization: Optuna **or** Genetic Algorithm.
2. **Features:** prioritize **pressures + gradients** (grounded in the Bøe criterion); consider **TDA/wavelets** as advanced feature engineering (a differentiator).
3. **Signal selection:** focus on the precursor (liquid-accumulation) stage = matches prognosis; PCA/selection reduces dimensionality.
4. **Persona:** physically grounded (Bøe + low-flow/declining-pressure regime) → a **generalizable** characteristic, not well-specific.
5. **Future work:** mitigation via choking/gas lift + intelligent control — our prognosis enables the action.
6. **Honesty:** the literature's high F1 is aggregate detection; always compare reporting task/dataset/version.
