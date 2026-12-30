# GS15 · Recovering a damaged prime fingerprint

21 December 2026 · [Try the offline decoder](repair.html) · [Proof](proof.md) · [Ordered prime lists](panels.csv) · [GS14](../gs14/README.md)

**Sixteen fixed prime tests are necessary and sufficient to correct any one wrong answer** in the ten-factor experiment. Eighteen tests can correct a wrong answer even when another answer is missing. They also let the decoder refuse every case with exactly two wrong answers and no missing answers.

Open the [decoder](repair.html) and try **Flip two**. The 18-prime decoder stops. Choose **18 primes · mixed damage** and **Flip + erase** to see a repair. In the opening example the reported string is `10010110?101000100`. The third answer should be 1 and the ninth should be 0. The corrected fingerprint `101101100101000100` identifies pair **1,002**.

## What the answers mean

For $u_{n+2}=18u_{n+1}-u_n$, each prime asks one question. Does it divide at least one term of the sequence? A 1 means yes and a 0 means no. Mark an unknown answer with a question mark in its original position. The list of primes is chosen before reading the answers.

We assume the source belongs to the [GS14 catalogue](../gs14/catalog.csv) with $b=11\cdot19\cdot29\cdot31\cdot41\cdot59\cdot61\cdot71\cdot79\cdot89$ and labels $b^3$ and $4b^3$. The 3,072 starts give 1,536 reflection pairs. Both members of each pair give identical answers. Moving the starting point forward also preserves every answer.

| Fixed prime tests | Minimum number of differing answers | Guaranteed recovery | Sufficient consecutive terms if observed directly |
|---|---:|---|---:|
| Original 11 | 1 | Clean record | 2,795 |
| Original 11 plus 2 | 2 | One missing | 1,053,025 |
| Redesigned 16 | 3 | One wrong or two missing | 237,941 |
| Original 11 plus 6 | 3 | One wrong or two missing | 1,053,025 |
| Redesigned 16 plus 2 | 4 | One wrong and one missing, or three missing | 302,201 |

**Which set to use.** Keep the original eleven and add two if a test occasionally fails to report. The 13-test set also flags a single wrong answer. Choose 16 for one wrong answer in a new measurement system. Choose 18 when two wrong answers are plausible and a false identification would be costly. Outside the guaranteed cases a damaged record can look like a different pair. Unknown deletions that shift later positions are outside this model.

**Observation time matters.** Waiting briefly without seeing a divisor leaves that position unknown. The last column gives a sufficient window for every prime on that row, starting at any term. With two reliable consecutive terms and the recurrence rule, the [algebraic test](proof.md#certifying-occurrence) computes each answer directly by repeated squaring. The page also accepts consecutive terms to load a known example.

## Why 15 is impossible

The catalogue splits into 512 triples. Every prime either treats the three members of each triple alike, or picks at most one member per triple. Correcting one error requires at least five questions of the second kind. Those five columns contain too few ones to fit 1,536 disjoint sets of possible single-error records into 15 bits. The [counting proof](proof.md) covers all primes. The explicit construction supplies the matching upper bound. The same argument with a different count proves that 13 is optimal for one missing answer.

Here we prove that the specific redesigned 16 need two more primes to achieve distance four. [GS16](../gs16/README.md) settles the remaining question for all lists. Its [counting proof](../gs16/optimal.pdf) shows that 18 is optimal even when all the tests can change.

If the original eleven answers have already been measured correctly, the two recording modes offer a cheaper way to protect saved data. Four ordinary check bits protect against a later single flip. A fifth gives the same damage guarantees as the 18-prime set. Computing check bits after an observation error preserves that error.

## Exhaustive checks

- In the original eleven, **15,872 of 16,896** single flips turn a valid record into another valid record. This is a count over all pairs and positions. A real error rate depends on the source and the observations.
- The 16-prime version recovered all **24,576** single flips. With two flips it returned the wrong pair in **107,520 of 184,320** cases.
- The 18-prime version recovered **470,016 of 470,016** records with one error and one erasure. It rejected **235,008 of 235,008** records with two errors and no erasures.
- Two independent occurrence calculations agreed on all **110,592** combinations of 36 primes and 3,072 starts. All 1,178,880 unordered pairs were compared for each design. The JavaScript decoder passed all 4,208,640 recovery cases across seven modes, including clean inputs.

[Checks](checks.txt) · [Recovery counts](trials.csv) · [Outside the guarantee](beyond.csv) · [Distances](distances.csv) · [Column descriptions](questions.csv) · [Fingerprints](catalogue.csv) · [Bound checks](extension.txt) · [JavaScript tests](engine.txt) · [Browser tests](browser.txt)

## Reproduce the experiment

The HTML page works on its own. For the calculations, keep the gs14 and gs15 folders side by side. From gs15, use Python 3.10 or later and Bash. Read fingerprint columns in the CSV as text to preserve leading zeros.

~~~sh
python3 -B codes.py p18 '10010110?101000100'
bash replay.sh
~~~

The replay rebuilds and compares the catalogue, counts, construction checks and page in a temporary folder. Append any of the following flags.

- `--search` repeats the [prime search](search.py) using the Python standard library.
- `--engine` runs the exhaustive decoder check with Node.js.
- `--browser` runs the interface and shifted-start checks with Python Playwright and Chrome or Chromium.

[Recorded replay](replay.txt) · [Construction](codes.py) · [Independent verification](verify.py) · [Bounds and structure](extension.py) · [Browser decoder](engine.js)
