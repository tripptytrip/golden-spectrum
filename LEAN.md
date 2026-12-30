# What has Lean checked?

How many yes-or-no questions does it take to tell three possible sources apart if one answer may be wrong and a different answer may be missing?

Take three members of a [GS16 catalogue triple](gs16/README.md#the-proof-in-outline). If two members disagree in only three positions, erase one of those answers. Of the two disagreements left, take one answer from each member. The resulting record is now just one error away from either member. With fewer disagreements, confusion is even easier.

Each pair must therefore disagree in at least four positions. Three pairs need at least twelve disagreements in total. One yes-or-no question can split the triple into two groups and create at most two disagreements. So **at least six questions** must split that triple.

Read [the first lemma](gs16/lean/Bounds.lean#L10-L12). The letters `d`, `e` and `f` stand for the three distances, and `t` counts the available questions that can distinguish members. Lean checks that the four inequalities imply `6 ≤ t`. The [paper](gs16/optimal.pdf#page=3) explains why those inequalities hold in this experiment. The other eighteen lemmas check further steps in the counting argument. The full proof that eighteen fixed prime tests are optimal also uses the paper and a [finite construction](gs16/primes.csv).

The two guides together cover 132 Lean files. Lean 4.35.0 checked 455 entries across the audit logs, representing **451 distinct declaration names**. Four names appear twice. The checks show which axioms the named declarations use. The guides explain which results also rely on experimental data or mathematical hypotheses supplied separately.

[Earlier proofs for GS7–13 and GS29](EARLY-PROOFS.md) have a separate guide and checks.

## How to read the tables

The 32 entries below cover **45 Lean files** from 23 numbered studies and nine measurement benchmarks. The study links explain the question. The source links open the exact statements and proofs. The final column counts the **290 declarations** selected for an explicit `#print axioms` check. Lean also checks helper lemmas while compiling each file.

The [audit transcript](lean-audit.txt) lists the dependencies of each selected declaration. They fall within Lean’s standard axioms of propositional extensionality, classical choice and the soundness of quotients. Of the 290 declarations, 35 use no axioms. A theorem can still have hypotheses. Read the assumptions before using its conclusion, especially where a count, a measurement model or a fitted coefficient comes from outside Lean.

## Numbered studies

| Study | What the Lean files check | Source | Audited |
| --- | --- | --- | ---: |
| [GS16](gs16/README.md) | Integer bounds for the seventeen-column counting argument | [Bounds](gs16/lean/Bounds.lean) · [Audit](gs16/lean/Audit.lean) | 19 |
| [GS57](gs57/README.md) | Divisibility, the exact modulus, transfer of decisions and normalized shares. The analytic and field arguments are separate. | [Realisation](gs57/lean/Realisation.lean) | 6 |
| [GS58](gs58/README.md) | How a cyclic test constrains five neighbouring choices | [Neighbours](gs58/lean/Neighbours.lean) | 5 |
| [GS59](gs59/README.md) | Bounds for a normalized prefix and a single change of sign | [Reference](gs59/lean/Reference.lean) | 5 |
| [GS60](gs60/README.md) | The majority rule, multiplier, carries and dot product bounds | [Completion](gs60/lean/Completion.lean) | 5 |
| [GS61](gs61/README.md) | Determinant, norm and weight bounds leading to a contradiction | [Separation](gs61/lean/Separation.lean) | 6 |
| [GS62](gs62/README.md) | Cofactor, majority and digit identities and two weight estimates | [Orientation](gs62/lean/Orientation.lean) | 5 |
| [GS63](gs63/README.md) | Local algebra and inequalities for seven switches | [Seven](gs63/lean/Seven.lean) | 7 |
| [GS64](gs64/README.md) | Boundary terms, a path sum and the final test on eight triples | [Missing](gs64/lean/Missing.lean) | 11 |
| [GS65](gs65/README.md) | When the fifteen equations force weights proportional to their row numbers | [Doubling](gs65/lean/Doubling.lean) | 9 |
| [GS66](gs66/README.md) | Coverage by free labels under the stated assumptions on fixed pairs | [Gap](gs66/lean/Gap.lean) | 12 |
| [GS67](gs67/README.md) | The response equation and membership formula under the subgroup and row hypotheses | [Visible](gs67/lean/Visible.lean) | 8 |
| [GS68](gs68/README.md) | Agreement counts along a chain, the row maximum and sign arithmetic | [Agreement](gs68/lean/Agreement.lean) | 10 |
| [GS69](gs69/README.md) | Uniqueness, telescoping along a chain, updates and divisibility | [Balanced](gs69/lean/Balanced.lean) | 9 |
| [GS70](gs70/README.md) | Tolerance bounds, reversal, scaling and mixed differences | [Clock](gs70/lean/Clock.lean) | 10 |
| [GS71](gs71/README.md) | Tribonacci identities, determinant, scaling, displacement and carry arithmetic | [Universality](gs71/lean/Universality.lean) | 12 |
| [GS72](gs72/README.md) | A rank drop for a symmetric form, its application to product pairings and a change of representatives | [Native](gs72/lean/Native.lean) | 3 |
| [GS73](gs73/README.md) | A triangular pattern of evaluations implies independence and a lower bound on dimension | [Staircase](gs73/lean/Staircase.lean) | 2 |
| [GS74](gs74/README.md) | Four local implications used to recover geometric coordinates | [Incidence](gs74/lean/Incidence.lean) | 4 |
| [GS75](gs75/README.md) | Profile and secant arithmetic, line counts, sample sizes and depth | [Minimum](gs75/lean/Minimum.lean) | 5 |
| [GS78](gs78/README.md) | Recurrence, pooling and stopping with the supplied coefficients | [Transfer](gs78/lean/Transfer.lean) | 7 |
| [GS79](gs79/README.md) | Representative selection given an exact edge test, and separation by one bit | [Selection](gs79/lean/Selection.lean) | 10 |
| [GS80](gs80/README.md) | Decision predicates, arithmetic and logical steps in the evidence bounds | [Evidence](gs80/lean/Evidence.lean) | 11 |

## Measurement benchmarks

| Study | What the Lean files check | Source | Audited |
| --- | --- | --- | ---: |
| [Blind measurements](benchmarks/blind-measurements/README.md) | Scores, selected sets and numerical bounds on risk | [Model](benchmarks/blind-measurements/lean/Model.lean) · [Risk](benchmarks/blind-measurements/lean/Risk.lean) | 9 |
| [Composing measurements](benchmarks/compose-measurements/README.md) | The fitted rule on finite chains, propagation and the minimum of 44 experiments in the stated model | [Certificate](benchmarks/compose-measurements/lean/Certificate.lean) · [Graph](benchmarks/compose-measurements/lean/Graph.lean) · [Weights](benchmarks/compose-measurements/lean/Weights.lean) · [Width](benchmarks/compose-measurements/lean/Width.lean) | 12 |
| [Delayed value](benchmarks/delayed-value/README.md) | A finite sum bound, activation and comparison formulas and five rescaled weight tables | [Delayed](benchmarks/delayed-value/lean/Delayed.lean) · [Weights](benchmarks/delayed-value/lean/Weights.lean) | 11 |
| [Joint measurements](benchmarks/joint-measurements/README.md) | Width bounds, fitted thresholds and numerical comparisons of panels | [Rotation](benchmarks/joint-measurements/lean/Rotation.lean) · [Selector](benchmarks/joint-measurements/lean/Selector.lean) · [Width](benchmarks/joint-measurements/lean/Width.lean) | 18 |
| [Paired changes](benchmarks/learn-moves/README.md) | Local comparisons of count variables and a finite table of signals | [Moves](benchmarks/learn-moves/lean/Moves.lean) · [Signal](benchmarks/learn-moves/lean/Signal.lean) | 10 |
| [Complementary observations](benchmarks/learn-panels/README.md) | Margins, directions, reader signs and an optimum for the given penalty | [Bounds](benchmarks/learn-panels/lean/Bounds.lean) · [Model](benchmarks/learn-panels/lean/Model.lean) · [Optimum](benchmarks/learn-panels/lean/Optimum.lean) | 13 |
| [The price of a reading](benchmarks/learned-influence/README.md) | Loss, reversal inequalities, parity, a witness and an averaging bound | [Influence](benchmarks/learned-influence/lean/Influence.lean) | 10 |
| [When to stop](benchmarks/learned-stopping/README.md) | Finite sums, score and price comparisons and a bound given the disagreement rate | [Sequence](benchmarks/learned-stopping/lean/Sequence.lean) | 11 |
| [Observation value](benchmarks/observation-value/README.md) | Zero value, ties, the three-link example, aggregation and two-trial gain | [Decision](benchmarks/observation-value/lean/Decision.lean) · [Three](benchmarks/observation-value/lean/Three.lean) · [Walsh](benchmarks/observation-value/lean/Walsh.lean) | 15 |

## Repeat the checks

Use Bash, Python 3, Git and Elan with Lean 4.35.0. Run these commands from the repository root. To try the opening example alone, run `bash gs16/lean/check.sh`. To check all 13 directories that use just the standard library, run the following command.

```sh
bash check-lean.sh --std
```

GS57–75 share a [pinned Mathlib revision](gs57/lean/lakefile.toml). The two Lake commands need a network connection for the initial setup. If you already have the same revision built, pass the path of that Lake project to the final command and skip the setup.

```sh
(
    cd gs57/lean && lake update && lake exe cache get
)
bash check-lean.sh --all gs57/lean
```

The [script](check-lean.sh) runs each directory’s own checker in turn. A successful full run reports 32 directories checked and zero skipped. The [verification guide](VERIFICATION.md) describes the separate numerical and experimental checks. The formal results apply to their stated models. In particular, they do not establish that a training procedure will find the same weights on a new task.
