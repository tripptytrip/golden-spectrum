# Where do the same primes turn up again?

Start with a pair of whole numbers $a,b$. Read off $a^2 + 5ab + 5b^2$, then replace the pair by $(2a+5b,a+2b)$ and repeat. The pair $(3,2)$ gives 59, then 1,061. The next term is always 18 times the current term minus its predecessor. [Lean checks this recurrence for every starting pair](gs7/lean/Golden/Arithmetic.lean).

Can an entire sequence reappear inside another one through divisibility? Call the terms from $(3,2)$ and $(56,19)$ respectively $u_i$ and $v_i$, with the first term at index zero. The [GS8 proof](gs8/lean/Shared.lean) gives an exact answer for this pair.

$$v_{3i+2} = u_i(16u_i^2 + 363).$$

Thus every term of the first sequence divides a larger term of the second. Search for `cubic_embed` in the source to see how the proof turns a single step in the first sequence into three in the second.

## Which statements does Lean check?

Each row links to the proof, the list of declarations examined, and the output from Lean. Read the hypotheses in the source along with the conclusion. A proof can use only standard axioms and still depend on an estimate that someone must establish separately.

| Study | Scope and limits | Axiom checks | Output |
| --- | --- | --- | --- |
| [GS7 · Fixed family](gs7/lean/Golden.lean) | [Infinitely many different primes divide terms](gs7/lean/Golden/Return.lean) of the sequence starting at 59. Whether infinitely many terms are themselves prime remains open. The [GS6 cluster conclusions](gs7/lean/Golden/Clusters.lean) require the explicit hypothesis `SingleEstimates`. | [27](gs7/lean/Audit.lean) | [GS7 log](gs7/lean/checks.txt) |
| [GS8 · Shared divisors](gs8/lean/Tracking.lean) | Uniqueness for prime values, the cubic identity above, and [infinitely many labels sharing a given finite list of divisors](gs8/lean/Infinite.lean). | [15](gs8/lean/Audit.lean) | [GS8 log](gs8/lean/checks.txt) |
| [GS9 · Powers](gs9/lean/Towers.lean) | Reduction and composition of powers, [the greatest common divisor identity for odd powers](gs9/lean/Divisor.lean) and a [test for when a given prime occurs](gs9/lean/Signature.lean). | [34](gs9/lean/Audit.lean) | [GS9 log](gs9/lean/checks.txt) |
| [GS10 · Separating pairs](gs10/lean/Complete.lean) | A [common progression for compatible certificates](gs10/lean/Synchronize.lean) and a worked example where 42,571 first separates the specified pairs at exponent five. Finding certificates for general labels remains a separate argument. | [24](gs10/lean/Audit.lean) | [GS10 log](gs10/lean/checks.txt) |
| [GS11 · Local tests and sums](gs11/lean/Densities.lean) | [Local occurrence conditions](gs11/lean/Stages.lean), geometric sums and ratio bounds. Identifying the series with densities of primes requires additional number theory. | [24](gs11/lean/Audit.lean) | [GS11 log](gs11/lean/checks.txt) |
| [GS12 · Overlaps](gs12/lean/Overlaps.lean) | Finite inclusion and exclusion, sign changes and [comparisons derived from six numerical intervals](gs12/lean/Bounds.lean). Those input intervals come from separate calculations. | [16](gs12/lean/Audit.lean) | [GS12 log](gs12/lean/checks.txt) |
| [GS13 · Ratios around 19](gs13/lean/Jump.lean) | Deletion identities, ordering, and [five comparisons](gs13/lean/Intervals.lean) conditional on bounds for scaled sums. The numerical inputs and probability limit lie outside the formal proof. | [18](gs13/lean/Audit.lean) | [GS13 log](gs13/lean/checks.txt) |
| [GS29 · Search bounds](gs29/Reduction.lean) | Seven arithmetic steps in a later study of erroneous and missing answers. Lean derives a contradiction given the search bounds. The external searches and the full claim of optimality require separate checks. | [7](gs29/Reduction.lean) | [GS29 log](gs29/checks.txt) |

The 165 audit entries cover **161 distinct declaration names**. Four appear in two projects. Each audited declaration uses at most `propext`, `Classical.choice` and `Quot.sound`. These AI-assisted formalizations are open for independent review, including whether each statement captures the intended mathematical claim.

## Recheck with Lean

GS7 through GS13 are separate Lake projects. Each includes its local prerequisites. Several reuse module names, so check one project at a time. They pin Lean 4.35.0 and [Mathlib revision 56a0058](https://github.com/leanprover-community/mathlib4/tree/56a005855ea17e0b0958f73ec801ae140b0a1679). GS29 uses only the Lean standard library.

From the repository root, use Bash with Elan, Lake, Git and Python 3 available. The initial setup needs network access and disk space for Mathlib. Download it once and use that copy for all seven projects.

```bash
set -e
export LEAN_NUM_THREADS=1
(
  cd gs7/lean
  lake update
  lake exe cache get
)
for study in gs7 gs8 gs9 gs10 gs11 gs12 gs13
do
  bash "$study/lean/check.sh" "$PWD/gs7/lean"
done
lean +leanprover/lean4:v4.35.0 -DwarningAsError=true gs29/Reduction.lean > gs29-replay.txt
diff -u gs29/checks.txt gs29-replay.txt
```

To check only GS8 with an existing Mathlib installation, pass its Lake project directory to `bash gs8/lean/check.sh` as an absolute path. Each check script compiles in a fresh temporary directory, treats warnings as errors and rejects missing audit entries or unexpected axioms. The GS29 command prints the dependencies of all seven theorems. The comparison should produce no differences.

The recorded run used the pinned prebuilt Mathlib and reused compiled modules only when the module path, source and local import dependencies matched. The commands above rebuild those shared modules in each project.
