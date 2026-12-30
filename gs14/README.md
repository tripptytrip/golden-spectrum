# GS14 · Eleven prime tests identify 1,536 reflection pairs

21 December 2026 · [Try the offline decoder](decoder.html) · [Catalogue](catalog.csv) · [Exhaustive checks](checks.txt) · [Prior density result](inputs/jumps.pdf)

**Eleven yes-or-no answers identify any reflection pair in the ten-factor example.** The answers are unchanged if the observer starts later in the sequence or receives its reflection. The example is a test for identifying or checking recurrence generators when the observer receives divisibility information. It assumes a known candidate list.

In the [decoder](decoder.html), choose **Advance 17 steps** and **Show reflection**. Both preserve the eleven answers. Example pair 1,002 has the fixed answers `01111000010`. It has no exclusive prime through a billion. Four positive answers and seven negative ones together separate it from all 1,535 alternatives.

[General proof](optimal.md) · With the prime-distribution inputs of GS11, the optimal worst-case number of questions is one more than the number of distinct factors of the squarefree base. The explicit ten-factor example was checked directly.

[GS15](../gs15/README.md) proves that sixteen fixed prime tests suffice to correct one wrong answer and that this is optimal. The [repair demo](../gs15/repair.html) also handles missing observations.

## What 19 tells us about the experiment

Use $b=11\cdot19\cdot29\cdot31\cdot41\cdot59\cdot61\cdot71\cdot79\cdot89$. The two labels are $b^3$ and $4b^3$. There are 512 reflection pairs at the first and 1,024 at the second. A prime occurs in a family if it divides at least one term. An exclusive prime occurs in a single reflection pair across the two labels.

[GS13](inputs/jumps.pdf) gives a density ratio **per pair** tending to 19 as the number of distinct factors grows. There are twice as many pairs at the even label, so the share of all exclusive primes going to the odd label tends to $19/(19+2)=90.48\%$. The finite ten-factor count was $5664/6249=90.64\%$. The limiting statement takes the prime cutoff to infinity first. It gives a planning estimate, with no guarantee of coverage at a finite cutoff.

| Label | Pairs | Exclusive primes through $10^9$ | Pairs with at least one | Pairs missed |
|---|---:|---:|---:|---:|
| $b^3$ | 512 | 5,664 | 512 | 0 |
| $4b^3$ | 1,024 | 585 | 454 | 570 |
| Combined | 1,536 | 6,249 | 966 | 570 |

[Counts by pair](owners.csv) come from running the GS13 census again with an additional tally. Its entire original output matched. The imbalance motivated the search for combinations of **shared** primes. The following finite construction is independent of the limit proof.

## What to ask

For each prime, ask whether it divides **any** term. A zero answer requires enough observations to exclude every position. In this example any block of 2,795 consecutive terms is sufficient for the whole fixed list. The decoder generates the required residues from two consecutive terms using $u_{n+2}=18u_{n+1}-u_n$.

| Fixed prime | 401 | 761 | 809 | 1049 | 1361 | 1721 | 3121 | 4001 | 6761 | 40519 | 50311 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Sufficient terms | 50 | 95 | 101 | 131 | 170 | 215 | 130 | 500 | 845 | 2251 | 2795 |

* The first nine questions each have 768 positive answers. Their joint answers identify one of 512 sign patterns, leaving three unit choices. Each binary answer is a parity of selected sign bits, possibly complemented. The nine masks in [the log](checks.txt) are independent over the two-element field.
* The last two primes each select one unit per sign pattern. In the notation of [GS11](inputs/densities.pdf#page=2) their selected units are linear forms modulo 3 in the ten signs. Their coefficient rows in the log differ only at the fourth sign, for 31, by 2 modulo 3. Since that sign is either 1 or −1, the selected units always differ. The three possible endings are 10, 01 and 00.
* For the adaptive version keep the first nine tests. Prime 109 selects unit 0 in every case, so a hit ends the test after ten questions. For a miss, the first nine answers tell us which of 541, 829, 811, 1279, 1999, 2251 or 3331 distinguishes the two remaining units. The largest prime used is 6,761 and any 845 consecutive terms suffice. In the CSV the unused final answer for unit 0 is padded with zero. Read bit strings as text to retain leading zeros.

The worst-case number of binary questions is optimal. A depth-ten binary decision tree has at most 1,024 leaves. This lower bound concerns the number of yes-or-no answers. It says nothing about the fastest computation if full terms are available. The code assumes correct answers. With arbitrary input, flags alone can accidentally match a pair. Two-term mode separately checks the full values against each candidate start.

## Verification and replay

[The generator](families.py) constructs the 3,072 distinct reduced starts using the sign and unit recipe of GS11. For $v=(t,w)$, set $U(v)=t^2+5tw+5w^2$ and $Tv=(2t+5w,t+2w)$. The two starting terms are $U(v),U(Tv)$. Reflection takes $v$ to $(|2t-5w|,|t-2w|)$.

For each listed window $d$ and prime $p$, [verification](verify.py) checks that the recurrence matrix on consecutive terms raised to $d$ is a nonzero scalar modulo $p$. Hence zero positions repeat every $d$ steps. It checks every start by forward iteration and independently by the backward orbit of the zero line. [Test discovery](discover.py) reconstructs both lists. [Browser checks](browser.txt) cover both starts, two offsets and both modes.

Run from this directory with Python 3.10+ and Bash. The optional census uses g++ with C++20, OpenMP and about 1 GB of memory. It uses the [GS13 scanner](inputs/primes.cpp) and compares its totals to the [GS13 counts](inputs/counts.csv). The optional interface tests use Python Playwright and Chrome or Chromium.

~~~bash
bash replay.sh
bash replay.sh --counts
python3 -B browser_test.py
~~~

The experiment is specific to these labels. It does not distinguish the two reflected starts using only prime-occurrence answers, or establish that a term is prime. The [general argument](optimal.md) shows that every eligible squarefree base with $r$ factors, after cubing, has a separating list of the optimal $r+1$ binary prime tests under the GS11 distribution results. Finding small test primes efficiently for other bases remains a practical question.
