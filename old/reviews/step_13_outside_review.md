Step 13 review: answers to Q1 to Q3

Summary. Four of the five headline sentences need small changes, and one parenthetical may be factually wrong.

The most important fix is in who-did-what. The "outside reviewer" is me, an AI assistant in a separate conversation. TR-C4 requires stating how AI was used, so the report must say that plainly. Judges reading "outside reviewer" will assume a human expert.

On the 4-page cuts, two items should come back as one sentence each: the rotation-seed sensitivity, because it bears on the headline estimate, and the scoreboard counts split into blind and seen predictions.

Q1. Which sentences overclaim

All five need adjustment, the agent's three plus two more.

1. "Two classical kernels with no circuit reproduce the quantum kernels in AUC." [FIX] It has two problems:

"With no circuit" is not true of the Heisenberg control. Its 30 × 10 matrix A comes from finite differences of the circuit's own features. Only zz-fid's Fisher metric is computed without the circuit.
It holds for heis-proj only at t ≤ 0.05. At the headline t = 0.1, the control is better by 0.009.

Suggested:

"Two classical Gaussian kernels match the quantum kernels in AUC (Figure 2): for ZZ, an RBF with the circuit's Fisher metric, computed analytically; for the Heisenberg kernel at t ≤ 0.05, an RBF on a fixed linear projection taken from the circuit. At the headline t = 0.1, the classical control does slightly better."

Check the parenthetical "(Gram matrices were compared only for ZZ.)". H2(f) also compared the angle kernel's Gram with an RBF Gram (correlation 0.999999). If the angle kernel appears in the report, the parenthetical is wrong.

2. E2 heading, "the quantum kernels behave as classical Gaussians". [FIX] Use: "Tuned quantum kernels match classical Gaussian controls". It's shorter, it names what was tested, and "match" doesn't claim identity.

3. "Why: … each quantum kernel acts as a classical Gaussian … Bandwidth matters; entanglement does not." [FIX] "Entanglement does not" is false as written. In the VQC, removing the CNOTs moved AUC by 0.081, so entanglement mattered there, by slowing training. For the kernels, the evidence is that entanglement improved nothing, which is narrower than "doesn't matter". Suggested:

"Why: at the tuned scale, the quantum kernels are matched by classical Gaussians with a circuit-set metric. Bandwidth decided accuracy; entanglement improved no kernel (all within 0.01, the unentangled map slightly ahead) and slowed VQC training."

4. "Helps: not in accuracy. The one design gain is cost: … about 133 times fewer circuits." [FIX] Add the comparator and the classical context:

"Helps: not in accuracy. Among the quantum kernels, the projected design needs about 133 times fewer training circuits than compute-uncompute fidelity estimation, and is 0.03 to 0.04 AUC better at equal total shots (simulated). Exact RBF needs no shots and beats both."

5. "equivalent to RBF within ±0.02: Δ −0.0041 [−0.0147, +0.0064]". Minor. Lead with the interval, since it is the primary readout, and note that the margin was chosen after the pilot:

"heis-proj differs from RBF by Δ −0.0041 [−0.0147, +0.0064], which is equivalent at the ±0.02 margin (set after the pilot, disclosed) and at any margin down to ±0.015."

Q2. AI use and who-did-what

[FIX] Name the outside reviewer as an AI. Suggested:

"Outside reviewer: an AI assistant (Claude, by Anthropic) in a separate conversation, given the competition documents and each step's questions. It reviewed every step, proposed controls and checks, and wrote scored predictions. Its suggestions were adopted or rejected by the build agent, with Kareem holding a veto."

Name the build agent's tool and model too. "How you used AI tools" is explicitly scored. Leave Kareem as the only human named.

Statements only you can verify. I can't confirm these. Each must be literally true:

"Set the project and its protocol." Did you write the Technical Requirements and the kit, or did an AI draft them for your approval? If the latter, say "commissioned and approved the protocol".
"Relayed and answered the reviews." If you relayed my answers rather than writing your own, "answered" overstates your role. Say "relayed the reviews and decided where the reviewer and the agent disagreed", if that is what happened.
"Ran the setup and timing on the judging laptop." Only if Step 12 has actually been completed on that laptop. If not, remove it or change the tense before submission.
"Approves the final claims and wording." Fine as a commitment, provided you read the final PDF before submitting.

Credit the papers you brought in. You supplied the Bowles et al. and Yu et al. papers that shaped the headline-model choice and the false-positive test. That is a real contribution and belongs on your list.

Q3. Content cut to fit 4 pages

Bring back, one sentence each:

Rotation-seed sensitivity. "Across three fixed rotation draws, heis-proj's AUC moved by −0.012 to +0.003 (5 folds each), about the size of the headline CI's half-width." Leaving out something that bears on the headline estimate is the one cut a judge could call selective.
Scoreboard. "Of 74 pre-registered predictions, [n] were confirmed, [n] refuted, [n] inconclusive and [n] uninformative; among blind predictions, [n] of [n] were confirmed." Fill in the counts after the Gate C re-score. This one sentence is the clearest Depth of insight evidence in the project.
Stability. "No conclusion changed on a re-partition into new folds (20 comparisons); this was not a replication on new rows."
Concentration. If the E3 figure stays out, keep one sentence with numbers: the off-diagonal mean fell from 0.30 to 0.0018 from n = 2 to 10, while the AUC shortfall was already 0.13 at n = 2.

Can stay out: the trainable-kernel figure (one sentence on the null result is enough), the full stability table, and the E3 figure if the sentence above is in.

To make room: shorten the VQC passage to two sentences, drop the low-FPR ROC inset from Figure 1 if the TPR numbers are in the text, and compress the equal-shots paragraph to the one sentence suggested in Q1.

KNN vs RBF with no p-value is fine. Add once: "Reference rows (logistic regression, KNN, VQC) are descriptive; only the pre-registered pair is tested."

Font: Liberation Serif is one of the listed fallbacks in your document style, so it is acceptable