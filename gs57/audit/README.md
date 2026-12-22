# Local check of the Dedekind theorem

The [source theorem at commit 0a7d702ba75d](https://github.com/openai/math/blob/0a7d702ba75db81ba09de7600adeefcd637588c1/lean/OAI/NumberTheory/ExtendedRiemannHypothesis/FormalConjectures.lean#L221-L262) quantifies over every number field. Its definition of a continuation requires holomorphy off 1 and agreement with the defining Dirichlet series to the right of 1. The usual zeta function supplies such a continuation by [Kedlaya, Theorem 1](https://kskedlaya.org/math204c-spr15/dedekind-zeta.pdf). Page 13 of the [paper](../maximum.pdf#page=13) gives the remaining boundary argument.

The data came from [Andrew Sutherland’s MIT verification record](https://math.mit.edu/~drew/erh/). The statement and solution comparison, module replay and other independent checks are documented there. Locally we checked the MIT **solution** export with two checkers supplied with Lean 4.35.0. The export itself is from Lean 4.34.1. We did not rebuild the upstream source modules or repeat MIT’s comparison against the separate challenge file. The [local log](dedekind.txt) records the theorem and definitions printed by Nanoda. The underscore in place of the proof is a display setting in [nanoda.json](nanoda.json).

| Check | Local result |
|---|---|
| Uncompressed SHA-256 | `496f3f5c8d6c1e6eabbbbdccc66b1eeece90d519477a00db25fe74515adb46ea` |
| Nanoda, three standard axioms allowed | Checked 137,358 declarations with no errors |
| Con-Leche in verified mode | Accepted 133,156 declarations |

These are the two programs’ own reported counts on the same file. The script checks the file hash before either replay. The external theorem supplies the zero estimate for the fields on page 6. The proof of the density formulas belongs to GS57.

## Replay

Run from GS57 with Elan, Lean 4.35.0, Bash, curl, zstd and sha256sum. The script downloads about 174 MiB and expands the file in a temporary directory. Allow about 2 GiB of temporary disk space. An optional argument can point to an existing compressed copy.

~~~bash
bash audit/replay.sh
~~~
