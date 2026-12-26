# Training and held-out tests

[Overview](README.md) · [Study record](plan.md) · [Proofs](mathematics.md) · [Reproduce](reproduce.md)

All data are simulated. The observer in this experiment must select a small message from the initial state of the massive bodies to help decide the starting side of the small body. The target projection and the error budgets are supplied. The network must learn what to encode in the message. We knew a direction bit from the earlier study. We did not supply its definition, values or labels to the learner.

## 1. What the learner receives

The [simulator](world.py) draws independent eccentricities uniform on [0,0.0214] and initial eccentric anomalies uniform on [0,2π]. The two bodies' positions and velocities are reported in a frame with uniform orientation, equally likely handedness, and uniform offsets in [−0.5,0.5] in each coordinate of position and velocity. An independent second binary supplies eight irrelevant readings from the same distribution. The 16 readings are permuted and signed once for each wiring. At trial time the wiring stays fixed. A change in wiring requires either a mapping or new training.

Each main training row contains only the 16 anonymous channels x, the earlier measured target excess R in units of h and the correct answer y = ±1. The 8,192 rows are unpaired. Each uses a new orbit with a randomly chosen starting side. The simulator deliberately makes these difficult cases, using the closest approaching label on that side, centre error towards the decision boundary, the opposing force correction and full adverse measurement error. Training and first calibration use exact timing. The true centre may differ from the common report. No label specifies which bit to transmit.

The [physical assumptions](mathematics.md) are used by the simulator and verifier. The learner receives no e, phase, masses, gravitational equations, coordinate grouping, direction labels, contact pairs, final target data or angular momentum. The camera measures positions and velocities already expressed in the model's nondimensional units. The investigator chose a squared activation to make relationships between channels available, and chose a one-bit output. This study did not learn which class of architecture, target measurement or simulator to use.

## 2. The learned map

[net.py](net.py) fits a surrogate for y by mean squared error,

    prediction = c R + b + ‖W x‖².

W has two rows. Each hidden neuron mixes all 16 inputs, then squares its response. For training, scale R by its training standard deviation and centre the quadratic feature columns. The bias is the fitted intercept. Add a ridge penalty of 10⁻⁸ on the squared coefficient of the scaled reading and the squared Frobenius norm of the effective quadratic matrix. Exact empirical moments allow full-batch updates with no row sampling.

For the main fit, first solve the unconstrained quadratic regression, replacing WᵀW by a general symmetric matrix. Take its two largest positive eigenvalues and eigenvectors to initialise the two rows. Fit the rows jointly with the target coefficient by L-BFGS. The regularised loss fell from about 0.08848 to 0.02696. The target coefficient is discarded at deployment. Only the sign of b + ‖W x‖² is sent. An independent set of 4,096 new orbits with both labels calibrates the target comparison for each bit. Use the midpoint of the smallest positive-class reading and largest negative-class reading in that group. No neural network is required to evaluate this final comparison.

For the compact variant, divide every entry of WᵀW and b by the largest absolute matrix entry, then round to the nearest integer. Recalibrate the target thresholds on the same calibration sample. This rounding is an explicit design choice. The matrix has two nonzero rank-one blocks after reordering. [calibrate.py](calibrate.py) extracts integer factors by rank-one subtraction, without the wiring. The [two sums](mathematics.md) come from those factors. The original compact instrument uses a zero cut on S and thresholds +0.0151686141 for the lower message and −0.0137422633 for the upper message. The later [ordered calibration](messages.md) is a separate experiment.

### Hidden wiring for audit

In physical order, the relevant binary supplies P₁ₓ,P₁ᵧ,P₂ₓ,P₂ᵧ,V₁ₓ,V₁ᵧ,V₂ₓ,V₂ᵧ followed by the same eight from the unrelated binary. The following signed one-based indices specify the 16 anonymous inputs in order. A negative index reverses the sign.

    −9, +11, −8, +5, +14, −15, −1, −10, +13, +6, −7, −12, +16, −3, +4, −2

A frame change affects the coordinates of both bodies in that frame. It does not affect the axial target reading. The [coefficient comparison](certify.py) checks the recovered matrix against the wiring. The phase and hand are never input columns.

## 3. First held-out test

[The checkpoints](data/models.json) and [size comparisons](data/sizes.json) were fixed before generating the test data. [Checksums](frozen.sha256) identify them. Each of 8,192 new orbits with uniform eccentricity and 4,096 at the limiting eccentricity supplied the four boundary labels, two extreme centres and both clock errors of ±5 × 10⁻⁹. Each reading uses the disturbance opposing the explicit integral term and worst sensor error. Every row below counts **wrong decisions** with clean binary channels. Each orbit contributes 16 dependent tests. The distribution was deliberately challenging and gives no estimate of a real-world error probability.

