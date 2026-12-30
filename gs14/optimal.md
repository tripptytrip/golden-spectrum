# GS14 · The optimal number of binary divisibility questions

[Worked example](README.md) · [Offline decoder](decoder.html) · [GS11 density input](inputs/densities.pdf#page=2)

**Proposition.** Assume the finite distribution and tail estimate established in GS11, pages 4–5. Let $b=\prod_{j=1}^r q_j$ be a product of $r\ge1$ distinct odd primes with $q_j\equiv\pm1\bmod5$. Suppose an unknown reflection pair is drawn from the families at $b^3$ and $4b^3$. A query presents one prime and returns a single bit recording whether that prime divides some term. Exactly **$r+1$** fixed queries are sufficient and necessary in the worst case. There are infinitely many primes available for each role.

This is an existence result. It does not bound the sizes of the required primes or the time needed to observe a definitive negative answer. The eleven explicit tests in the accompanying example use a more flexible choice of parity questions.

## Encoding the candidate

Use the notation of [GS11, pages 2–3](inputs/densities.pdf#page=2). There are $3\cdot2^{r-1}$ pairs, indexed by signs $\sigma_j=\pm1$, with $\sigma_r=+1$, and a unit $a\in\{0,1,2\}$. A binary decision tree of depth $r$ has at most $2^r<3\cdot 2^{r-1}$ leaves, even if the prime choices are adaptive.

At a split prime $p\nmid 10b$, write $\varphi=g^x$ and $\pi_j/\overline{\pi_j}=g^{y_j}$ under one embedding into $\mathbb F_p$, with $g$ a generator. These are proof coordinates. The program evaluates the recurrence directly. Put $J=\gcd((p-1)/2,6x)$. GS11 gives the precise yes condition


$$
  (3+2a)x+3\sum_j\sigma_j y_j\equiv0\pmod J .
$$


We construct $r-1$ tests for the signs and two more for the unit.

## One binary question per free sign

For each $i<r$, choose a prime with

* $v_2(p-1)=3$, $x\equiv2\bmod4$, and $p\equiv2\bmod3$,
* $y_i,y_r$ odd and all remaining $y_j$ even,
* no prime $\ell\ge5$ dividing both $p-1$ and $x$.

Then $J=4$. Changing $a$ adds a multiple of four. Flipping any other free sign also adds a multiple of four. The tested sum is even, and flipping $\sigma_i$ changes it by two modulo four. Exactly one value of that sign succeeds. Calibrate its polarity with a known pair. These tests recover all free signs. For $r=1$ this block is empty.

## Two questions for the unit

In both cases below take $p\equiv3\bmod4$ and exclude simultaneous divisors $\ell\ge5$ as above.

1. Impose $v_3(p-1)=1$ and $3\nmid x$. Now $J=3$, and the answer is yes exactly when $a=0$.
2. Impose $v_3(p-1)=2$ and $x=3X$ with $3\nmid X$. Prescribe $y_j\equiv0\bmod3$ for $j<r$ and $y_r\equiv X\bmod3$. Then $J=9$. After division by three, the condition is $(2a+1)X\equiv0\bmod3$, which selects precisely $a=1$.

Two negative answers identify $a=2$. This proves the upper bound once existence is checked. The second unit question can be skipped when the first succeeds. With pairs sampled uniformly this strategy has average length $r+2/3$. This average is optimal as well. For any binary decision tree with leaf depths $d_i$, the leaves have disjoint binary prefixes so $\sum_i 2^{-d_i}\le1$. For integer $d$, $d\ge r+2-2^{r+1-d}$ with equality at $r,r+1$. Summing gives the claimed lower bound.

## Why these primes exist

In each construction choose $p\equiv-1\bmod5$ to ensure splitting and remove 5 from $p-1$. At each $q_j\ge11$ fix a nonzero residue other than 1, choosing its quadratic character as needed. Both signs are available because there is more than one nonzero square modulo $q_j$. When $4\mid p-1$, GS11 identifies the parity of $y_j$ with this character. For the unit questions this parity is immaterial.

The congruences on $p$ are mutually compatible by the Chinese remainder theorem. By GS11, page 4, the remaining finite prescriptions on $x,y_j$ have positive conditional probability. The relation $y_r\equiv x/3\bmod3$ is unchanged by a common change of generator. Conjugation also preserves the conditions, since it negates the $y_j$ and replaces $x$ by $(p-1)/2-x$.

For each further prime $\ell>5$ outside the chosen factors, excluding $\ell\mid p-1,\ell\mid x$ multiplies the finite density by $1-1/(\ell(\ell-1))$. The product of these factors is positive because the summed losses converge. [GS11, page 5](inputs/densities.pdf#page=5) bounds the upper density of omissions beyond a growing cutoff by a quantity tending to zero. Thus each role has positive density, and primes can be chosen distinct. The asymptotic value 19 motivates the design problem. The proof here uses the underlying occurrence law and prime-distribution inputs directly.
