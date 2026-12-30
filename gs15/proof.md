# GS15 · Bounds for noisy prime occurrence tests

[Experiment](README.md) · [Decoder](repair.html) · [Bounds and graph checks](extension.txt) · [Exact distances](distances.csv)

## Model

Fix the 1,536 reflection pairs from [GS14](../gs14/README.md). There are 512 choices of signs and three unit choices for each sign pattern. A fixed question chooses a prime before any answers are seen. Its answer is 1 if the prime divides at least one term. Cost counts the number of such questions. Signs, units and all term indices in the data use the GS14 convention.

A wrong answer is an unmarked bit flip. A missing answer is an erasure in a **known position**. All guarantees are worst case. The question set and the catalogue must be known. If the minimum Hamming distance is $d$, the decoder accepts the unique word with $2e+s<d$, where $e$ is the number of differences in the observed positions and $s$ counts erasures. Two accepted words would differ in at most $2\lfloor(d-1-s)/2\rfloor+s\le d-1$ positions. Conversely, if $d\le 2e+s$, a closest pair can be confused by erasing up to $s$ disagreements and splitting the remaining differences between the two words.

Thus correcting one wrong answer requires $d\ge3$. One wrong plus one erasure requires $d\ge4$. With distance four a received word exactly two flips from its source, without erasures, cannot lie within one flip of a different word. The decoder rejects it.

## Why prime questions have an extra constraint