| Rule at 0.0095 | 131,072 uniform challenges | 65,536 at the limit |
|---|---:|---:|
| No message, common calibrated threshold | 1,390 | 3,936 |
| Affine encoder | 1,391 | 3,934 |
| One square neuron | 1,395 | 3,945 |
| Training and calibration backgrounds shuffled | 1,399 | 3,940 |
| Unconstrained quadratic regression | 0 | 0 |
| Two trained neurons | 0 | 0 |
| Compact two sums | 0 | 0 |
| Earlier direction rule | 0 | 0 |

[All scores](data/scores.csv) include how often the bit disagreed with the radial sign. The compact sensor disagreed on 40 of 8,192 uniform systems and 30 of 4,096 limiting systems. Every such decision was still correct. A separate census over all 256 labels for the first 256 uniform orbits gave no errors for the compact rule in 262,144 trials. It reuses systems from the main panel.

The table also reports random errors in the input channels and a conservative bound on how many challenges might fail within the channel-error box. The old direction rule has its own rate-error allowance. A bound that allows an error on a sampled case is inconclusive about whether the error occurs. Independently shuffling one relevant channel at a time in the compact rule caused 2,602 to 2,769 errors per 131,072 trials. Shuffling each unused channel left the answer unchanged. [Ablations](data/ablation.csv)

### A failure missed by the random test

[An adverse pose](data/adverse.json) at phase −0.0581, e = 0.0214 and t = 0.0095 changes the unrounded network's message under errors of magnitude 0.00001. It uses label 64, the upper extreme of the calibrated centre, the early clock extreme and the adverse force and measurement errors. A search varied orientation, frame offsets and an unrelated circular binary to increase the norm of the hidden responses. The fixed witness was then recomputed by interval arithmetic in [adversary.py](adversary.py). The unrounded network's signed target margin becomes negative. The compact implementation retains a positive margin above 0.029 h. The universal certificate applies to the compact implementation only.

For that check, the actual time is t′ and the fixed projection weight is ℓ. The kernel is (t′/2−u) + (t′/2−ℓ). Integrate the first term against the derivative of the background as in the earlier proof, add the constant multiple of the integrated background, and integrate the absolute original kernel against 0.001 times the force magnitude. The latter term is attained by the chosen force error switching at t′−ℓ. The calculation splits there, with 512 time subintervals on each side.

### Moving the same instrument in time

At 0.0094 the compact fit passed the two panels unchanged. At 0.00952, with a clock tolerance of 3 × 10⁻¹⁰, the uniform test still passed. The limiting test had **one** compact error and **twelve** unrounded network errors on clean channels. The earlier bit and quadratic regression had none on these panels. The single compact failure at phase 6.252782838537427 has a verified negative margin. See [the hardest examples](data/hardest.csv) and [independent integrations](data/integrations.csv). The 21 recorded minima were recomputed in eccentric anomaly using adaptive DOP853 with restarts. The largest change from the fixed-grid calculation was below 2.1 × 10⁻¹² h. The adverse pose was checked separately by the same adaptive integrator. [Subsequent calibration](messages.md) kept these failures in the record and used new data.

## 4. What deserves credit?

Ordinary quadratic regression performed well. The spectral initialisation alone already recovered the same compact rule after rounding, with zero compact errors on the two main panels. Before rounding, that initialisation had eight errors at the eccentricity limit. We have no evidence that a neural optimiser is necessary for discovery.

In a retrospective comparison, [attribution.py](attribution.py) trained networks from random weights with no regression initialisation. Their positive and negative squared outputs have fixed signs. For signed networks the compact candidate uses the two leading positive eigendirections of their learned matrix, a recentred intercept, the same rounding and the same decoder calibration. The first row rounds the two-unit fit directly. The same 16 seeds, observations and scoring panels were reused.

| Random square units | Runs with zero raw errors on both panels | Runs recovering the integer rule | Optimiser reported convergence |
|---|---:|---:|---:|
| [2 positive](data/attribution.csv) | 0/16 | 0/16 | 16/16 |
| [2 positive, 2 negative](data/attribution2.csv) | 7/16 | 2/16 | 14/16 |
| [4 positive, 4 negative](data/attribution4.csv) | 16/16 | 4/16 | 0/16 |
| [16 positive, 16 negative](data/attribution16.csv) | 16/16 | 16/16 | 0/16 |

The two widest experiments reached the 2,400-iteration limit. These are checkpoint results. They show a difference between the complexity of a sensor and the difficulty of learning it. The comparisons do not prove that extra width is required for training.

Finally, [eight new wirings](data/sizes_test.csv) used nested training samples and 4,096 calibration systems per wiring. At sizes 64, 128, 256, 512, 1,024, 2,048 and 8,192 the exact compact identity was recovered in 0, 0, 8, 7, 8, 8 and 8 runs out of eight. All recovered identities also passed the continuous verification with their individual thresholds. The miss at 512 and the much larger calibration budget rule out treating 256 as a minimum data requirement.
