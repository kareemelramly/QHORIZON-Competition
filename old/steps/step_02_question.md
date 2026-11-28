Version: 3
Changed in Step 0: pre-register primary comparison and headline config; disclose results seen before pre-registration; equivalence margin justified independently
Changed in Step 0: adds E6 clustering to the experiment map

### Goal
Fix the research question and falsifiable hypotheses, and audit the chosen dataset, before any model runs.
### Scope and deliverables
1. Data audit of the dataset decided in Step 1: size, class balance, missing values, feature types, correlation heatmap (figures/), components needed for 80/90/95% variance if PCA is used.
2. One research question, form: "Under what conditions does a quantum model match or fall short of classical models on this data, and why?" plus 3 to 4 hypotheses, each mapped to exactly one experiment: E1 main comparison, E2 entanglement/encoding ablation, E3 qubit sweep + kernel concentration, E4 trainable kernel; optionally one hypothesis on E6 (quantum-kernel clustering vs RBF and k-means).
3. PREDICTIONS.md: predicted outcome + reasoning per hypothesis, marked "pre-registered, <timestamp>". Include a section "Reviewer predictions" and ask the reviewer to fill it. Also pre-register: (a) the single primary comparison and primary test; (b) how the headline quantum configuration is chosen (inside training folds only); (c) if an equivalence test (TOST) is used, its margin with a justification independent of any results seen (e.g. tied to probe fold std or a domain-meaningful difference). A section "Results seen before pre-registration" lists every number already observed on this dataset (Step 1 probe) and marks predictions it could have influenced.
4. Three-sentence "why this dataset" text for the slides.
### Constraints
- No model training. Predictions must state a direction or threshold.
### Acceptance criteria
- Every hypothesis maps to one experiment; PREDICTIONS.md timestamped.
### Verification
- Class counts sum to the dataset size.
### Review questions
1. Can you defend this research question out loud in one sentence?
2. Are the predictions bold enough to be proven wrong?
3. Add your own predictions in PREDICTIONS.md; disagreements with the agent are kept side by side.