By the divisibility identity of [GS11, page 2](../gs14/inputs/densities.pdf#page=2), for a split prime outside the label, at fixed signs the three units $a=0,1,2$ are tested by

$$
 J\mid L+2ax,\qquad J=\gcd((p-1)/2,6x),
$$

where $L$ depends on signs. Other primes give constant answers. Since $J\mid6x$, the step $2x$ modulo $J$ has order one or three, independently of signs. Consequently a prime column either treats all three units identically for every sign pattern, or selects at most one unit for each pattern. Call the latter a unit test. It has at most 512 ones.

For one sign pattern sum the distances between its three pairs of units. One unit test contributes at most two and every other test contributes zero. At distance $d$, at least $\lceil3d/2\rceil$ unit tests are needed. The bounds below use only this structural fact and elementary binary counting. They allow every possible choice of primes.

### One missing answer needs at least 13 prime tests

Suppose 12 suffice at distance two. Select three unit positions. In any fixed three-bit slice the remaining nine-bit suffixes have distance at least two. There are at most $2^8=256$ such suffixes since dropping a further bit preserves distinctness. The 1,536 words require the equivalent of six full slices. The cheapest six patterns in number of ones have weights $0,1,1,1,2,2$. Their total cost is at least $7\cdot256=1792$ ones, exceeding $3\cdot512=1536$. This is impossible. The 13-test extension attains the bound.

### One wrong answer needs at least 16 prime tests

Suppose 15 suffice at distance three. Choose five unit positions. The 1,536 radius-one balls are disjoint and contain $1536\cdot16=24576$ strings in total. A centre of weight $w$ on those five positions contributes $14w+5$ ones there across its ball. Hence the total number of ones is at most

$$
 14\cdot5\cdot512+5\cdot1536=43520.
$$

Each five-bit pattern can occur at most $2^{10}=1024$ times among distinct strings. Filling the cheapest 24 patterns first uses one of weight zero, five of weight one, ten of weight two and eight of weight three. Even this costs

$$
 1024(5+2\cdot10+3\cdot8)=50176.
$$

The contradiction proves the bound. A shorter list could be padded with further prime questions, preserving distance. The verified 16-prime set attains the bound.

### The 18-prime extension

Puncturing one position of any distance-four set leaves distance at least three, so **at least 17** prime questions are necessary. A stronger conclusion holds when retaining the specific 16 questions of this experiment.

Join any two 16-bit words that differ in exactly three positions. The graph has 17,920 edges. A breadth-first traversal in [extension.py](extension.py) reaches all 1,536 vertices. An appended bit giving distance four must differ across every edge. Word parity does exactly this because every edge has odd length. Connectedness forces the appended bit to be word parity or its complement.

In 256 sign patterns the triple of units contains one odd word. In the other 256 it contains two. For either parity choice the new column would select exactly two units somewhere. That is impossible for a prime. Thus two more primes are necessary and sufficient **for this 16-test set**. The same obstruction applies to the 17-test extension of the original eleven. The [subsequent proof in GS16](../gs16/optimal.pdf) rules out every possible list of 17 fixed prime tests.

## Construction

The first nine GS14 tests encode the sign choices bijectively. The original final two tests select distinct units for each sign pattern. In the 13-test extension, prime 367049 supplies the parity of the first nine answers up to a fixed complement. Prime 18954451 selects the unit missed by the original last two. The sign block has distance two and each unit block contains exactly one 1 among three positions. For 17 tests we replace that one sign parity by three sign parities and add a further two unit tests. [The table](questions.csv) records every function and its prime.

The redesigned set has eleven sign tests arranged in groups of four, four and three. Differences between valid sign blocks have equal parity in all three groups. They have distance at least two. The final five questions combine sign and unit information. The 18-test version appends the parity of those eleven sign positions up to a constant, plus a sixth unit test.

Here is the design principle for those six unit tests. Number the signs from 1 to 10 with $\sigma_{10}=1$. At any given signs, the units selected by the six tests are

$$
 F\pm\sigma_1,\qquad F+\sigma_7\pm\sigma_6,\qquad
 F-\sigma_7\pm\sigma_{10}\pmod3,
$$

with the plus choice first in each pair and $F=\sigma_3+\sigma_4-\sigma_6+\sigma_7-\sigma_9$. Each pair omits a different unit, so each unit has two ones. Dropping the last column leaves weights 1, 2 and 2. In a single sign pattern the three supports are disjoint.

The search arranges that when two sign blocks differ in just two positions, exactly two of the three ratios $\sigma_1/\sigma_7,\sigma_6/\sigma_7,\sigma_{10}/\sigma_7$ change sign. Subtract $F$ and divide by $\sigma_7$ to relabel the units. Checking the eight possible triples of ratios shows that no unit support is common to both patterns, even with only five unit tests. This supplies the additional difference needed to reach distance three. The two appended primes make the sign and unit distances separately even and preserve every prior difference. The complete pairwise distance check independently certifies both constructions.

For other squarefree bases with ten factors, the GS11 distribution inputs used in [GS14](../gs14/optimal.md) allow the same abstract design. At $J=4$ choose the parities of the free coordinates according to the desired binary mask, and choose the last parity to make their sum even. The question is that parity up to a constant. At $J=9$, $x=3X$, $3\nmid X$, prescribe $y_i\equiv c_i X\bmod3$ to select $a=\sum c_i\sigma_i\bmod3$. The positivity and tail argument there applies to each prescription. This gives existence under the earlier inputs. The numerical primes and window sizes here are specific to the stated base.

## Certifying occurrence

Let $a,b$ be consecutive terms. For each supplied prime $p$, 5 is a nonzero square modulo $p$ with a root $s$. The characteristic roots are $\alpha=9+4s,\ \beta=9-4s=\alpha^{-1}$. A zero at index $j$ is equivalent to

$$
 (b-\beta a)\alpha^{2j}=b-\alpha a .
$$

If $D$ is the order of $\alpha^2$, the equality holds at some index exactly when $(b-\beta a)^D=(b-\alpha a)^D$. This also handles zero coefficients. It is enough to test if the coefficient of $\sqrt5$ in $(b-9a+4a\sqrt5)^D$ vanishes modulo $p$. [codes.py](codes.py) evaluates this by repeated squaring.

Independently, [verify.py](verify.py) starts on the zero line $(0,1)$, iterates the inverse recurrence on projective points $(x,y)\mapsto(18x-y,x)$, and checks the first return time is exactly $D$. This period is the order of the ratio of the two characteristic roots, since the zero line has both eigencoordinates nonzero. The backwards orbit lists every possible starting slope with a zero somewhere. The checks cover both starts of each pair and every listed prime.

## Check bits for saved data

If a source has already measured the original eleven bits accurately, four ordinary binary parity bits suffice to correct one subsequent flip. Assign the eleven data positions the distinct nonzero four-bit columns other than the four powers of two. Append their selected XOR as four bits. A word of weight one or two cannot satisfy the resulting parity checks, so the code has distance at least three. An overall even parity bit raises the distance to at least four.

These lengths are optimal for storage. Fourteen bits at distance three would require $1536(14+1)>2^{14}$ distinct strings in the disjoint balls. Puncturing reduces the distance-four question to that bound. A source error incorporated before calculating parity can be faithfully encoded as the wrong message. Physical measurements require the prime-test designs instead.
